from fastapi import APIRouter, Depends, HTTPException
from app.auth.dependencies import get_current_user, require_admin
from app.models.user import User
from app.models.trainer import Trainer
from app.schemas.trainer import TrainerUpdate
from typing import List

router = APIRouter(prefix="/api/trainers", tags=["trainers"])

@router.get("/")
async def list_trainers():
    trainers = await Trainer.find_all(fetch_links=True).to_list()
    return trainers

@router.get("/me")
async def get_my_trainer_profile(current_user: User = Depends(get_current_user)):
    trainer = await Trainer.find_one(Trainer.user.id == current_user.id, fetch_links=True)
    if not trainer:
        raise HTTPException(status_code=404, detail="Trainer profile not found")
    return trainer

@router.put("/me")
async def update_trainer_profile(data: TrainerUpdate, current_user: User = Depends(get_current_user)):
    trainer = await Trainer.find_one(Trainer.user.id == current_user.id)
    if not trainer:
        trainer = Trainer(user=current_user, **data.dict(exclude_none=True))
        await trainer.insert()
    else:
        await trainer.set(data.dict(exclude_none=True))
    return {"message": "Trainer profile updated"}

@router.get("/{trainer_id}")
async def get_trainer(trainer_id: str):
    trainer = await Trainer.get(trainer_id, fetch_links=True)
    if not trainer:
        raise HTTPException(status_code=404, detail="Trainer not found")
    return trainer

@router.delete("/{trainer_id}", dependencies=[Depends(require_admin)])
async def delete_trainer(trainer_id: str):
    trainer = await Trainer.get(trainer_id)
    if not trainer:
        raise HTTPException(status_code=404, detail="Trainer not found")
    await trainer.delete()
    return {"message": "Trainer deleted"}