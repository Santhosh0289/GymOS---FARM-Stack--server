from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ExerciseOut(BaseModel):
    name: str
    sets: Optional[int]
    reps: Optional[int]
    weight_kg: Optional[float]
    duration_minutes: Optional[int]
    distance_km: Optional[float]
    notes: Optional[str]

class WorkoutOut(BaseModel):
    id: str
    title: str
    date: datetime
    exercises: List[dict]
    total_duration_minutes: Optional[int]
    calories_burned: Optional[int]
    notes: Optional[str]
    created_at: datetime
    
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