from fastapi import APIRouter, Depends
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.models.workout import Workout
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

router = APIRouter(prefix="/api/workouts", tags=["workouts"])

class ExerciseInput(BaseModel):
    name: str
    sets: Optional[int] = None
    reps: Optional[int] = None
    weight_kg: Optional[float] = None
    duration_minutes: Optional[int] = None
    notes: Optional[str] = None

class WorkoutCreate(BaseModel):
    title: str
    date: datetime
    exercises: List[ExerciseInput]
    total_duration_minutes: Optional[int] = None
    calories_burned: Optional[int] = None
    notes: Optional[str] = None

@router.get("/")
async def get_my_workouts(current_user: User = Depends(get_current_user)):
    workouts = await Workout.find(Workout.user.id == current_user.id).to_list()
    return workouts

@router.post("/")
async def log_workout(data: WorkoutCreate, current_user: User = Depends(get_current_user)):
    workout = Workout(user=current_user, **data.dict())
    await workout.insert()
    return {"message": "Workout logged", "id": str(workout.id)}

@router.delete("/{workout_id}")
async def delete_workout(workout_id: str, current_user: User = Depends(get_current_user)):
    workout = await Workout.get(workout_id)
    if workout and str(workout.user.id) == str(current_user.id):
        await workout.delete()
    return {"message": "Deleted"}