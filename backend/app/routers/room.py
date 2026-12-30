from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models.room import Room
from app.models.resort import Resort
from app.schemas.room import RoomCreate, RoomResponse, RoomUpdate
from app.models.user import User
from app.core.dependencies import require_role


router = APIRouter(
    prefix="/rooms",
    tags=["Rooms"]
)


# CREATE ROOM
@router.post("/", response_model=RoomResponse)
def create_room(
    room: RoomCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):

    resort = db.query(Resort).filter(
        Resort.id == room.resort_id,
        Resort.is_active == True
    ).first()

    if not resort:
        raise HTTPException(
            status_code=404,
            detail="Resort not found or inactive"
        )

    new_room = Room(**room.model_dump())

    db.add(new_room)

    try:
        db.commit()
        db.refresh(new_room)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Room number already exists in this resort"
        )

    return new_room


# GET ALL ROOMS
# SEARCH AND FILTER ROOMS
@router.get("/", response_model=list[RoomResponse])
def get_rooms(
    resort_id: int = Query(None, gt=0),
    room_type: str = Query(None),
    min_price: int = Query(None, ge=0),
    max_price: int = Query(None, gt=0),
    capacity: int = Query(None, gt=0),
    is_available: bool = Query(None),
    db: Session = Depends(get_db)
):

    query = db.query(Room).filter(
        Room.is_active == True
    )

    if resort_id is not None:
        query = query.filter(Room.resort_id == resort_id)

    if room_type:
        query = query.filter(
            Room.room_type.ilike(f"%{room_type}%")
        )

    if min_price is not None:
        query = query.filter(
            Room.price_per_night >= min_price
        )

    if max_price is not None:
        query = query.filter(
            Room.price_per_night <= max_price
        )

    if capacity is not None:
        query = query.filter(
            Room.capacity >= capacity
        )

    if is_available is not None:
        query = query.filter(
            Room.is_available == is_available
        )

    if min_price is not None and max_price is not None:
        if min_price > max_price:
            raise HTTPException(
                status_code=400,
                detail="Minimum price cannot be greater than maximum price"
            )

    return query.all()


# GET SINGLE ROOM
@router.get("/{room_id}", response_model=RoomResponse)
def get_room(room_id: int, db: Session = Depends(get_db)):

    room = db.query(Room).filter(
        Room.id == room_id,
        Room.is_active == True
    ).first()

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found"
        )

    return room


# UPDATE ROOM
@router.put("/{room_id}", response_model=RoomResponse)
def update_room(
    room_id: int,
    room_data: RoomUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):

    room = db.query(Room).filter(
    Room.id == room_id
    ).first()

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found"
        )

    update_data = room_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(room, key, value)

    try:
        db.commit()
        db.refresh(room)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Room number already exists in this resort"
        )

    return room


# DELETE ROOM (SOFT DELETE)
@router.delete("/{room_id}")
def delete_room(
    room_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):

    room = db.query(Room).filter(
        Room.id == room_id,
        Room.is_active == True
    ).first()

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found"
        )

    room.is_active = False

    db.commit()

    return {
        "message": "Room deactivated successfully"
    }