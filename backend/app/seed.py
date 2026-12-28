import asyncio
from datetime import datetime, timezone
from sqlalchemy import select
from app.db import engine, SessionLocal
from app.models.event import Event
from app.models.seat import Seat, SeatStatus
from app.models.user import User

# Dummy user
USER_EMAIL="test@example.com"

# The event details
EVENT_NAME = "Main Concert"
EVENT_VENUE = "stadium"
EVENT_STARTS_AT = datetime(2028, 6, 15, 19, 0, tzinfo=timezone.utc)

async def seed() -> None:
    try:
        # 1. Open a session with your existing SessionLocal
        async with SessionLocal() as session:

            # 2. Check if the user already exists
            user = await session.scalar(
                select(User).where(User.email == USER_EMAIL)
            )
            if user is None: # 3. If user doesn't exist, add user
                user = User(email=USER_EMAIL)
                session.add(user)
                await session.flush()
            else: # If user exists, don't add
                print(f"User with email '{USER_EMAIL}' already exists (id={user.id}). Skipping.")

            # 2. Check if the event already exists
            event = await session.scalar(
                select(Event).where(Event.name == EVENT_NAME)
            )
            if event is None: # 3. If event doesn't exist, add event
                event = Event(
                    name=EVENT_NAME,
                    venue=EVENT_VENUE,
                    starts_at=EVENT_STARTS_AT,
                )
                session.add(event)
                await session.flush()
            else: # If event exists, don't add
                print(f"Event '{EVENT_NAME}' already exists (id={event.id}). Skipping.")

            # 4. Check if seats exist
            existing_seat = await session.scalar(
                select(Seat.id).where(Seat.event_id == event.id).limit(1)
            )
            if existing_seat is None:
                # 5. Add if seats don't exist: Loop over 4 sections x 10 rows x 25 seats = 1,000 seats
                sections = ["A", "B", "C", "D"]
                seats = [
                    Seat(
                        event_id=event.id,
                        section=section,
                        row_label=str(row_label),
                        seat_number=seat_num,
                        price_cents=5000,
                        status=SeatStatus.AVAILABLE,
                        held_by=None,
                    )
                    for section in sections
                    for row_label in range(1, 11)  # 10 rows (1..10)
                    for seat_num in range(1, 26)  # 25 seats (1..25)
                ]
                session.add_all(seats)
            else:
                print(f"Seats for event '{EVENT_NAME}' already exist. Skipping.")

            # 6. Commit once at the end (all-or-nothing transaction)
            await session.commit()

    finally:
        # Dispose the engine cleanly when the script finishes
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())

# python -m app.seed
