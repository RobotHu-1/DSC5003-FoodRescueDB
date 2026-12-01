from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers.food_batches import router as food_batches_router
from app.routers.reservations import router as reservations_router
from app.routers.users import router as users_router


app = FastAPI(title="FoodRescueDB API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(users_router)
app.include_router(food_batches_router)
app.include_router(reservations_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}

