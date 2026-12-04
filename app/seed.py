import logging

from sqlalchemy import select

from app.config import get_settings
from app.db import SessionLocal
from app.models import Entry, User
from app.security import hash_password

logger = logging.getLogger(__name__)


async def seed() -> None:
    settings = get_settings()
    if settings.alice_password == "change-me" or settings.bob_password == "change-me":
        logger.warning("Seed passwords are default values; change them before exposing the app.")

    async with SessionLocal() as db:
        alice = await db.scalar(select(User).where(User.email == settings.alice_email.lower()))
        if not alice:
            alice = User(
                email=settings.alice_email.lower(),
                password_hash=hash_password(settings.alice_password),
                role="admin",
            )
            db.add(alice)
            await db.commit()
            await db.refresh(alice)

        bob = await db.scalar(select(User).where(User.email == settings.bob_email.lower()))
        if not bob:
            bob = User(
                email=settings.bob_email.lower(),
                password_hash=hash_password(settings.bob_password),
                role="user",
            )
            db.add(bob)
            await db.commit()
            await db.refresh(bob)

        existing = await db.scalar(select(Entry).limit(1))
        if existing:
            return

        db.add_all(
            [
                Entry(
                    owner_id=alice.id,
                    work="Finished the Journal API capstone and added a frontend.",
                    struggle="Keeping every query scoped to the current user.",
                    intention="Add an IDOR regression test for every entry route.",
                ),
                Entry(
                    owner_id=alice.id,
                    work="Wrote the security notes for the journal deployment.",
                    struggle="Explaining session vs token trade-offs clearly.",
                    intention="Record a two-minute demo.",
                ),
                Entry(
                    owner_id=bob.id,
                    work="Created a separate account to test authorization.",
                    struggle="The app should not show Alice's entries here.",
                    intention="Try to access another user's entry by ID.",
                ),
            ]
        )
        await db.commit()
