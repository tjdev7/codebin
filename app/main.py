import secrets
from datetime import datetime
from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from sqlalchemy.orm import Session
from . import models, db

# --- App setup ---
models.Base.metadata.create_all(bind=db.engine)
app = FastAPI()
templates = Jinja2Templates(directory="app/templates")


# --- Schemas ---
class PasteCreate(BaseModel):
    content: str
    language: str = "text"


# --- Routes ---
@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/paste")
def create_paste(paste: PasteCreate, db: Session = Depends(db.get_db)):
    slug = secrets.token_urlsafe(6)
    new_paste = models.Paste(slug=slug, content=paste.content, language=paste.language)
    db.add(new_paste)
    db.commit()
    db.refresh(new_paste)
    return {"slug": slug, "url": f"/view/{slug}"}


@app.get("/view/{slug}", response_class=HTMLResponse)
def view_paste(request: Request, slug: str, db: Session = Depends(db.get_db)):
    paste = db.query(models.Paste).filter(models.Paste.slug == slug).first()
    if not paste:
        return HTMLResponse("Paste not found", status_code=404)
    return templates.TemplateResponse("view.html", {"request": request, "paste": paste})


# --- Raw view goes here, with the other routes ---
@app.get("/raw/{slug}", response_class=PlainTextResponse)
def raw_paste(slug: str, db: Session = Depends(db.get_db)):
    paste = db.query(models.Paste).filter(models.Paste.slug == slug).first()
    if not paste:
        return PlainTextResponse("Not found", status_code=404)
    return paste.content