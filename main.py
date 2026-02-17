from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import Base, engine, get_db

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="Member Tracker")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db), q: Optional[str] = None):
    members = crud.get_members(db, query=q)
    return templates.TemplateResponse(
        "members_list.html",
        {
            "request": request,
            "members": members,
            "query": q or "",
            "total": len(members),
        },
    )


@app.get("/members/new", response_class=HTMLResponse)
def new_member(request: Request):
    return templates.TemplateResponse(
        "member_form.html",
        {"request": request, "member": None},
    )


@app.post("/members")
def create_member(
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    phone: Optional[str] = Form(None),
    status: str = Form("active"),
    membership_type: Optional[str] = Form(None),
    tags: Optional[str] = Form(None),
    notes: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    member_in = schemas.MemberCreate(
        first_name=first_name,
        last_name=last_name,
        email=email,
        phone=phone,
        status=status,
        membership_type=membership_type,
        tags=tags,
        notes=notes,
    )
    crud.create_member(db, member_in)
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)


@app.get("/members/{member_id}", response_class=HTMLResponse)
def member_detail(
    member_id: int, request: Request, db: Session = Depends(get_db)
):
    member = crud.get_member(db, member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    return templates.TemplateResponse(
        "member_detail.html",
        {"request": request, "member": member},
    )


@app.get("/members/{member_id}/edit", response_class=HTMLResponse)
def edit_member(
    member_id: int, request: Request, db: Session = Depends(get_db)
):
    member = crud.get_member(db, member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    return templates.TemplateResponse(
        "member_form.html",
        {"request": request, "member": member},
    )


@app.post("/members/{member_id}")
def update_member(
    member_id: int,
    first_name: Optional[str] = Form(None),
    last_name: Optional[str] = Form(None),
    phone: Optional[str] = Form(None),
    status: Optional[str] = Form(None),
    membership_type: Optional[str] = Form(None),
    tags: Optional[str] = Form(None),
    notes: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    member = crud.get_member(db, member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    member_in = schemas.MemberUpdate(
        first_name=first_name,
        last_name=last_name,
        phone=phone,
        status=status,
        membership_type=membership_type,
        tags=tags,
        notes=notes,
    )
    crud.update_member(db, member, member_in)
    return RedirectResponse(
        url=f"/members/{member_id}", status_code=status.HTTP_303_SEE_OTHER
    )


@app.post("/members/{member_id}/delete")
def delete_member(member_id: int, db: Session = Depends(get_db)):
    member = crud.get_member(db, member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    crud.delete_member(db, member)
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)

