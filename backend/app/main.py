from fastapi import FastAPI
from sqlalchemy import text

from app.database import engine
from app.routers import resort
from app.routers import room
from app.routers import auth
from app.routers.booking import router as booking_router
from app.routers.review import router as review_router
from app.routers.experience import router as experience_router
from app.routers import resort_image
from app.routers import favorite
from app.routers import notifications
from app.routers import amenity
from app.routers import service_request
from app.routers import housekeeping
from app.routers import maintenance
from app.routers import staff
from fastapi.middleware.cors import CORSMiddleware

from app.routers import ai_chat

app = FastAPI(
    title="StayScape API",
    description="Smart Resort Booking and Experience Management System",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://stay-scape-weld.vercel.app",
        "https://stay-scape-git-main-stay-scape2.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Register Resort Router
app.include_router(resort.router)
app.include_router(room.router)
app.include_router(auth.router)
app.include_router(booking_router)
app.include_router(review_router)
app.include_router(experience_router)
app.include_router(resort_image.router)
app.include_router(favorite.router)
app.include_router(notifications.router)
app.include_router(amenity.router)
app.include_router(service_request.router)
app.include_router(housekeeping.router)
app.include_router(maintenance.router)
app.include_router(staff.router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(ai_chat.router)
@app.get("/")
def home():
    return {
        "message": "Welcome to StayScape!",
        "status": "Backend is running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/database-test")
def database_test():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "message": "PostgreSQL connected successfully!",
            "database": "stayscape_db"
        }

    except Exception as e:
        return {
            "message": "Database connection failed",
            "error": str(e)
        }