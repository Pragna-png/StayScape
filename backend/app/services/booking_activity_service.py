from sqlalchemy.orm import Session

from app.models.booking_activity import BookingActivity


def log_booking_activity(
    db: Session,
    booking_id: int,
    user_id: int,
    action: str,
    details: str = None
):
    activity = BookingActivity(
        booking_id=booking_id,
        user_id=user_id,
        action=action,
        details=details
    )

    db.add(activity)
    db.flush()

    return activity