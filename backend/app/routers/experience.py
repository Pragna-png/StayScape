
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.experience import Experience
from app.models.resort import Resort
from app.models.user import User
from app.schemas.experience import ExperienceCreate, ExperienceUpdate, ExperienceResponse
from app.core.dependencies import get_current_user, require_role


router = APIRouter(
    prefix="/experiences",
    tags=["Experiences"]
)


# CREATE EXPERIENCE (ADMIN ONLY)

@router.post("/", response_model=ExperienceResponse)
def create_experience(
    experience_data: ExperienceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    resort = db.query(Resort).filter(
        Resort.id == experience_data.resort_id,
        Resort.is_active == True
    ).first()

    if not resort:
        raise HTTPException(
            status_code=404,
            detail="Resort not found or inactive"
        )

    new_experience = Experience(
        resort_id=experience_data.resort_id,
        name=experience_data.name,
        category=experience_data.category,
        description=experience_data.description,
        price=experience_data.price,
        duration=experience_data.duration
    )

    db.add(new_experience)
    db.commit()
    db.refresh(new_experience)

    return new_experience


# GET ALL EXPERIENCES

@router.get("/", response_model=list[ExperienceResponse])
def get_all_experiences(
    db: Session = Depends(get_db)
):
    return db.query(Experience).filter(
        Experience.is_available == True
    ).all()


# GET EXPERIENCES BY RESORT

@router.get("/resort/{resort_id}", response_model=list[ExperienceResponse])
def get_resort_experiences(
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

    return db.query(Experience).filter(
        Experience.resort_id == resort_id,
        Experience.is_available == True
    ).all()


# GET EXPERIENCE BY ID

@router.get("/{experience_id}", response_model=ExperienceResponse)
def get_experience(
    experience_id: int,
    db: Session = Depends(get_db)
):
    experience = db.query(Experience).filter(
        Experience.id == experience_id,
        Experience.is_available == True
    ).first()

    if not experience:
        raise HTTPException(
            status_code=404,
            detail="Experience not found or unavailable"
        )

    return experience

# UPDATE EXPERIENCE (ADMIN ONLY)

@router.put("/{experience_id}", response_model=ExperienceResponse)
def update_experience(
    experience_id: int,
    experience_data: ExperienceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    experience = db.query(Experience).filter(
        Experience.id == experience_id
    ).first()

    if not experience:
        raise HTTPException(
            status_code=404,
            detail="Experience not found"
        )

    experience.name = experience_data.name
    experience.category = experience_data.category
    experience.description = experience_data.description
    experience.price = experience_data.price
    experience.duration = experience_data.duration
    experience.is_available = experience_data.is_available

    db.commit()
    db.refresh(experience)

    return experience

# DELETE EXPERIENCE (ADMIN ONLY)

@router.delete("/{experience_id}")
def delete_experience(
    experience_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    experience = db.query(Experience).filter(
        Experience.id == experience_id
    ).first()

    if not experience:
        raise HTTPException(
            status_code=404,
            detail="Experience not found"
        )

    experience.is_available = False

    db.commit()

    return {
        "message": "Experience deactivated successfully"
    }


