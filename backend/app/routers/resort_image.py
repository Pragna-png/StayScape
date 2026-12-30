from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.resort_image import ResortImage
from app.models.resort import Resort
from app.schemas.resort_image import ResortImageCreate, ResortImageResponse
from app.core.dependencies import require_role
from app.schemas.resort_image import (
    ResortImageCreate,
    ResortImageUpdate,
    ResortImageResponse
)


router = APIRouter(
    prefix="/resort-images",
    tags=["Resort Images"]
)


# CREATE RESORT IMAGE
@router.post("/", response_model=ResortImageResponse)
def create_resort_image(
    image_data: ResortImageCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    resort = db.query(Resort).filter(
        Resort.id == image_data.resort_id,
        Resort.is_active == True
    ).first()

    if not resort:
        raise HTTPException(
            status_code=404,
            detail="Resort not found or inactive"
        )

    image = ResortImage(
        resort_id=image_data.resort_id,
        image_url=image_data.image_url,
        caption=image_data.caption,
        is_primary=image_data.is_primary
    )

    db.add(image)
    db.commit()
    db.refresh(image)

    return image
# GET ALL ACTIVE RESORT IMAGES
@router.get("/", response_model=list[ResortImageResponse])
def get_resort_images(
    db: Session = Depends(get_db)
):
    images = db.query(ResortImage).filter(
        ResortImage.is_active == True
    ).order_by(
        ResortImage.created_at.desc()
    ).all()

    return images
# GET IMAGES BY RESORT ID
@router.get("/resort/{resort_id}", response_model=list[ResortImageResponse])
def get_images_by_resort(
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

    images = db.query(ResortImage).filter(
        ResortImage.resort_id == resort_id,
        ResortImage.is_active == True
    ).order_by(
        ResortImage.created_at.desc()
    ).all()

    return images
# GET SINGLE RESORT IMAGE
@router.get("/{image_id}", response_model=ResortImageResponse)
def get_resort_image(
    image_id: int,
    db: Session = Depends(get_db)
):
    image = db.query(ResortImage).filter(
        ResortImage.id == image_id,
        ResortImage.is_active == True
    ).first()

    if not image:
        raise HTTPException(
            status_code=404,
            detail="Resort image not found or inactive"
        )

    return image
# UPDATE RESORT IMAGE (ADMIN ONLY)
@router.put("/{image_id}", response_model=ResortImageResponse)
def update_resort_image(
    image_id: int,
    image_data: ResortImageUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    image = db.query(ResortImage).filter(
        ResortImage.id == image_id,
        ResortImage.is_active == True
    ).first()

    if not image:
        raise HTTPException(
            status_code=404,
            detail="Resort image not found or inactive"
        )

    image.image_url = image_data.image_url
    image.caption = image_data.caption
    image.is_primary = image_data.is_primary

    db.commit()
    db.refresh(image)

    return image
# DELETE RESORT IMAGE (ADMIN ONLY)
@router.delete("/{image_id}")
def delete_resort_image(
    image_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    image = db.query(ResortImage).filter(
        ResortImage.id == image_id,
        ResortImage.is_active == True
    ).first()

    if not image:
        raise HTTPException(
            status_code=404,
            detail="Resort image not found or inactive"
        )

    image.is_active = False

    db.commit()

    return {
        "message": "Resort image deactivated successfully"
    }