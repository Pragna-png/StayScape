from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.staff import Staff
from app.schemas.staff import StaffCreate, StaffResponse, StaffUpdate
from app.core.dependencies import require_role

router = APIRouter(prefix="/staff", tags=["Staff Management"])


# Admin: Create Staff
@router.post("/", response_model=StaffResponse)
def create_staff(
    staff_data: StaffCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    existing_staff = db.query(Staff).filter(
        Staff.email == staff_data.email
    ).first()

    if existing_staff:
        raise HTTPException(
            status_code=409,
            detail="Staff email already exists"
        )

    new_staff = Staff(**staff_data.model_dump())

    db.add(new_staff)
    db.commit()
    db.refresh(new_staff)

    return new_staff


# Admin: Get All Staff
@router.get("/admin/all", response_model=list[StaffResponse])
def get_all_staff(
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    return db.query(Staff).order_by(Staff.id.desc()).all()


# Admin: Get Staff by ID
@router.get("/{staff_id}", response_model=StaffResponse)
def get_staff(
    staff_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    staff_member = db.query(Staff).filter(
        Staff.id == staff_id
    ).first()

    if not staff_member:
        raise HTTPException(
            status_code=404,
            detail="Staff member not found"
        )

    return staff_member


# Admin: Update Staff
@router.put("/{staff_id}", response_model=StaffResponse)
def update_staff(
    staff_id: int,
    staff_data: StaffUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    staff_member = db.query(Staff).filter(
        Staff.id == staff_id
    ).first()

    if not staff_member:
        raise HTTPException(
            status_code=404,
            detail="Staff member not found"
        )

    update_data = staff_data.model_dump(exclude_unset=True)

    if "email" in update_data:
        raise HTTPException(
            status_code=400,
            detail="Staff email cannot be changed"
        )

    for key, value in update_data.items():
        setattr(staff_member, key, value)

    db.commit()
    db.refresh(staff_member)

    return staff_member


# Admin: Delete Staff (Soft Delete)
@router.delete("/{staff_id}")
def deactivate_staff(
    staff_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_role(["admin"]))
):
    staff_member = db.query(Staff).filter(
        Staff.id == staff_id
    ).first()

    if not staff_member:
        raise HTTPException(
            status_code=404,
            detail="Staff member not found"
        )

    staff_member.is_active = False

    db.commit()

    return {"message": "Staff member deactivated successfully"}