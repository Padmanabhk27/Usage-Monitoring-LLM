from sqlalchemy.orm import Session
from . import models
from .security import get_password_hash
from datetime import datetime

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user_create: dict):
    hashed_password = get_password_hash(user_create['password'])
    db_user = models.User(email=user_create['email'], hashed_password=hashed_password, role=user_create.get('role', 'user'))
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def create_interaction(db: Session, interaction_data: dict, user_id: int):
    db_interaction = models.Interaction(**interaction_data, user_id=user_id)
    db.add(db_interaction)
    db.commit()
    db.refresh(db_interaction)
    return db_interaction

def get_usage_stats(db: Session):
    # Aggregate usage
    interactions = db.query(models.Interaction).all()
    total_tokens = sum([i.total_tokens for i in interactions])
    total_cost = sum([i.cost for i in interactions])
    return {
        "total_tokens": total_tokens,
        "total_cost": total_cost,
        "interaction_count": len(interactions)
    }

def get_usage_by_user(db: Session):
    users = db.query(models.User).all()
    result = []
    for u in users:
        u_interactions = db.query(models.Interaction).filter(models.Interaction.user_id == u.id).all()
        tokens = sum([i.total_tokens for i in u_interactions])
        cost = sum([i.cost for i in u_interactions])
        result.append({
            "id": u.id,
            "email": u.email,
            "total_tokens": tokens,
            "total_cost": cost,
            "interactions": len(u_interactions)
        })
    return result

def get_all_users(db: Session):
    users = db.query(models.User).all()
    return [{
        "id": u.id,
        "email": u.email,
        "role": u.role,
        "is_active": u.is_active
    } for u in users]

def update_user(db: Session, user_id: int, user_data: dict):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        return None
    
    if 'email' in user_data:
        db_user.email = user_data['email']
    if 'password' in user_data:
        db_user.hashed_password = get_password_hash(user_data['password'])
    if 'role' in user_data:
        db_user.role = user_data['role']
    if 'is_active' in user_data:
        db_user.is_active = user_data['is_active']
    
    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        return False
    
    # Delete all interactions for this user
    db.query(models.Interaction).filter(models.Interaction.user_id == user_id).delete()
    
    # Delete the user
    db.delete(db_user)
    db.commit()
    return True
