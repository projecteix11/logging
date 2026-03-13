"""
Monthly aggregation job.

Aggregates the `events` collection into `events_monthly_stats_YYYYMM`.
Wire this into APScheduler in a future phase.
"""


async def run_monthly_aggregation(year: int, month: int) -> None:
    """
    Aggregate events for the given month into a stats collection.

    Target collection: events_monthly_stats_{YYYYMM}
    """
    # TODO: implement with Motor aggregation pipeline
    target_collection = f"events_monthly_stats_{year}{month:02d}"
    raise NotImplementedError(f"Aggregation into {target_collection} not yet implemented")
