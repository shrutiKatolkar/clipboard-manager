from sqlalchemy.orm import Session
from sqlalchemy import or_
import models
import schemas


def create_clip(db: Session, clip: schemas.ClipCreate):
    # Check if this exact content already exists anywhere in history
    existing = db.query(models.ClipItem).filter(
        models.ClipItem.content == clip.content
    ).first()

    if existing:
        return existing  # don't create a duplicate, just keep the old one

    new_clip = models.ClipItem(content=clip.content, content_type=clip.content_type)
    db.add(new_clip)
    db.commit()
    db.refresh(new_clip)
    return new_clip


def get_all_clips(db: Session, search: str = ""):
    query = db.query(models.ClipItem)
    if search:
        query = query.filter(models.ClipItem.content.contains(search))
    return query.order_by(
        models.ClipItem.is_pinned.desc(),
        models.ClipItem.created_at.desc()
    ).all()


def toggle_pin(db: Session, clip_id: int):
    clip = db.query(models.ClipItem).filter(models.ClipItem.id == clip_id).first()
    if clip:
        clip.is_pinned = not clip.is_pinned
        db.commit()
        db.refresh(clip)
    return clip


def delete_clip(db: Session, clip_id: int):
    clip = db.query(models.ClipItem).filter(models.ClipItem.id == clip_id).first()
    if clip:
        db.delete(clip)
        db.commit()
    return clip


def clear_all(db: Session):
    db.query(models.ClipItem).filter(models.ClipItem.is_pinned == False).delete()
    db.commit()