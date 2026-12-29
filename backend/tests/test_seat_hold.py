import asyncio
from collections import Counter
from app.db import SessionLocal
from app.models.seat import Seat, SeatStatus

async def test_concurrent_seat_hold(client, seed_data):
    seat_id, user_ids = seed_data

    # Build 100 POST coroutines without awaiting them yet
    requests = [
        client.post(
            f"/seats/{seat_id}/hold",
            headers={"X-User-Id": str(user_id)},
        )
        for user_id in user_ids
    ]

    # Run all 100 requests concurrently
    responses = await asyncio.gather(*requests)

    # Assert 1 winner (200) and 99 conflicts (409)
    counts = Counter(resp.status_code for resp in responses)
    assert counts[200] == 1
    assert counts[409] == 99

    # Identify which user got the 200 (asyncio.gather preserves order)
    winner_user_id = next(
        user_id
        for user_id, resp in zip(user_ids, responses)
        if resp.status_code == 200
    )

    # Verify in a new DB session that the seat is HELD by that user
    async with SessionLocal() as session:
        seat = await session.get(Seat, seat_id)
        assert seat is not None
        assert seat.status == SeatStatus.HELD
        assert seat.held_by == winner_user_id