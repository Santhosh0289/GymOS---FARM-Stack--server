from fastapi import HTTPException, status
from typing import List
from datetime import datetime

from app.models.user import User
from app.models.progress import Progress
from app.schemas.progress import ProgressCreate


class ProgressService:

    @staticmethod
    async def get_my_progress(current_user: User) -> List[Progress]:
        """Get all progress records for the current user, sorted by date"""
        records = await Progress.find(
            Progress.user.id == current_user.id
        ).sort(Progress.date).to_list()
        return records

    @staticmethod
    async def add_progress(data: ProgressCreate, current_user: User) -> Progress:
        """Add a new progress record for the user"""
        
        # Optional: You can add validation here (e.g., prevent future dates, duplicate entries, etc.)
        if data.date > datetime.utcnow().date():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Progress date cannot be in the future"
            )

        # Optional: Check for duplicate entry on the same date
        existing = await Progress.find_one(
            Progress.user.id == current_user.id,
            Progress.date == data.date
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Progress record already exists for this date"
            )

        record = Progress(
            user=current_user,
            **data.model_dump()          # Better than .dict() in Pydantic v2
        )
        
        await record.insert()
        return record

    @staticmethod
    async def get_progress_by_id(progress_id: str, current_user: User) -> Progress:
        """Get a specific progress record (with ownership check)"""
        record = await Progress.get(progress_id)
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Progress record not found"
            )
        
        if str(record.user.id) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only view your own progress records"
            )
        
        return record


# Global service instance
progress_service = ProgressService()