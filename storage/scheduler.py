from apscheduler.schedulers.blocking import BlockingScheduler

from storage.image_cleanup import cleanup_expired_images


scheduler = BlockingScheduler(timezone="UTC")

scheduler.add_job(
    cleanup_expired_images,
    trigger="interval",
    minutes=10,
    id="image_cleanup",
    max_instances=1,
    coalesce=True
)


if __name__ == "__main__":
    cleanup_expired_images()
    scheduler.start()
