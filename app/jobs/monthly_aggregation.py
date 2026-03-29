"""
Monthly aggregation job.

Aggregates the `events` collection into `events_monthly_stats_YYYYMM`.
Each document in the target collection represents one (day, module, action, level, source)
combination with counts and average duration.
"""

from datetime import datetime, timezone

from motor.motor_asyncio import AsyncIOMotorClient

from app.core.config import get_settings


async def run_monthly_aggregation(year: int, month: int) -> int:
    """
    Aggregate events for the given month into a stats collection.

    Returns the number of stat documents written.
    """
    settings = get_settings()
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.MONGODB_DB]

    start = datetime(year, month, 1, tzinfo=timezone.utc)
    if month == 12:
        end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    else:
        end = datetime(year, month + 1, 1, tzinfo=timezone.utc)

    target_name = f"events_monthly_stats_{year}{month:02d}"

    pipeline = [
        {"$match": {"timestamp": {"$gte": start, "$lt": end}}},
        {
            "$group": {
                "_id": {
                    "day": {"$dayOfMonth": "$timestamp"},
                    "source": "$source",
                    "module": "$module",
                    "action": "$action",
                    "level": "$level",
                    "type": "$type",
                },
                "count": {"$sum": 1},
                "avg_duration_ms": {"$avg": "$duration_ms"},
                "max_duration_ms": {"$max": "$duration_ms"},
                "min_duration_ms": {"$min": "$duration_ms"},
                "error_count": {
                    "$sum": {"$cond": [{"$gte": ["$status_code", 400]}, 1, 0]}
                },
                "unique_users": {"$addToSet": "$user_id"},
            },
        },
        {
            "$project": {
                "_id": 0,
                "day": "$_id.day",
                "source": "$_id.source",
                "module": "$_id.module",
                "action": "$_id.action",
                "level": "$_id.level",
                "type": "$_id.type",
                "count": 1,
                "avg_duration_ms": {"$round": ["$avg_duration_ms", 2]},
                "max_duration_ms": 1,
                "min_duration_ms": 1,
                "error_count": 1,
                "unique_user_count": {"$size": "$unique_users"},
            },
        },
        {"$sort": {"day": 1, "module": 1, "action": 1}},
    ]

    cursor = db["events"].aggregate(pipeline)
    docs = await cursor.to_list(length=None)

    if docs:
        target = db[target_name]
        await target.drop()
        await target.insert_many(docs)

    return len(docs)
