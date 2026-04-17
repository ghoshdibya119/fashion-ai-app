import os
import shutil
import uuid
import logging
from pathlib import Path
from typing import Optional

from fastapi import (
    FastAPI,
    Request,
    UploadFile,
    File,
    Form,
    Depends,
    HTTPException,
    BackgroundTasks,
    Query
)
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import GarmentImage
from .ai_mock import classify_image
from .ai_openai import classify_image_with_openai

# ------------------- Logging -------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ------------------- Paths -------------------
BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
UPLOAD_DIR = PROJECT_ROOT / "app" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# ------------------- App Init -------------------
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Fashion Garment Classification App (Prod Ready)")

app.mount("/static", StaticFiles(directory=str(PROJECT_ROOT / "app" / "static")), name="static")
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

templates = Jinja2Templates(directory=str(PROJECT_ROOT / "app" / "templates"))

# ------------------- AI Selector -------------------
def get_classifier():
    if os.getenv("OPENAI_API_KEY"):
        return classify_image_with_openai
    return classify_image

# ------------------- Filters -------------------
def apply_filters(query, params):
    mapping = {
        "garment_type": GarmentImage.garment_type,
        "style": GarmentImage.style,
        "material": GarmentImage.material,
        "color_palette": GarmentImage.color_palette,
        "pattern": GarmentImage.pattern,
        "occasion": GarmentImage.occasion,
        "season": GarmentImage.season,
        "designer": GarmentImage.designer,
        "continent": GarmentImage.continent,
        "country": GarmentImage.country,
        "city": GarmentImage.city,
        "year": GarmentImage.year,
        "month": GarmentImage.month,
    }

    for key, column in mapping.items():
        value = params.get(key)
        if value:
            query = query.filter(column == value)

    search = params.get("q")
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            GarmentImage.description.like(pattern)
            | GarmentImage.annotation_notes.like(pattern)
            | GarmentImage.annotation_tags.like(pattern)
            | GarmentImage.trend_notes.like(pattern)
        )

    return query

def distinct_values(items, field):
    return sorted({getattr(item, field) for item in items if getattr(item, field)})

# ------------------- Background Task -------------------
def process_classification(image_path: str, item_id: int):
    from .database import SessionLocal
    db = SessionLocal()

    try:
        classifier = get_classifier()
        attrs = classifier(image_path)

        item = db.query(GarmentImage).filter(GarmentImage.id == item_id).first()
        if item:
            for key, value in attrs.model_dump().items():
                setattr(item, key, value)
            db.commit()

        logger.info(f"Classification completed for item {item_id}")

    except Exception as e:
        logger.error(f"Background classification failed: {e}")

    finally:
        db.close()

# ------------------- Routes -------------------

@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    params = dict(request.query_params)

    limit = int(params.get("limit", 20))
    offset = int(params.get("offset", 0))

    query = apply_filters(db.query(GarmentImage), params)

    items = (
        query.order_by(GarmentImage.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    all_items = db.query(GarmentImage).all()

    filter_options = {
        k: distinct_values(all_items, k)
        for k in [
            "garment_type", "style", "material", "color_palette",
            "pattern", "occasion", "season", "designer",
            "continent", "country", "city", "year", "month"
        ]
    }

    return templates.TemplateResponse("index.html", {
        "request": request,
        "items": items,
        "filter_options": filter_options,
        "params": params,
    })


@app.post("/upload")
async def upload_image(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    designer: str = Form("Unknown"),
    db: Session = Depends(get_db)
):
    if not file.filename.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
        raise HTTPException(status_code=400, detail="Only image files are allowed")

    # Safe filename
    ext = file.filename.split(".")[-1]
    safe_name = f"{uuid.uuid4()}.{ext}"
    save_path = UPLOAD_DIR / safe_name

    try:
        with save_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        logger.error(f"File saving failed: {e}")
        raise HTTPException(status_code=500, detail="File upload failed")

    # Create DB entry first
    row = GarmentImage(
        image_path=f"/uploads/{safe_name}",
        designer=designer,
        description="Processing...",
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    # Background classification
    background_tasks.add_task(process_classification, str(save_path), row.id)

    return RedirectResponse(url="/", status_code=303)


@app.post("/annotate/{item_id}")
def annotate(
    item_id: int,
    annotation_tags: str = Form(""),
    annotation_notes: str = Form(""),
    db: Session = Depends(get_db)
):
    item = db.query(GarmentImage).filter(GarmentImage.id == item_id).first()

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    item.annotation_tags = annotation_tags
    item.annotation_notes = annotation_notes
    db.commit()

    return RedirectResponse(url="/", status_code=303)


@app.get("/api/v1/items")
def items_api(
    request: Request,
    db: Session = Depends(get_db),
    limit: int = Query(20, le=100),
    offset: int = Query(0)
):
    params = dict(request.query_params)

    query = apply_filters(db.query(GarmentImage), params)

    items = query.offset(offset).limit(limit).all()

    return JSONResponse([
        {
            "id": i.id,
            "image_path": i.image_path,
            "designer": i.designer,
            "description": i.description,
            "garment_type": i.garment_type,
            "style": i.style,
            "material": i.material,
            "color_palette": i.color_palette,
            "pattern": i.pattern,
            "season": i.season,
            "occasion": i.occasion,
            "consumer_profile": i.consumer_profile,
            "trend_notes": i.trend_notes,
            "continent": i.continent,
            "country": i.country,
            "city": i.city,
            "year": i.year,
            "month": i.month,
            "annotation_tags": i.annotation_tags,
            "annotation_notes": i.annotation_notes,
        }
        for i in items
    ])