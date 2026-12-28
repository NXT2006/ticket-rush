from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.seat import Seat, SeatStatus
from app.db import get_db


router = APIRouter()


class SeatHoldResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: SeatStatus
    hold_expires_at: datetime


@router.post("/seats/{seat_id}/hold", response_model=SeatHoldResponse)
async def seat_hold(
        seat_id: int,
        user_id: int = Header(alias="X-User-Id"),
        db: AsyncSession = Depends(get_db)
    ):

    # The atomic update
    stmt = (
        # Tells SQLAlchemy which model we're updating
        update(Seat)
        # Only update the row if both are true
        .where(Seat.id == seat_id, Seat.status == SeatStatus.AVAILABLE)
        # Sets the new column values on that row
        .values(
            status=SeatStatus.HELD,
            held_by=user_id,
            hold_expires_at=func.now() + timedelta(minutes=10),
        )
        # After updating the row, hand that Seat row back in the result
        # If no row matched the .where(...), nothing comes back
        .returning(Seat)
    )
    result = await db.execute(stmt)


    # Handle the result
    seat = result.scalar_one_or_none()
    if seat is not None:
        await db.commit()
        return seat

    existing_id = (
        await db.execute(select(Seat.id).where(Seat.id == seat_id))
    ).scalar_one_or_none()

    if existing_id is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Seat not found"
        )
    raise HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="Seat is not available"
    )


