import os

# Forces engine to connect to ticketrush_test instead of main database
os.environ["POSTGRES_DB"] = "ticketrush_test"

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete
from datetime import datetime, timezone, timedelta
from app.main import app
from app.db import engine, SessionLocal
from app.models import Event, Seat, User, SeatStatus

# Connects to FastAPI app directly in memory instead of starting uvicorn on a network port
@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac

@pytest.fixture
async def seed_data():
    assert engine.url.database and engine.url.database.endswith("_test")

    async with SessionLocal() as session:
        # Delete child rows before parent rows (foreign key order)
        await session.execute(delete(Seat))
        await session.execute(delete(Event))
        await session.execute(delete(User))

        # Insert 100 users
        users = [User(email=f"user{i}@example.com") for i in range(100)]
        session.add_all(users)

        # Insert 1 event
        event = Event(
            name="Test Event",
            venue="Test Venue",
            starts_at=datetime.now(timezone.utc) + timedelta(days=1)
        )
        session.add(event)

        # Flush so users and event get their generated IDs
        await session.flush()

        # Insert 1 seat linked to the event
        seat = Seat(
            event_id=event.id,
            section="A",
            row_label="1",
            seat_number=1,
            price_cents=5000,
            status=SeatStatus.AVAILABLE,
        )
        session.add(seat)

        await session.commit()

        seat_id = seat.id
        user_ids = [u.id for u in users]

    yield seat_id, user_ids

    # Cleanup: clear pooled connections tied to this test's event loop; next test's event loop starts clean
    await engine.dispose()
