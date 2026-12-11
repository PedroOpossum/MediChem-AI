
import uuid
from pathlib import Path

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    BackgroundTasks,
    HTTPException
)
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from chemistry.chemical_retrieval import get_compound
from chemistry.molecular_validation import validate_smiles
from research_agent.research_agent import (
    investigate_medication_pair,
    investigate_reaction
)
from vision.ingredient_extraction import extract_sections

from database.database import (
    initialize_database,
    save_medication,
    get_medication_ingredients
)

initialize_database()

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = BASE_DIR / "uploads"

UPLOAD_DIR.mkdir(exist_ok=True)

MAX_IMAGE_SIZE = 10 * 1024 * 1024

ALLOWED_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp"
}

app = FastAPI(
    title="MediChem AI",
    description="Chemical research and reaction investigation API",
    version="0.1.0"
)

app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)

# Temporary job storage.
# We will move this into SQLite later.
jobs = {}


class SMILESRequest(BaseModel):
    smiles: str


class ReactionRequest(BaseModel):
    ingredient_a: str
    ingredient_b: str


@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health():
    return {
        "application": "MediChem AI",
        "status": "running"
    }


@app.get("/chemical/{name}")
def chemical_lookup(name: str):
    result = get_compound(name)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Compound not found."
        )

    return result


@app.post("/validate-smiles")
def smiles_validation(request: SMILESRequest):
    return validate_smiles(request.smiles)


@app.post("/research-reaction")
def reaction_research(request: ReactionRequest):
    if request.ingredient_a.lower() == request.ingredient_b.lower():
        raise HTTPException(
            status_code=400,
            detail="Please provide two different ingredients."
        )

    return investigate_reaction(
        request.ingredient_a,
        request.ingredient_b
    )


def process_uploaded_images(
    job_id: str,
    image_a_path: str,
    image_b_path: str
):
    """
    Background processing entry point.

    Future pipeline:
    1. Detect medication boxes.
    2. Extract text using OCR.
    3. Identify active ingredients.
    4. Retrieve chemical structures.
    5. Search documented reactions.
    6. Generate candidate products.
    7. Validate and assess evidence.
    """

    jobs[job_id]["status"] = "processing"
    jobs[job_id]["stage"] = "Preparing uploaded images"

    try:
        # Verify that both uploaded files exist.
        if not Path(image_a_path).is_file():
            raise FileNotFoundError("Image A was not found.")

        if not Path(image_b_path).is_file():
            raise FileNotFoundError("Image B was not found.")

        # TODO: Connect YOLO, OCR, chemical retrieval,
        # reaction research, and Chemformer here.

        jobs[job_id]["status"] = "awaiting_pipeline"
        jobs[job_id]["stage"] = (
            "Images received. Chemical analysis modules "
            "have not yet been connected."
        )

    except Exception as error:
        jobs[job_id]["status"] = "failed"
        jobs[job_id]["error"] = str(error)


@app.post("/api/analyze")
async def analyze_images(
    background_tasks: BackgroundTasks,
    image_a: UploadFile = File(...),
    image_b: UploadFile = File(...)
):
    uploaded_files = []
    
    try:
        for uploaded_image in (image_a, image_b):

            if uploaded_image.content_type not in ALLOWED_TYPES:
                raise HTTPException(
                    status_code=400,
                    detail="Only JPEG, PNG, and WebP images are supported."
                )

            contents = await uploaded_image.read()

            if not contents:
                raise HTTPException(
                    status_code=400,
                    detail="An uploaded image is empty."
                )

            if len(contents) > MAX_IMAGE_SIZE:
                raise HTTPException(
                    status_code=413,
                    detail="Each image must be 10 MB or smaller."
                )

            extension = ALLOWED_TYPES[uploaded_image.content_type]

            filename = f"{uuid.uuid4().hex}{extension}"
            file_path = UPLOAD_DIR / filename

            file_path.write_bytes(contents)
            uploaded_files.append(str(file_path))

        job_id = str(uuid.uuid4())

        jobs[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "stage": "Waiting for background processing",
            "result": None,
            "error": None
        }

        background_tasks.add_task(
            process_uploaded_images,
            job_id,
            uploaded_files[0],
            uploaded_files[1]
        )

        return {
            "job_id": job_id,
            "status": "queued",
            "message": "Images submitted successfully."
        }

    except Exception:
        for file_path in uploaded_files:
            Path(file_path).unlink(missing_ok=True)
        raise


@app.get("/api/jobs/{job_id}")
def get_job_status(job_id: str):

    job = jobs.get(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found."
        )

    return job
