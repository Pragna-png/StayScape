from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.housekeeping import HousekeepingTask
from app.models.room import Room
from app.schemas.housekeeping import (
    HousekeepingTaskCreate,
    HousekeepingTaskResponse,
    HousekeepingStatusUpdate
)
from app.core.dependencies import get_current_user, require_role
from app.models.user import User
from datetime import datetime, timezone

router = APIRouter(
    prefix="/housekeeping",
    tags=["Housekeeping"]
)


# Admin: Create Housekeeping Task
@router.post("/", response_model=HousekeepingTaskResponse)
def create_housekeeping_task(
    task: HousekeepingTaskCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    room = db.query(Room).filter(
        Room.id == task.room_id,
        Room.is_active == True
    ).first()

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found or inactive"
        )

    if task.assigned_to:
        staff = db.query(User).filter(
            User.id == task.assigned_to,
            User.is_active == True
        ).first()

        if not staff:
            raise HTTPException(
                status_code=404,
                detail="Assigned staff not found or inactive"
            )

    housekeeping_task = HousekeepingTask(
        room_id=task.room_id,
        assigned_to=task.assigned_to,
        task_type=task.task_type,
        description=task.description,
        scheduled_at=task.scheduled_at
    )

    db.add(housekeeping_task)
    db.commit()
    db.refresh(housekeeping_task)

    return housekeeping_task
# Admin: Get All Housekeeping Tasks
@router.get("/admin/all", response_model=list[HousekeepingTaskResponse])
def get_all_housekeeping_tasks(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    tasks = db.query(HousekeepingTask).order_by(
        HousekeepingTask.created_at.desc()
    ).all()

    return tasks
# Staff: Get My Assigned Tasks
@router.get("/my-tasks", response_model=list[HousekeepingTaskResponse])
def get_my_housekeeping_tasks(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    tasks = db.query(HousekeepingTask).filter(
        HousekeepingTask.assigned_to == current_user.id
    ).order_by(
        HousekeepingTask.created_at.desc()
    ).all()

    return tasks
# Staff: Update My Task Status
@router.put("/{task_id}/status", response_model=HousekeepingTaskResponse)
def update_housekeeping_status(
    task_id: int,
    status_update: HousekeepingStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    task = db.query(HousekeepingTask).filter(
        HousekeepingTask.id == task_id,
        HousekeepingTask.assigned_to == current_user.id
    ).first()

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Assigned housekeeping task not found"
        )

    allowed_statuses = [
        "pending",
        "in_progress",
        "completed"
    ]

    if status_update.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid housekeeping task status"
        )

    task.status = status_update.status

    if status_update.status == "completed":
        task.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(task)

    return task