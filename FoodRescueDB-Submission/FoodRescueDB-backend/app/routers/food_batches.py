from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.auth import get_current_user, require_role
from app.database import get_db
from app.models import FoodBatch, FoodBatchStatus, User, UserRole
from app.schemas import FoodBatchClose, FoodBatchCreate, FoodBatchRead


router = APIRouter(prefix="/food-batches", tags=["food batches"])


@router.post("", response_model=FoodBatchRead, status_code=status.HTTP_201_CREATED)
def create_food_batch(
    batch_data: FoodBatchCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("provider", "admin")),
):
    provider_id = current_user.id
    acting_as = None
    if current_user.role == UserRole.ADMIN and batch_data.on_behalf_of_user_id is None:
        raise HTTPException(
            status_code=400,
            detail="Admins must select a provider when publishing a batch",
        )
    if batch_data.on_behalf_of_user_id is not None:
        if current_user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only admins can act on behalf of another user",
            )
        target = db.get(User, batch_data.on_behalf_of_user_id)
        if target is None or target.role != UserRole.PROVIDER:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="on_behalf_of user must be a provider",
            )
        provider_id = target.id
        acting_as = target.id

    batch = FoodBatch(
        provider_id=provider_id,
        title=batch_data.title,
        description=batch_data.description,
        quantity_total=batch_data.quantity_total,
        quantity_available=batch_data.quantity_total,
        unit=batch_data.unit,
        pickup_location=batch_data.pickup_location,
        pickup_start=batch_data.pickup_start,
        pickup_end=batch_data.pickup_end,
        status=FoodBatchStatus.AVAILABLE,
        created_by_user_id=current_user.id,
        acting_as_user_id=acting_as,
    )
    db.add(batch)
    db.commit()
    db.refresh(batch)
    return batch


@router.get("", response_model=list[FoodBatchRead])
def list_food_batches(
    batch_status: FoodBatchStatus | None = Query(default=None, alias="status"),
    provider_id: int | None = Query(default=None, gt=0),
    available_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(FoodBatch)
    if current_user.role == UserRole.PROVIDER:
        query = query.where(FoodBatch.provider_id == current_user.id)
    elif provider_id is not None:
        query = query.where(FoodBatch.provider_id == provider_id)
    if batch_status is not None:
        query = query.where(FoodBatch.status == batch_status)
    if available_only:
        query = query.where(
            FoodBatch.status == FoodBatchStatus.AVAILABLE,
            FoodBatch.quantity_available > 0,
            FoodBatch.pickup_end > datetime.now(timezone.utc),
        )
    query = query.order_by(FoodBatch.pickup_start, FoodBatch.id)
    return list(db.scalars(query).all())


@router.get("/{batch_id}", response_model=FoodBatchRead)
def get_food_batch(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    batch = db.get(FoodBatch, batch_id)
    if batch is None:
        raise HTTPException(status_code=404, detail="Food batch not found")
    return batch


@router.post("/{batch_id}/close", response_model=FoodBatchRead)
def close_food_batch(
    batch_id: int,
    action: FoodBatchClose,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("provider", "admin")),
):
    conditions = [
        FoodBatch.id == batch_id,
        FoodBatch.status == FoodBatchStatus.AVAILABLE,
    ]
    if current_user.role != UserRole.ADMIN:
        conditions.append(FoodBatch.provider_id == current_user.id)

    result = db.execute(
        update(FoodBatch)
        .where(*conditions)
        .values(
            status=FoodBatchStatus.CLOSED,
            updated_at=datetime.now(timezone.utc),
        )
        .returning(FoodBatch.id)
    )
    if result.first() is not None:
        db.commit()
        return db.get(FoodBatch, batch_id)

    db.rollback()
    batch = db.get(FoodBatch, batch_id)
    if batch is None:
        raise HTTPException(status_code=404, detail="Food batch not found")
    if current_user.role != UserRole.ADMIN and batch.provider_id != current_user.id:
        raise HTTPException(status_code=403, detail="Provider does not own this batch")
    if batch.status == FoodBatchStatus.CLOSED:
        return batch
    if batch.status == FoodBatchStatus.EXHAUSTED:
        raise HTTPException(status_code=409, detail="Exhausted batches cannot be closed")
    raise HTTPException(status_code=409, detail="Food batch is not available")
