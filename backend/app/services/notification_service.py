from sqlalchemy.orm import Session

from app.models.notification import Notification


def create_notification(
    db: Session,
    user_id: int,
    booking_id: int | None,
    title: str,
    message: str
):
    notification = Notification(
        user_id=user_id,
        booking_id=booking_id,
        title=title,
        message=message
    )

    db.add(notification)
    db.flush()

    return notification