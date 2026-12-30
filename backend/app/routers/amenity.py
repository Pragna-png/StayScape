from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.amenity import Amenity
from app.models.resort import Resort
from app.models.user import User
from app.schemas.amenity import AmenityCreate, AmenityResponse
from app.core.dependencies import get_current_user, require_role

router = APIRouter(
    prefix="/amenities",
    tags=["Amenities"]
)


# Create Amenity (Admin Only)
@router.post("/", response_model=AmenityResponse)
def create_amenity(
    amenity_data: AmenityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    resort = db.query(Resort).filter(
        Resort.id == amenity_data.resort_id,
        Resort.is_active == True
    ).first()

    if not resort:
        raise HTTPException(
            status_code=404,
            detail="Resort not found or inactive"
        )

    amenity = Amenity(
        resort_id=amenity_data.resort_id,
        name=amenity_data.name,
        description=amenity_data.description,
        is_available=amenity_data.is_available
    )

    db.add(amenity)
    db.commit()
    db.refresh(amenity)

    return amenity


# Get All Active Amenities
@router.get("/", response_model=list[AmenityResponse])
def get_amenities(
    db: Session = Depends(get_db)
):
    return db.query(Amenity).filter(
        Amenity.is_active == True
    ).all()


# Get Amenities by Resort
@router.get("/resort/{resort_id}", response_model=list[AmenityResponse])
def get_resort_amenities(
    resort_id: int,
    db: Session = Depends(get_db)
):
    resort = db.query(Resort).filter(
        Resort.id == resort_id,
        Resort.is_active == True
    ).first()

    if not resort:
        raise HTTPException(
            status_code=404,
            detail="Resort not found or inactive"
        )

    return db.query(Amenity).filter(
        Amenity.resort_id == resort_id,
        Amenity.is_active == True
    ).all()
# Update Amenity (Admin Only)
@router.put("/{amenity_id}", response_model=AmenityResponse)
def update_amenity(
    amenity_id: int,
    amenity_data: AmenityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    amenity = db.query(Amenity).filter(
        Amenity.id == amenity_id,
        Amenity.is_active == True
    ).first()

    if not amenity:
        raise HTTPException(
            status_code=404,
            detail="Amenity not found or inactive"
        )

    resort = db.query(Resort).filter(
        Resort.id == amenity_data.resort_id,
        Resort.is_active == True
    ).first()

    if not resort:
        raise HTTPException(
            status_code=404,
            detail="Resort not found or inactive"
        )

    amenity.resort_id = amenity_data.resort_id
    amenity.name = amenity_data.name
    amenity.description = amenity_data.description
    amenity.is_available = amenity_data.is_available

    db.commit()
    db.refresh(amenity)

    return amenity
# Delete Amenity (Admin Only - Soft Delete)
@router.delete("/{amenity_id}")
def delete_amenity(
    amenity_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    amenity = db.query(Amenity).filter(
        Amenity.id == amenity_id,
        Amenity.is_active == True
    ).first()

    if not amenity:
        raise HTTPException(
            status_code=404,
            detail="Amenity not found or inactive"
        )

    amenity.is_active = False

    db.commit()

    return {
        "message": "Amenity deactivated successfully"
    }