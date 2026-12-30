from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.review import Review
from app.models.resort import Resort
from app.models.user import User
from app.schemas.review import ReviewCreate, ReviewResponse
from app.core.dependencies import get_current_user
from app.schemas.review import ReviewUpdate

router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"]
)


# CREATE REVIEW

@router.post("/", response_model=ReviewResponse)
def create_review(
    review_data: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    resort = db.query(Resort).filter(
        Resort.id == review_data.resort_id,
        Resort.is_active == True
    ).first()

    if not resort:
        raise HTTPException(
            status_code=404,
            detail="Resort not found or inactive"
        )

    existing_review = db.query(Review).filter(
        Review.user_id == current_user.id,
        Review.resort_id == review_data.resort_id
    ).first()

    if existing_review:
        raise HTTPException(
            status_code=409,
            detail="You have already reviewed this resort"
        )

    new_review = Review(
        user_id=current_user.id,
        resort_id=review_data.resort_id,
        rating=review_data.rating,
        comment=review_data.comment
    )

    db.add(new_review)
    db.commit()
    db.refresh(new_review)

    return new_review
# GET ALL REVIEWS FOR A RESORT

@router.get("/resort/{resort_id}", response_model=list[ReviewResponse])
def get_resort_reviews(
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

    reviews = db.query(Review).filter(
        Review.resort_id == resort_id
    ).order_by(
        Review.created_at.desc()
    ).all()

    return reviews
# UPDATE OWN REVIEW

@router.put("/{review_id}", response_model=ReviewResponse)
def update_review(
    review_id: int,
    review_data: ReviewUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    review = db.query(Review).filter(
        Review.id == review_id,
        Review.user_id == current_user.id
    ).first()

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )

    review.rating = review_data.rating
    review.comment = review_data.comment

    db.commit()
    db.refresh(review)

    return review

# DELETE OWN REVIEW

@router.delete("/{review_id}")
def delete_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    review = db.query(Review).filter(
        Review.id == review_id,
        Review.user_id == current_user.id
    ).first()

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Review not found"
        )

    db.delete(review)
    db.commit()

    return {
        "message": "Review deleted successfully"
    }

# GET RESORT AVERAGE RATING

from sqlalchemy import func

@router.get("/resort/{resort_id}/rating")
def get_resort_average_rating(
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

    result = db.query(
        func.avg(Review.rating),
        func.count(Review.id)
    ).filter(
        Review.resort_id == resort_id
    ).first()

    average_rating = result[0]
    total_reviews = result[1]

    return {
        "resort_id": resort_id,
        "average_rating": round(float(average_rating), 2) if average_rating else 0,
        "total_reviews": total_reviews
    }

