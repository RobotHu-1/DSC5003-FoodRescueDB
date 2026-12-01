from datetime import datetime, timezone

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models import FoodBatchStatus, ReservationStatus, UserRole


class UserCreate(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    full_name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8, max_length=128)
    role: UserRole

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        value = value.strip().lower()
        if "@" not in value or value.startswith("@") or value.endswith("@"):
            raise ValueError("Enter a valid email address")
        return value

    @field_validator("full_name", mode="before")
    @classmethod
    def strip_full_name(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    role: UserRole
    created_at: datetime


class LoginRequest(BaseModel):
    role: UserRole
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        value = value.strip().lower()
        if "@" not in value or value.startswith("@") or value.endswith("@"):
            raise ValueError("Enter a valid email address")
        return value


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead


class FoodBatchCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    quantity_total: int = Field(gt=0, le=100000)
    unit: str = Field(default="serving", min_length=1, max_length=30)
    pickup_location: str = Field(min_length=1, max_length=255)
    pickup_start: AwareDatetime
    pickup_end: AwareDatetime
    on_behalf_of_user_id: int | None = Field(default=None, gt=0)

    @field_validator("title", "unit", "pickup_location", mode="before")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value

    @model_validator(mode="after")
    def validate_pickup_window(self):
        self.pickup_start = self.pickup_start.astimezone(timezone.utc)
        self.pickup_end = self.pickup_end.astimezone(timezone.utc)
        if self.pickup_end <= self.pickup_start:
            raise ValueError("pickup_end must be after pickup_start")
        return self


class FoodBatchRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    provider_id: int
    title: str
    description: str | None
    quantity_total: int
    quantity_available: int
    unit: str
    pickup_location: str
    pickup_start: datetime
    pickup_end: datetime
    status: FoodBatchStatus
    created_at: datetime
    updated_at: datetime
    created_by_user_id: int | None
    acting_as_user_id: int | None


class FoodBatchClose(BaseModel):
    pass


class ReservationCreate(BaseModel):
    food_batch_id: int = Field(gt=0)


class ReservationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    food_batch_id: int
    student_id: int
    pickup_code: str | None
    status: ReservationStatus
    created_at: datetime
    updated_at: datetime
    collected_at: datetime | None
    created_by_user_id: int | None
    acting_as_user_id: int | None


class ReservationCollect(BaseModel):
    pickup_code: str = Field(min_length=1, max_length=16)
