from datetime import datetime, timezone
from fastapi import FastAPI, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from . import models, schemas, utils
from .database import engine, get_db

# Create database tables on startup
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Python URL Shortener API")

@app.post("/api/shorten", response_model=schemas.URLResponse, status_code=status.HTTP_201_CREATED)
def create_short_url(payload: schemas.URLCreate, request: Request, db: Session = Depends(get_db)):
    if payload.custom_alias:
        existing = db.query(models.URL).filter(models.URL.short_code == payload.custom_alias).first()
        if existing:
            raise HTTPException(status_code=409, detail="Custom alias is already in use.")
        code = payload.custom_alias
    else:
        # Generate a unique short code and retry if a collision occurs
        code = utils.generate_short_code()
        while db.query(models.URL).filter(models.URL.short_code == code).first():
            code = utils.generate_short_code()

    db_url = models.URL(
        original_url=str(payload.original_url),
        short_code=code,
        expires_at=payload.expires_at
    )
    db.add(db_url)
    db.commit()
    db.refresh(db_url)

    base_url = str(request.base_url).rstrip("/")
    return schemas.URLResponse(
        short_code=db_url.short_code,
        short_url=f"{base_url}/{db_url.short_code}",
        original_url=db_url.original_url,
        created_at=db_url.created_at
    )

@app.get("/{short_code}")
def redirect_to_original(short_code: str, request: Request, db: Session = Depends(get_db)):
    db_url = db.query(models.URL).filter(
        models.URL.short_code == short_code,
        models.URL.is_active == True
    ).first()

    if not db_url:
        raise HTTPException(status_code=404, detail="Short URL not found.")

    if db_url.expires_at and db_url.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise HTTPException(status_code=410, detail="This link has expired.")

    # Record click analytics
    click = models.ClickLog(
        url_id=db_url.id,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None
    )
    db.add(click)
    db.commit()

    return RedirectResponse(url=db_url.original_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)

@app.get("/api/stats/{short_code}", response_model=schemas.URLStats)
def get_url_stats(short_code: str, db: Session = Depends(get_db)):
    db_url = db.query(models.URL).filter(models.URL.short_code == short_code).first()
    if not db_url:
        raise HTTPException(status_code=404, detail="Short URL not found.")

    recent = [
        schemas.ClickDetail(
            clicked_at=c.clicked_at,
            user_agent=c.user_agent,
            ip_address=c.ip_address
        )
        for c in db_url.clicks[-10:]  # Last 10 clicks
    ]

    return schemas.URLStats(
        short_code=db_url.short_code,
        original_url=db_url.original_url,
        total_clicks=len(db_url.clicks),
        recent_clicks=recent
    )