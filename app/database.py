from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from app.config import settings
from app.models.user import User
from app.models.member import Member
from app.models.trainer import Trainer
from app.models.membership import Membership
from app.models.subscription import Subscription
from app.models.class_schedule import ClassSchedule
from app.models.booking import Booking
from app.models.workout import Workout
from app.models.progress import Progress

async def init_db():
    client = AsyncIOMotorClient(settings.MONGO_URL)
    await init_beanie(
        database=client[settings.DB_NAME],
        document_models=[
            User, Member, Trainer, Membership,
            Subscription, ClassSchedule, Booking, Workout, Progress
        ]
    )

async def close_db():
    global client

    if client:
        client.close()