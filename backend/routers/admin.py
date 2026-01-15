from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, models, auth
from ..database import get_db
from pydantic import BaseModel
from typing import Optional

router = APIRouter()

class UserCreate(BaseModel):
    email: str
    password: str
    role: str = "user"

class UserUpdate(BaseModel):
    email: Optional[str] = None
    password: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None

@router.get("/admin/stats")
def get_stats(current_user: models.User = Depends(auth.get_current_admin_user), db: Session = Depends(get_db)):
    return crud.get_usage_stats(db)

@router.get("/admin/users-usage")
def get_users_usage(current_user: models.User = Depends(auth.get_current_admin_user), db: Session = Depends(get_db)):
    return crud.get_usage_by_user(db)

@router.get("/admin/users")
def get_all_users(current_user: models.User = Depends(auth.get_current_admin_user), db: Session = Depends(get_db)):
    return crud.get_all_users(db)

@router.post("/admin/users")
def create_user(user: UserCreate, current_user: models.User = Depends(auth.get_current_admin_user), db: Session = Depends(get_db)):
    # Check if user already exists
    existing_user = crud.get_user_by_email(db, email=user.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    new_user = crud.create_user(db, user.dict())
    return {
        "id": new_user.id,
        "email": new_user.email,
        "role": new_user.role,
        "is_active": new_user.is_active
    }

@router.put("/admin/users/{user_id}")
def update_user(user_id: int, user_data: UserUpdate, current_user: models.User = Depends(auth.get_current_admin_user), db: Session = Depends(get_db)):
    # Don't allow updating with empty data
    update_dict = {k: v for k, v in user_data.dict().items() if v is not None}
    if not update_dict:
        raise HTTPException(status_code=400, detail="No data provided for update")
    
    updated_user = crud.update_user(db, user_id, update_dict)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "id": updated_user.id,
        "email": updated_user.email,
        "role": updated_user.role,
        "is_active": updated_user.is_active
    }

@router.delete("/admin/users/{user_id}")
def delete_user(user_id: int, current_user: models.User = Depends(auth.get_current_admin_user), db: Session = Depends(get_db)):
    # Prevent admin from deleting themselves
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")
    
    success = crud.delete_user(db, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {"message": "User deleted successfully"}
