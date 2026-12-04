from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.models import AuditLog, Entry, User
from app.security import get_csrf, require_user, verify_csrf
from app.services.analysis import analyze_entry
from app.templating import templates

router = APIRouter()


@router.get("/")
async def list_entries(
    request: Request,
    user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
):
    entries = (
        await db.scalars(
            select(Entry).where(Entry.owner_id == user.id).order_by(Entry.created_at.desc())
        )
    ).all()
    return templates.TemplateResponse(
        request=request,
        name="entries.html",
        context={
            "user": user,
            "csrf": get_csrf(request),
            "active": "entries",
            "entries": entries,
        },
    )


@router.get("/entries/new")
async def new_entry_page(
    request: Request,
    user: User = Depends(require_user),
):
    return templates.TemplateResponse(
        request=request,
        name="entry_form.html",
        context={
            "user": user,
            "csrf": get_csrf(request),
            "active": "new",
            "error": None,
            "form": {"work": "", "struggle": "", "intention": ""},
        },
    )


@router.post("/entries")
async def create_entry(
    request: Request,
    work: str = Form(...),
    struggle: str = Form(...),
    intention: str = Form(...),
    csrf: str = Form(...),
    user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
):
    verify_csrf(request, csrf)
    form = {
        "work": work.strip(),
        "struggle": struggle.strip(),
        "intention": intention.strip(),
    }
    if not all(form.values()):
        return templates.TemplateResponse(
            request=request,
            name="entry_form.html",
            context={
                "user": user,
                "csrf": get_csrf(request),
                "active": "new",
                "error": "All three fields are required.",
                "form": form,
            },
            status_code=400,
        )

    entry = Entry(owner_id=user.id, **form)
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    db.add(
        AuditLog(
            user_id=user.id,
            action="entry.create",
            entity="entry",
            entity_id=str(entry.id),
            detail="Created entry",
        )
    )
    await db.commit()
    return RedirectResponse(f"/entries/{entry.id}", status_code=303)


@router.get("/entries/{entry_id}")
async def entry_detail(
    request: Request,
    entry_id: int,
    user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
):
    entry = await db.scalar(select(Entry).where(Entry.id == entry_id, Entry.owner_id == user.id))
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    return templates.TemplateResponse(
        request=request,
        name="entry_detail.html",
        context={
            "user": user,
            "csrf": get_csrf(request),
            "active": "entries",
            "entry": entry,
        },
    )


@router.post("/entries/{entry_id}/analyze")
async def analyze(
    request: Request,
    entry_id: int,
    csrf: str = Form(...),
    user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
):
    verify_csrf(request, csrf)
    entry = await db.scalar(select(Entry).where(Entry.id == entry_id, Entry.owner_id == user.id))
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")

    entry.analysis_json = analyze_entry(entry.work, entry.struggle, entry.intention)
    db.add(
        AuditLog(
            user_id=user.id,
            action="entry.analyze",
            entity="entry",
            entity_id=str(entry.id),
            detail="Ran local analysis",
        )
    )
    await db.commit()
    return RedirectResponse(f"/entries/{entry_id}", status_code=303)


@router.post("/entries/{entry_id}/delete")
async def delete_entry(
    request: Request,
    entry_id: int,
    csrf: str = Form(...),
    user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
):
    verify_csrf(request, csrf)
    entry = await db.scalar(select(Entry).where(Entry.id == entry_id, Entry.owner_id == user.id))
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")

    await db.delete(entry)
    db.add(
        AuditLog(
            user_id=user.id,
            action="entry.delete",
            entity="entry",
            entity_id=str(entry_id),
            detail="Deleted entry",
        )
    )
    await db.commit()
    return RedirectResponse("/", status_code=303)
