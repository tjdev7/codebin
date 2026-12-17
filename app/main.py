import secrets
from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from sqlalchemy.orm import Session
from . import models, db


def utcnow() -> datetime:
    """Naive UTC — matches how SQLite/SQLAlchemy return DateTime columns."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


EXPIRY_OPTIONS = {
    "never": None,
    "1h": timedelta(hours=1),
    "1d": timedelta(days=1),
    "1w": timedelta(weeks=1),
}

# --- App setup ---
models.Base.metadata.create_all(bind=db.engine)

app = FastAPI(title="Codebin")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


# --- Schemas ---
class PasteCreate(BaseModel):
    content: str
    language: str = "text"
    expires_in: str = "never"
    burn_after_read: bool = False


# --- Helpers ---
def get_live_paste(db: Session, slug: str):
    """Fetch a paste, deleting and ignoring it if it has expired."""
    paste = db.query(models.Paste).filter(models.Paste.slug == slug).first()
    if not paste:
        return None
    if paste.expires_at and paste.expires_at < utcnow():
        db.delete(paste)
        db.commit()
        return None
    return paste


def consume_if_burn(db: Session, paste) -> None:
    """Delete a burn-after-read paste after its content has been served."""
    if paste.burn_after_read:
        db.delete(paste)
        db.commit()


# --- Routes ---
@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/paste")
def create_paste(paste: PasteCreate, db: Session = Depends(db.get_db)):
    slug = secrets.token_urlsafe(6)

    delta = EXPIRY_OPTIONS.get(paste.expires_in)
    expires_at = utcnow() + delta if delta else None

    new_paste = models.Paste(
        slug=slug,
        content=paste.content,
        language=paste.language,
        expires_at=expires_at,
        burn_after_read=paste.burn_after_read,
    )
    db.add(new_paste)
    db.commit()
    db.refresh(new_paste)
    return {"slug": slug, "url": f"/view/{slug}"}


@app.get("/view/{slug}", response_class=HTMLResponse)
def view_paste(request: Request, slug: str, db: Session = Depends(db.get_db)):
    paste = get_live_paste(db, slug)
    if not paste:
        return HTMLResponse("Paste not found", status_code=404)

    response = templates.TemplateResponse("view.html", {
        "request": request,
        "paste": paste,
        "expires_at": paste.expires_at,
        "burn_after_read": paste.burn_after_read,
    })

    # Template already rendered at this point — safe to delete.
    consume_if_burn(db, paste)
    return response


@app.get("/raw/{slug}", response_class=PlainTextResponse)
def raw_paste(slug: str, db: Session = Depends(db.get_db)):
    paste = get_live_paste(db, slug)
    if not paste:
        return PlainTextResponse("Not found", status_code=404)

    content = paste.content
    consume_if_burn(db, paste)
    return content