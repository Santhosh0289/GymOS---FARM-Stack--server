from fastapi import HTTPException, status
from typing import List, Optional
from datetime import datetime

from app.models.user import User
from app.models.trainer import Trainer
from app.models.class_schedule import ClassSchedule
from app.schemas.trainer import TrainerUpdate


class TrainerService:

    @staticmethod
    async def list_all_trainers() -> List[Trainer]:
        """List all trainers (public endpoint)"""
        trainers = await Trainer.find_all(fetch_links=True).to_list()
        return trainers

    @staticmethod
    async def get_trainer_by_id(trainer_id: str) -> Trainer:
        """Get a specific trainer by ID"""
        trainer = await Trainer.get(trainer_id, fetch_links=True)
        if not trainer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Trainer not found"
            )
        return trainer

    @staticmethod
    async def get_my_trainer_profile(current_user: User) -> Trainer:
        """Get current trainer's profile"""
        trainer = await Trainer.find_one(
            Trainer.user.id == current_user.id, 
            fetch_links=True
        )
        if not trainer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Trainer profile not found. Please complete your trainer profile first."
            )
        return trainer

    @staticmethod
    async def update_trainer_profile(data: TrainerUpdate, current_user: User) -> dict:
        """Update or create trainer profile"""
        trainer = await Trainer.find_one(Trainer.user.id == current_user.id)

        if not trainer:
            # Create new trainer profile
            trainer = Trainer(
                user=current_user,
                **data.model_dump(exclude_none=True)
            )
            await trainer.insert()
            return {"message": "Trainer profile created successfully"}
        else:
            # Update existing profile
            await trainer.set(data.model_dump(exclude_none=True))
            return {"message": "Trainer profile updated successfully"}

    @staticmethod
    async def delete_trainer(trainer_id: str) -> dict:
        """Delete a trainer (Admin only)"""
        trainer = await Trainer.get(trainer_id)
        if not trainer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Trainer not found"
            )

        await trainer.delete()
        return {"message": "Trainer deleted successfully"}

    # ====================== Trainer-specific Helper Methods ======================

    @staticmethod
    async def get_trainer_by_user(user: User) -> Optional[Trainer]:
        """Get trainer profile by user (returns None if not found)"""
        return await Trainer.find_one(
            Trainer.user.id == user.id, 
            fetch_links=True
        )

    @staticmethod
    async def get_trainer_classes(user: User) -> List[ClassSchedule]:
        """Get all active classes taught by the trainer"""
        classes = await ClassSchedule.find(
            ClassSchedule.trainer.id == user.id,
            ClassSchedule.is_cancelled == False
        ).to_list()
        return classes

    @staticmethod
    async def get_trainer_stats(user: User) -> dict:
        """Get statistics for a trainer"""
        classes = await TrainerService.get_trainer_classes(user)
        
        now = datetime.utcnow()
        upcoming_classes = [c for c in classes if c.start_time > now]

        total_students = sum(c.enrolled_count for c in classes)

        return {
            "total_classes": len(classes),
            "total_students": total_students,
            "upcoming_classes_count": len(upcoming_classes),
            "upcoming_classes": upcoming_classes[:5]  # Limit to 5 for performance
        }


# Global service instance
trainer_service = TrainerService()