from fastapi import APIRouter, Depends
from app.services.workout_service import workout_service
from app.schemas.workout import WorkoutCreate
from app.models.user import User
from app.auth.dependencies import get_current_user

router = APIRouter(prefix="/api/workouts", tags=["workouts"])


@router.get("/")
async def get_my_workouts(current_user: User = Depends(get_current_user)):
    """Get all workouts for the current user"""
    return await workout_service.get_my_workouts(current_user)


@router.post("/")
async def log_workout(
    data: WorkoutCreate, 
    current_user: User = Depends(get_current_user)
):
    """Log a new workout"""
    workout = await workout_service.log_workout(data, current_user)
    return {
        "message": "Workout logged successfully",
        "id": str(workout.id),
        "date": workout.date
    }


@router.delete("/{workout_id}")
async def delete_workout(
    workout_id: str, 
    current_user: User = Depends(get_current_user)
):
    """Delete a workout"""
    return await workout_service.delete_workout(workout_id, current_user)


# Optional: Useful endpoint to get single workout
@router.get("/{workout_id}")
async def get_workout(
    workout_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get a specific workout by ID"""
    workout = await workout_service.get_workout_by_id(workout_id, current_user)
    return workout