from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.service_request import ServiceRequest
from app.models.booking import Booking
from app.schemas.service_request import (
    ServiceRequestCreate,
    ServiceRequestResponse,
    ServiceRequestStatusUpdate
)
from app.core.dependencies import get_current_user
from app.core.dependencies import require_role

router = APIRouter(
    prefix="/service-requests",
    tags=["Service Requests"]
)


# Create Service Request
@router.post("/", response_model=ServiceRequestResponse)
def create_service_request(
    request: ServiceRequestCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    booking = db.query(Booking).filter(
        Booking.id == request.booking_id,
        Booking.user_id == current_user.id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    service_request = ServiceRequest(
        user_id=current_user.id,
        booking_id=request.booking_id,
        service_name=request.service_name,
        request_details=request.request_details
    )

    db.add(service_request)
    db.commit()
    db.refresh(service_request)

    return service_request
# Get My Service Requests
@router.get("/", response_model=list[ServiceRequestResponse])
def get_my_service_requests(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    requests = db.query(ServiceRequest).filter(
        ServiceRequest.user_id == current_user.id
    ).order_by(ServiceRequest.requested_at.desc()).all()

    return requests
# Admin: Get All Service Requests
@router.get("/admin/all", response_model=list[ServiceRequestResponse])
def get_all_service_requests(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    requests = db.query(ServiceRequest).order_by(
        ServiceRequest.requested_at.desc()
    ).all()

    return requests
# Admin: Update Service Request Status
@router.put("/{request_id}/status", response_model=ServiceRequestResponse)
def update_service_request_status(
    request_id: int,
    status_update: ServiceRequestStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    service_request = db.query(ServiceRequest).filter(
        ServiceRequest.id == request_id
    ).first()

    if not service_request:
        raise HTTPException(
            status_code=404,
            detail="Service request not found"
        )

    allowed_statuses = [
        "pending",
        "accepted",
        "in_progress",
        "completed",
        "rejected"
    ]

    if status_update.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid service request status"
        )

    service_request.status = status_update.status

    db.commit()
    db.refresh(service_request)

    return service_request