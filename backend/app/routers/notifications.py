from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from .. import models, schemas, crud
from .deps import get_db, get_current_user, require_permission

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications & Communication"],
)


@router.get("", response_model=List[schemas.NotificationOut])
def get_my_notifications(
    limit: int = 50,
    unread_only: bool = False,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Get notifications for current user"""
    query = db.query(models.Notification).filter(models.Notification.user_id == user.id)
    
    if unread_only:
        query = query.filter(models.Notification.is_read == False)
    
    return query.order_by(models.Notification.created_at.desc()).limit(limit).all()


@router.patch("/{notification_id}/read")
def mark_as_read(
    notification_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Mark notification as read"""
    notification = db.query(models.Notification).filter(
        models.Notification.id == notification_id,
        models.Notification.user_id == user.id
    ).first()
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    notification.is_read = True
    db.commit()
    return {"message": "Notification marked as read"}


@router.patch("/read-all")
def mark_all_as_read(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Mark all notifications as read"""
    db.query(models.Notification).filter(
        models.Notification.user_id == user.id,
        models.Notification.is_read == False
    ).update({"is_read": True})
    db.commit()
    return {"message": "All notifications marked as read"}


@router.get("/unread-count")
def get_unread_count(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Get count of unread notifications"""
    count = db.query(models.Notification).filter(
        models.Notification.user_id == user.id,
        models.Notification.is_read == False
    ).count()
    return {"unread_count": count}


# Announcements
@router.get("/announcements", response_model=List[schemas.AnnouncementOut])
def get_announcements(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Get active announcements for current user"""
    return db.query(models.Announcement).filter(
        models.Announcement.is_active == True
    ).order_by(models.Announcement.published_at.desc()).limit(10).all()


@router.post("/announcements", response_model=schemas.AnnouncementOut, dependencies=[Depends(require_permission("announcements.edit"))])
def create_announcement(
    payload: schemas.AnnouncementBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Create a new announcement"""
    data = payload.model_dump()
    data["published_by"] = user.email
    return crud.create_item(db, models.Announcement, data)


def send_notification(user_id: int, title: str, message: str, notification_type: str = "info", action_url: str = None, db: Session = None):
    """Helper function to send notification to a user"""
    notification = models.Notification(
        user_id=user_id,
        title=title,
        message=message,
        type=notification_type,
        action_url=action_url
    )
    db.add(notification)
    db.commit()
    return notification
