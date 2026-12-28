import asyncio
from datetime import datetime, timezone
from sqlalchemy import select
from app.db import engine, SessionLocal
from app.models.event import Event
from app.models.seat import Seat, SeatStatus

# The event details
EVENT_NAME = "Main Concert"
EVENT_VENUE = "stadium"
EVENT_STARTS_AT = datetime(2026, 6, 15, 19, 0, tzinfo=timezone.utc)

async def seed() -> None:
    try:
        # 1. Open a session with your existing SessionLocal
        async with SessionLocal() as session:
            # 2. Stop if the event already exists (makes the script idempotent)
            existing_event = await session.scalar(
                select(Event).where(Event.name == EVENT_NAME)
            )
            if existing_event is not None:
                print(f"Event '{EVENT_NAME}' already exists (id={existing_event.id}). Skipping.")
                return

            # 3. Add the event and flush to populate event.id before committing
            event = Event(
                name=EVENT_NAME,
                venue=EVENT_VENUE,
                starts_at=EVENT_STARTS_AT
            )
            session.add(event)
            await session.flush()

            # 4. Loop over 4 sections x 10 rows x 25 seats = 1,000 seats
            sections = ["A", "B", "C", "D"]
            seats = [
                Seat(
                    event_id=event.id,
                    section=section,
                    row_label=str(row_label)+"-",
                    seat_number=seat_num,
                    price_cents=5000,
                    status=SeatStatus.AVAILABLE,
                    held_by=None,
                )
                for section in sections
                for row_label in range(1, 11)        # 10 rows (1..10)
                for seat_num in range(1, 26)   # 25 seats (1..25)
            ]

            session.add_all(seats)

            # 5. Commit once at the end (all-or-nothing transaction)
            await session.commit()
            print(f"Seeded event '{EVENT_NAME}' (id={event.id}) with {len(seats)} seats.")
    finally:
        # Dispose the engine cleanly when the script finishes
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
