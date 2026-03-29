"""Metrics aggregation service.

Runs MongoDB aggregation pipelines on the events collection to produce
real-time summary metrics (last 24h).
"""

from datetime import datetime, timedelta, timezone

from motor.motor_asyncio import AsyncIOMotorClient

from app.core.config import get_settings


def _get_db():
    settings = get_settings()
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    return client[settings.MONGODB_DB]


async def get_summary() -> dict:
    """Return a dashboard-friendly metrics summary for the last 24 hours."""
    db = _get_db()
    events = db["events"]
    since = datetime.now(timezone.utc) - timedelta(hours=24)

    match_stage = {"$match": {"timestamp": {"$gte": since}}}

    # 1. Requests per hour
    requests_per_hour_pipeline = [
        match_stage,
        {
            "$group": {
                "_id": {"$hour": "$timestamp"},
                "count": {"$sum": 1},
            }
        },
        {"$sort": {"_id": 1}},
        {"$project": {"_id": 0, "hour": "$_id", "count": 1}},
    ]

    # 2. Error rate by module
    error_rate_pipeline = [
        match_stage,
        {
            "$group": {
                "_id": "$module",
                "total": {"$sum": 1},
                "errors": {
                    "$sum": {"$cond": [{"$in": ["$level", ["error", "fatal"]]}, 1, 0]}
                },
            }
        },
        {
            "$project": {
                "_id": 0,
                "module": "$_id",
                "total": 1,
                "errors": 1,
                "error_rate": {
                    "$round": [
                        {"$multiply": [{"$divide": ["$errors", "$total"]}, 100]},
                        2,
                    ]
                },
            }
        },
        {"$sort": {"errors": -1}},
    ]

    # 3. Payment stats
    payment_pipeline = [
        {"$match": {"timestamp": {"$gte": since}, "module": "payments"}},
        {
            "$group": {
                "_id": "$action",
                "count": {"$sum": 1},
            }
        },
        {"$project": {"_id": 0, "action": "$_id", "count": 1}},
    ]

    # 4. Average response time by route (top 10 slowest)
    latency_pipeline = [
        {"$match": {"timestamp": {"$gte": since}, "duration_ms": {"$ne": None}}},
        {
            "$group": {
                "_id": {"method": "$http_method", "path": "$path"},
                "avg_ms": {"$avg": "$duration_ms"},
                "p95_ms": {"$max": "$duration_ms"},
                "count": {"$sum": 1},
            }
        },
        {
            "$project": {
                "_id": 0,
                "method": "$_id.method",
                "path": "$_id.path",
                "avg_ms": {"$round": ["$avg_ms", 2]},
                "p95_ms": {"$round": ["$p95_ms", 2]},
                "count": 1,
            }
        },
        {"$sort": {"avg_ms": -1}},
        {"$limit": 10},
    ]

    # 5. Top erroring routes
    top_errors_pipeline = [
        {"$match": {"timestamp": {"$gte": since}, "level": {"$in": ["error", "fatal"]}}},
        {
            "$group": {
                "_id": {"method": "$http_method", "path": "$path"},
                "count": {"$sum": 1},
            }
        },
        {
            "$project": {
                "_id": 0,
                "method": "$_id.method",
                "path": "$_id.path",
                "count": 1,
            }
        },
        {"$sort": {"count": -1}},
        {"$limit": 10},
    ]

    # 6. Events by source
    by_source_pipeline = [
        match_stage,
        {"$group": {"_id": "$source", "count": {"$sum": 1}}},
        {"$project": {"_id": 0, "source": "$_id", "count": 1}},
    ]

    # Run all pipelines
    (
        requests_per_hour,
        error_rate,
        payments,
        latency,
        top_errors,
        by_source,
    ) = await _run_pipelines(
        events,
        requests_per_hour_pipeline,
        error_rate_pipeline,
        payment_pipeline,
        latency_pipeline,
        top_errors_pipeline,
        by_source_pipeline,
    )

    return {
        "period": "last_24h",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "requests_per_hour": requests_per_hour,
        "error_rate_by_module": error_rate,
        "payment_stats": payments,
        "slowest_routes": latency,
        "top_erroring_routes": top_errors,
        "events_by_source": by_source,
    }


async def _run_pipelines(collection, *pipelines):
    results = []
    for pipeline in pipelines:
        cursor = collection.aggregate(pipeline)
        results.append(await cursor.to_list(length=100))
    return results
