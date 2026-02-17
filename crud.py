from typing import List, Optional

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from . import models, schemas


def get_member(db: Session, member_id: int) -> Optional[models.Member]:
    return db.get(models.Member, member_id)


def get_members(
    db: Session, skip: int = 0, limit: int = 50, query: Optional[str] = None
) -> List[models.Member]:
    stmt = select(models.Member)
    if query:
        like = f"%{query}%"
        stmt = stmt.where(
            or_(
                models.Member.first_name.ilike(like),
                models.Member.last_name.ilike(like),
                models.Member.email.ilike(like),
                models.Member.tags.ilike(like),
            )
        )
    stmt = stmt.order_by(models.Member.created_at.desc()).offset(skip).limit(limit)
    return list(db.execute(stmt).scalars())


def create_member(db: Session, member_in: schemas.MemberCreate) -> models.Member:
    member = models.Member(**member_in.model_fields_set, **member_in.model_dump())
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


def update_member(
    db: Session, member: models.Member, member_in: schemas.MemberUpdate
) -> models.Member:
    data = member_in.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(member, field, value)
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


def delete_member(db: Session, member: models.Member) -> None:
    db.delete(member)
    db.commit()

