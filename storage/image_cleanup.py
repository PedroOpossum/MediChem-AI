
from pathlib import Path

from database.database import (
    get_expired_uploaded_images,
    delete_uploaded_image_record
)


UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"


def cleanup_expired_images():
    expired_images = get_expired_uploaded_images()

    deleted_count = 0

    for image in expired_images:
        filename = Path(image["filename"]).name
        image_path = (UPLOAD_DIR / filename).resolve()

        # Only allow deletion inside the uploads directory.
        if image_path.parent != UPLOAD_DIR.resolve():
            continue

        try:
            if image_path.exists():
                image_path.unlink()

            delete_uploaded_image_record(image["id"])
            deleted_count += 1

        except OSError as error:
            print(f"Could not delete {filename}: {error}")

    print(f"Cleanup complete. Deleted {deleted_count} images.")

    return deleted_count
