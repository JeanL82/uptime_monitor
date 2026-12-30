from apscheduler.schedulers.asyncio import AsyncIOScheduler
from monitoring import check_all_sites

scheduler = AsyncIOScheduler()

def start_scheduler():
    if scheduler.running:
        return

    scheduler.add_job(
        check_all_sites,
        trigger="interval",
        minutes=1,
        id="periodic-site-checks",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    scheduler.start()

def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)