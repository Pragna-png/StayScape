from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.maintenance import MaintenanceRequest
from app.models.room import Room
from app.models.resort import Resort
from app.schemas.maintenance import (
    MaintenanceRequestCreate,
    MaintenanceRequestResponse,
    MaintenanceStatusUpdate,
    MaintenanceAssignment
)
from app.core.dependencies import get_current_user, require_role
from app.models.user import User
from datetime import datetime, timezone

router = APIRouter(
    prefix="/maintenance",
    tags=["Maintenance"]
)


# Admin: Create Maintenance Request
@router.post("/", response_model=MaintenanceRequestResponse)
def create_maintenance_request(
    request: MaintenanceRequestCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    resort = db.query(Resort).filter(
        Resort.id == request.resort_id,
        Resort.is_active == True
    ).first()

    if not resort:
        raise HTTPException(
            status_code=404,
            detail="Resort not found or inactive"
        )

    if request.room_id:
        room = db.query(Room).filter(
            Room.id == request.room_id,
            Room.resort_id == request.resort_id,
            Room.is_active == True
        ).first()

        if not room:
            raise HTTPException(
                status_code=404,
                detail="Room not found or inactive in this resort"
            )

    maintenance_request = MaintenanceRequest(
        room_id=request.room_id,
        resort_id=request.resort_id,
        reported_by=current_user.id,
        issue_title=request.issue_title,
        description=request.description,
        priority=request.priority
    )

    db.add(maintenance_request)
    db.commit()
    db.refresh(maintenance_request)

    return maintenance_request
# Admin: Get All Maintenance Requests
@router.get("/admin/all", response_model=list[MaintenanceRequestResponse])
def get_all_maintenance_requests(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    requests = db.query(MaintenanceRequest).order_by(
        MaintenanceRequest.reported_at.desc()
    ).all()

    return requests
# Admin: Assign Maintenance Request to Staff
@router.put("/{request_id}/assign")
def assign_maintenance_request(
    request_id: int,
    assignment: MaintenanceAssignment,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    maintenance_request = db.query(MaintenanceRequest).filter(
        MaintenanceRequest.id == request_id
    ).first()

    if not maintenance_request:
        raise HTTPException(
            status_code=404,
            detail="Maintenance request not found"
        )

    staff = db.query(User).filter(
        User.id == assignment.assigned_to,
        User.is_active == True
    ).first()

    if not staff:
        raise HTTPException(
            status_code=404,
            detail="Assigned staff not found or inactive"
        )

    maintenance_request.assigned_to = assignment.assigned_to

    db.commit()
    db.refresh(maintenance_request)

    return {
        "message": "Maintenance request assigned successfully",
        "request_id": maintenance_request.id,
        "assigned_to": maintenance_request.assigned_to
    }
# Admin: Update Maintenance Request Status
@router.put("/{request_id}/status", response_model=MaintenanceRequestResponse)
def update_maintenance_status(
    request_id: int,
    status_update: MaintenanceStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    maintenance_request = db.query(MaintenanceRequest).filter(
        MaintenanceRequest.id == request_id
    ).first()

    if not maintenance_request:
        raise HTTPException(
            status_code=404,
            detail="Maintenance request not found"
        )

    allowed_statuses = [
        "pending",
        "in_progress",
        "resolved",
        "closed"
    ]

    if status_update.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid maintenance status"
        )

    maintenance_request.status = status_update.status

    if status_update.status == "resolved":
        maintenance_request.resolved_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(maintenance_request)

    return maintenance_request