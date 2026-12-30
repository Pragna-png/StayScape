from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.resort import Resort
from app.models.user import User
from app.schemas.resort import ResortCreate, ResortResponse, ResortUpdate
from app.core.dependencies import require_role

router = APIRouter(
    prefix="/resorts",
    tags=["Resorts"]
)


# Create Resort - Admin Only
@router.post("/", response_model=ResortResponse)
def create_resort(
    resort: ResortCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    new_resort = Resort(
        name=resort.name,
        location=resort.location,
        description=resort.description,
        price_per_night=resort.price_per_night,
        rating=resort.rating
    )

    db.add(new_resort)
    db.commit()
    db.refresh(new_resort)

    return new_resort
# GET ALL ACTIVE RESORTS WITH SEARCH, FILTERS AND SORTING

@router.get("/", response_model=list[ResortResponse])
def get_resorts(db: Session = Depends(get_db)):
    all_resorts = db.query(Resort).all()

    active_resorts = [
        resort for resort in all_resorts
        if resort.is_active is True
    ]

    return active_resorts
    # SEARCH BY RESORT NAME
    if search:
        query = query.filter(
            Resort.name.ilike(f"%{search}%")
        )

    # FILTER BY LOCATION
    if location:
        query = query.filter(
            Resort.location.ilike(f"%{location}%")
        )

    # FILTER BY MINIMUM PRICE
    if min_price is not None:
        query = query.filter(
            Resort.price_per_night >= min_price
        )

    # FILTER BY MAXIMUM PRICE
    if max_price is not None:
        query = query.filter(
            Resort.price_per_night <= max_price
        )

    # FILTER BY MINIMUM RATING
    if min_rating is not None:
        query = query.filter(
            Resort.rating >= min_rating
        )

    # SORT RESORTS
    if sort_by == "price_asc":
        query = query.order_by(
            Resort.price_per_night.asc()
        )

    elif sort_by == "price_desc":
        query = query.order_by(
            Resort.price_per_night.desc()
        )

    elif sort_by == "rating_desc":
        query = query.order_by(
            Resort.rating.desc()
        )

    resorts = query.all()

    return resorts

# GET RESORT BY ID
@router.get("/{resort_id}", response_model=ResortResponse)
def get_resort_by_id(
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
            detail="Resort not found"
        )

    return resort

# Update Resort - Admin Only
@router.put("/{resort_id}", response_model=ResortResponse)
def update_resort(
    resort_id: int,
    resort_data: ResortUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    resort = db.query(Resort).filter(
        Resort.id == resort_id,
        Resort.is_active == True
    ).first()

    if not resort:
        raise HTTPException(
            status_code=404,
            detail="Resort not found"
        )

    update_data = resort_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(resort, key, value)

    db.commit()
    db.refresh(resort)

    return resort


# Delete Resort (Soft Delete) - Admin Only
@router.delete("/{resort_id}")
def delete_resort(
    resort_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    resort = db.query(Resort).filter(
        Resort.id == resort_id,
        Resort.is_active == True
    ).first()

    if not resort:
        raise HTTPException(
            status_code=404,
            detail="Resort not found"
        )

    resort.is_active = False

    db.commit()

    return {
        "message": "Resort deactivated successfully"
    }
# TEMPORARY DATABASE DIAGNOSTIC
@router.get("/debug/database")
def debug_resorts_database(db: Session = Depends(get_db)):
    all_resorts = db.query(Resort).all()

    return [
        {
            "id": resort.id,
            "name": resort.name,
            "is_active": resort.is_active,
        }
        for resort in all_resorts
    ]
