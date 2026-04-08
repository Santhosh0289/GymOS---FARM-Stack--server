from fastapi import APIRouter, Depends
from app.services.trainer_service import trainer_service
from app.schemas.trainer import TrainerUpdate
from app.models.user import User
from app.auth.dependencies import get_current_user, require_admin

router = APIRouter(prefix="/api/trainers", tags=["trainers"])


@router.get("/")
async def list_trainers():
    """List all trainers"""
    return await trainer_service.list_all_trainers()


@router.get("/me")
async def get_my_trainer_profile(current_user: User = Depends(get_current_user)):
    """Get current user's trainer profile"""
    return await trainer_service.get_my_trainer_profile(current_user)


@router.put("/me")
async def update_trainer_profile(
    data: TrainerUpdate, 
    current_user: User = Depends(get_current_user)
):
    """Update trainer profile"""
    return await trainer_service.update_trainer_profile(data, current_user)


@router.get("/{trainer_id}")
async def get_trainer(trainer_id: str):
    """Get trainer by ID"""
    return await trainer_service.get_trainer_by_id(trainer_id)


@router.delete("/{trainer_id}", dependencies=[Depends(require_admin)])
async def delete_trainer(trainer_id: str):
    """Delete a trainer (Admin only)"""
    return await trainer_service.delete_trainer(trainer_id)