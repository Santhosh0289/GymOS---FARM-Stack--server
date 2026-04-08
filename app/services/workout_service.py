from fastapi import HTTPException, status
from typing import List, Optional
from datetime import datetime

from app.models.user import User
from app.models.workout import Workout
from app.schemas.workout import WorkoutCreate, WorkoutOut


class WorkoutService:

    @staticmethod
    async def get_my_workouts(current_user: User) -> List[Workout]:
        """Get all workouts logged by the current user"""
        workouts = await Workout.find(
            Workout.user.id == current_user.id
        ).sort(-Workout.date).to_list()   # Sort by newest first
        return workouts

    @staticmethod
    async def log_workout(data: WorkoutCreate, current_user: User) -> Workout:
        """Log a new workout for the user"""
        
        # Optional: Basic validation
        if not data.exercises or len(data.exercises) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Workout must contain at least one exercise"
            )

        workout = Workout(
            user=current_user,
            **data.model_dump(exclude_none=True)   # Safer than .dict()
        )
        
        await workout.insert()
        return workout

    @staticmethod
    async def delete_workout(workout_id: str, current_user: User) -> dict:
        """Delete a workout (only if it belongs to the user)"""
        workout = await Workout.get(workout_id)
        
        if not workout:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Workout not found"
            )
        await workout.fetch_link(Workout.user)
        

        # Security: Only allow deleting own workouts
        if str(workout.user.id) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only delete your own workouts"
            )

        await workout.delete()
        return {"message": "Workout deleted successfully"}

    @staticmethod
    async def get_workout_by_id(workout_id: str, current_user: User) -> Workout:
        """Get a single workout by ID with ownership check"""
        workout = await Workout.get(workout_id)
        
        if not workout:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Workout not found"
            )

        if str(workout.user.id) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only view your own workouts"
            )

        return workout


# Global service instance
workout_service = WorkoutService()