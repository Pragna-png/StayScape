from fastapi import APIRouter, Depends, HTTPException,Query
from sqlalchemy.orm import Session
from datetime import date,datetime,timezone

from app.database import get_db
from app.models.booking import Booking
from app.models.room import Room
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingResponse
from app.core.dependencies import get_current_user
from app.models.user import User
from app.core.dependencies import get_current_user, require_role
from sqlalchemy import func
from app.models.booking import Booking
from app.models.user import User
from app.core.dependencies import require_role
from app.schemas.booking import BookingUpdate
from app.services.booking_activity_service import log_booking_activity
from app.models.booking_activity import BookingActivity
from app.schemas.booking_activity import BookingActivityResponse
from app.services.notification_service import create_notification


router = APIRouter(
    prefix="/bookings",
    tags=["Bookings"]
)   

# BOOKING CANCELLATION POLICY

@router.get("/cancellation-policy")
def get_cancellation_policy():
    return {
        "policy_name": "StayScape Booking Cancellation Policy",
        "rules": [
            {
                "condition": "Cancellation 7 or more days before check-in",
                "refund_eligible": True,
                "message": "Customer is eligible for a refund."
            },
            {
                "condition": "Cancellation less than 7 days before check-in",
                "refund_eligible": False,
                "message": "Customer is not eligible for a refund."
            },
            {
                "condition": "Booking already cancelled or rejected",
                "refund_eligible": False,
                "message": "Booking cannot be cancelled again."
            }
        ],
        "note": "Refund eligibility is calculated according to the booking cancellation policy. Actual refunds require payment gateway integration."
    }

# CHECK BOOKING REFUND ELIGIBILITY

@router.get("/{booking_id}/refund-eligibility")
def check_refund_eligibility(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == current_user.id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking.status not in ["pending", "confirmed"]:
        return {
            "booking_id": booking.id,
            "status": booking.status,
            "refund_eligible": False,
            "message": "This booking cannot be cancelled again."
        }

    days_before_check_in = (
        booking.check_in - date.today()
    ).days

    refund_eligible = days_before_check_in >= 7

    return {
        "booking_id": booking.id,
        "check_in": booking.check_in,
        "days_before_check_in": days_before_check_in,
        "refund_eligible": refund_eligible,
        "message": (
            "You are eligible for a refund."
            if refund_eligible
            else "You are not eligible for a refund."
        )
    }


# CREATE BOOKING
@router.post("/", response_model=BookingResponse)
def create_booking(
    booking_data: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Validate check-in and check-out dates
    if booking_data.check_in < date.today():
        raise HTTPException(
            status_code=400,
            detail="Check-in date cannot be in the past"
        )

    if booking_data.check_out <= booking_data.check_in:
        raise HTTPException(
            status_code=400,
            detail="Check-out date must be after check-in date"
        )

    # Find room
    room = db.query(Room).filter(
        Room.id == booking_data.room_id,
        Room.is_active == True
    ).first()

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found or inactive"
        )

    if not room.is_available:
        raise HTTPException(
            status_code=400,
            detail="Room is currently unavailable"
        )

    # Validate guest capacity
    if booking_data.guests > room.capacity:
        raise HTTPException(
            status_code=400,
            detail="Guest count exceeds room capacity"
        )

    # Prevent overlapping bookings
    overlapping_booking = db.query(Booking).filter(
        Booking.room_id == room.id,
        Booking.status.in_(["pending", "confirmed"]),
        Booking.check_in < booking_data.check_out,
        Booking.check_out > booking_data.check_in
    ).first()

    if overlapping_booking:
        raise HTTPException(
            status_code=409,
            detail="Room is already booked for these dates"
        )

    # Calculate total price
    total_days = (
        booking_data.check_out - booking_data.check_in
    ).days

    total_price = total_days * room.price_per_night
    
    # Create booking
    new_booking = Booking(
        user_id=current_user.id,
        room_id=room.id,
        check_in=booking_data.check_in,
        check_out=booking_data.check_out,
        guests=booking_data.guests,
        total_price=total_price,
        status="pending"
    )

    db.add(new_booking)
    db.flush()
    create_notification(
    db=db,
    user_id=current_user.id,
    booking_id=new_booking.id,
    title="Booking Created",
    message=f"Your booking #{new_booking.id} has been successfully created and is awaiting confirmation."
)

    log_booking_activity(
    db=db,
    booking_id=new_booking.id,
    user_id=current_user.id,
    action="created",
    details="Booking created successfully"
    )
    db.commit()
    db.refresh(new_booking)
    
    return new_booking



@router.get("/availability/{room_id}")
def check_room_availability(
    room_id: int,
    check_in: date = Query(...),
    check_out: date = Query(...),
    db: Session = Depends(get_db)
):
    # Validate dates
    if check_in < date.today():
        raise HTTPException(
            status_code=400,
            detail="Check-in date cannot be in the past"
        )

    if check_out <= check_in:
        raise HTTPException(
            status_code=400,
            detail="Check-out date must be after check-in date"
        )

    # Find active room
    room = db.query(Room).filter(
        Room.id == room_id,
        Room.is_active == True
    ).first()

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found or inactive"
        )

    # Calculate booking details
    nights = (check_out - check_in).days
    estimated_total_price = nights * room.price_per_night

    # Check room availability
    if not room.is_available:
        available = False
        message = "Room is currently unavailable"

    else:
        overlapping_booking = db.query(Booking).filter(
            Booking.room_id == room.id,
            Booking.status.in_(["pending", "confirmed"]),
            Booking.check_in < check_out,
            Booking.check_out > check_in
        ).first()

        if overlapping_booking:
            available = False
            message = "Room is already booked for these dates"
        else:
            available = True
            message = "Room is available for the selected dates"

    # Return detailed response
    return {
        "room_id": room.id,
        "room_number": room.room_number,
        "room_type": room.room_type,
        "check_in": check_in,
        "check_out": check_out,
        "nights": nights,
        "price_per_night": room.price_per_night,
        "estimated_total_price": estimated_total_price,
        "available": available,
        "message": message
    }
#GET MY BOOKINGS

@router.get("/my-bookings/", response_model=list[BookingResponse])
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    bookings = db.query(Booking).filter(
        Booking.user_id == current_user.id
    ).order_by(
        Booking.created_at.desc()
    ).all()

    return bookings

# GET BOOKING BY ID

@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking_by_id(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == current_user.id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    return booking

# CANCEL BOOKING

@router.put("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    cancellation_reason: str = Query(
        ...,
        min_length=3,
        max_length=255
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == current_user.id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking.status not in ["pending", "confirmed"]:
        raise HTTPException(
            status_code=400,
            detail="Only pending or confirmed bookings can be cancelled"
        )

    if not cancellation_reason.strip():
        raise HTTPException(
            status_code=400,
            detail="Cancellation reason cannot be empty"
        )

    days_before_check_in = (
        booking.check_in - date.today()
    ).days

    booking.status = "cancelled"
    booking.cancelled_at = datetime.now(timezone.utc)
    booking.cancellation_reason = cancellation_reason.strip()
    booking.refund_eligible = days_before_check_in >= 7

    
    create_notification(
    db=db,
    user_id=booking.user_id,
    booking_id=booking.id,
    title="Booking Cancelled",
    message=f"Your booking #{booking.id} has been cancelled successfully. Refund eligibility: {'Yes' if booking.refund_eligible else 'No'}."
)

    log_booking_activity(
       db=db,
       booking_id=booking.id,
       user_id=current_user.id,
       action="cancelled",
       details=f"Booking cancelled. Reason: {cancellation_reason.strip()}"
   )

    db.commit()
    db.refresh(booking)

    return booking
# UPDATE BOOKING

@router.put("/{booking_id}/update", response_model=BookingResponse)
def update_booking(
    booking_id: int,
    booking_data: BookingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Find customer's booking
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == current_user.id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    # Only pending or confirmed bookings can be modified
    if booking.status not in ["pending", "confirmed"]:
        raise HTTPException(
            status_code=400,
            detail="Only pending or confirmed bookings can be modified"
        )

    # Validate dates
    if booking_data.check_in < date.today():
        raise HTTPException(
            status_code=400,
            detail="Check-in date cannot be in the past"
        )

    if booking_data.check_out <= booking_data.check_in:
        raise HTTPException(
            status_code=400,
            detail="Check-out date must be after check-in date"
        )

    # Find room requested in update
    room = db.query(Room).filter(
    Room.id == booking.room_id,
    Room.is_active == True
).first()

    if not room:
       raise HTTPException(
        status_code=404,
        detail="Room not found or inactive"
    )

    # Validate room availability
    if not room.is_available:
        raise HTTPException(
            status_code=400,
            detail="Room is currently unavailable"
        )

    # Validate guest capacity
    if booking_data.guests > room.capacity:
        raise HTTPException(
            status_code=400,
            detail="Guest count exceeds room capacity"
        )

    # Check overlapping bookings
    overlapping_booking = db.query(Booking).filter(
        Booking.room_id == room.id,
        Booking.id != booking.id,
        Booking.status.in_(["pending", "confirmed"]),
        Booking.check_in < booking_data.check_out,
        Booking.check_out > booking_data.check_in
    ).first()

    if overlapping_booking:
        raise HTTPException(
            status_code=409,
            detail="Room is already booked for these dates"
        )

    # Calculate updated price
    total_days = (
        booking_data.check_out - booking_data.check_in
    ).days

    total_price = total_days * room.price_per_night

    # Update booking
    booking.check_in = booking_data.check_in
    booking.check_out = booking_data.check_out
    booking.guests = booking_data.guests
    booking.total_price = total_price

    create_notification(
    db=db,
    user_id=booking.user_id,
    booking_id=booking.id,
    title="Booking Updated",
    message=f"Your booking #{booking.id} has been updated successfully. Your new total price is ₹{booking.total_price}."
)

    log_booking_activity(
        db=db,
        booking_id=booking.id,
        user_id=current_user.id,
        action="modified",
        details="Booking dates, guest count, or price updated"
    )

    db.commit()
    db.refresh(booking)

    return booking

# ADMIN - GET ALL BOOKINGS

@router.get("/admin/all", response_model=list[BookingResponse])
def get_all_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    bookings = db.query(Booking).order_by(
        Booking.created_at.desc()
    ).all()

    return bookings


# ADMIN - CONFIRM BOOKING

@router.put("/admin/{booking_id}/confirm", response_model=BookingResponse)
def confirm_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Only pending bookings can be confirmed"
        )

    booking.status = "confirmed"
    create_notification(
    db=db,
    user_id=booking.user_id,
    booking_id=booking.id,
    title="Booking Confirmed",
    message=f"Great news! Your booking #{booking.id} has been confirmed by the resort admin."
)

    log_booking_activity(
    db=db,
    booking_id=booking.id,
    user_id=current_user.id,
    action="confirmed",
    details="Booking confirmed by admin"
)

    db.commit()
    db.refresh(booking)

    return booking
    

# ADMIN - REJECT BOOKING

@router.put("/admin/{booking_id}/reject", response_model=BookingResponse)
def reject_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Only pending bookings can be rejected"
        )

    booking.status = "rejected"
    create_notification(
    db=db,
    user_id=booking.user_id,
    booking_id=booking.id,
    title="Booking Rejected",
    message=f"Unfortunately, your booking #{booking.id} has been rejected by the resort admin."
)

    log_booking_activity(
    db=db,
    booking_id=booking.id,
    user_id=current_user.id,
    action="rejected",
    details="Booking rejected by admin"
)

    db.commit()
    db.refresh(booking)

    return booking

# ADMIN - BOOKING STATISTICS

@router.get("/admin/statistics")
def get_booking_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    total_bookings = db.query(Booking).count()

    pending_bookings = db.query(Booking).filter(
        Booking.status == "pending"
    ).count()

    confirmed_bookings = db.query(Booking).filter(
        Booking.status == "confirmed"
    ).count()

    cancelled_bookings = db.query(Booking).filter(
        Booking.status == "cancelled"
    ).count()

    rejected_bookings = db.query(Booking).filter(
        Booking.status == "rejected"
    ).count()

    total_revenue = db.query(
        func.sum(Booking.total_price)
    ).filter(
        Booking.status == "confirmed"
    ).scalar() or 0

    return {
        "total_bookings": total_bookings,
        "pending_bookings": pending_bookings,
        "confirmed_bookings": confirmed_bookings,
        "cancelled_bookings": cancelled_bookings,
        "rejected_bookings": rejected_bookings,
        "total_revenue": total_revenue
    }
# GET BOOKING ACTIVITY HISTORY

@router.get(
    "/{booking_id}/activity",
    response_model=list[BookingActivityResponse]
)
def get_booking_activity(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify booking belongs to the current customer
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == current_user.id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    activities = db.query(BookingActivity).filter(
        BookingActivity.booking_id == booking_id
    ).order_by(
        BookingActivity.created_at.desc()
    ).all()

    return activities




