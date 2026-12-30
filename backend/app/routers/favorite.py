from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.favorite import Favorite
from app.models.resort import Resort
from app.schemas.favorite import FavoriteCreate, FavoriteResponse
from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/favorites",
    tags=["Favorites"]
)


# ADD RESORT TO FAVORITES
@router.post("/", response_model=FavoriteResponse, status_code=201)
def add_favorite(
    favorite_data: FavoriteCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    resort = db.query(Resort).filter(
        Resort.id == favorite_data.resort_id,
        Resort.is_active == True
    ).first()

    if not resort:
        raise HTTPException(
            status_code=404,
            detail="Resort not found or inactive"
        )

    existing_favorite = db.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.resort_id == favorite_data.resort_id
    ).first()

    if existing_favorite:
        raise HTTPException(
            status_code=409,
            detail="Resort already exists in your favorites"
        )

    favorite = Favorite(
        user_id=current_user.id,
        resort_id=favorite_data.resort_id
    )

    db.add(favorite)
    db.commit()
    db.refresh(favorite)

    return favorite
# GET MY FAVORITES
@router.get("/", response_model=list[FavoriteResponse])
def get_my_favorites(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    favorites = db.query(Favorite).filter(
        Favorite.user_id == current_user.id
    ).order_by(
        Favorite.created_at.desc()
    ).all()

    return favorites
# REMOVE RESORT FROM FAVORITES
@router.delete("/{favorite_id}")
def remove_favorite(
    favorite_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    favorite = db.query(Favorite).filter(
        Favorite.id == favorite_id,
        Favorite.user_id == current_user.id
    ).first()

    if not favorite:
        raise HTTPException(
            status_code=404,
            detail="Favorite not found"
        )

    db.delete(favorite)
    db.commit()

    return {
        "message": "Resort removed from favorites successfully"
    }