from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.database import init_db, close_db
from app.routers import auth, members, trainers, classes, bookings, workouts, progress, memberships, admin

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    print("Database connected")
    yield
    # Shutdown
    await close_db()
    print("Database disconnected")

app = FastAPI(title="Fitness & Gym Management API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(members.router)
app.include_router(classes.router)
app.include_router(workouts.router)
app.include_router(progress.router)
app.include_router(memberships.router)
app.include_router(admin.router)
app.include_router(trainers.router)
app.include_router(bookings.router)

@app.get("/")
async def root():
    return {"message": "Gym Management API is running"}