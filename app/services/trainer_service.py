from app.models.trainer import Trainer
from app.models.user import User
from app.models.class_schedule import ClassSchedule
from typing import List

async def get_trainer_by_user(user: User):
    return await Trainer.find_one(Trainer.user.id == user.id, fetch_links=True)

async def get_trainer_classes(user: User) -> List[ClassSchedule]:
    return await ClassSchedule.find(
        ClassSchedule.trainer.id == user.id,
        ClassSchedule.is_cancelled == False
    ).to_list()

async def get_trainer_stats(user: User) -> dict:
    classes = await get_trainer_classes(user)
    total_students = sum(c.enrolled_count for c in classes)
    return {
        "total_classes": len(classes),
        "total_students": total_students,
        "upcoming_classes": [c for c in classes if c.start_time > __import__('datetime').datetime.utcnow()]
    }