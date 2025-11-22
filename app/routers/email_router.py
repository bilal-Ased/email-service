from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import json

from app.core.database import get_db
from app.models.email_models import EmailRecord
from app.schemas.email_schemas import (
    EmailSend, EmailReply, EmailForward, EmailRecordResponse
)
from app.services.nylas_service import NylasService

router = APIRouter()
nylas_service = NylasService()

@router.post("/send")
async def send_email(email: EmailSend, db: Session = Depends(get_db)):
    """Send a new email"""
    result = await nylas_service.send_email(
        to=email.to,
        subject=email.subject,
        body=email.body,
        cc=email.cc,
        bcc=email.bcc
    )
    
    # Store in database
    email_record = EmailRecord(
        nylas_message_id=result["data"]["id"],
        grant_id=result["data"]["grant_id"],
        thread_id=result["data"].get("thread_id"),
        subject=email.subject,
        from_email=result["data"]["from"][0]["email"],
        to_emails=json.dumps([e for e in email.to]),
        cc_emails=json.dumps(email.cc) if email.cc else None,
        bcc_emails=json.dumps(email.bcc) if email.bcc else None,
        is_draft=False
    )
    
    db.add(email_record)
    db.commit()
    db.refresh(email_record)
    
    return {
        "message": "Email sent successfully",
        "nylas_message_id": result["data"]["id"],
        "record_id": email_record.id
    }

@router.post("/reply/{message_id}")
async def reply_to_email(message_id: str, reply: EmailReply, db: Session = Depends(get_db)):
    """Reply to an email"""
    result = await nylas_service.reply_to_email(reply.reply_to_message_id, reply.body)
    
    # Store reply in database
    email_record = EmailRecord(
        nylas_message_id=result["data"]["id"],
        grant_id=result["data"]["grant_id"],
        thread_id=result["data"].get("thread_id"),
        subject=result["data"].get("subject"),
        from_email=result["data"]["from"][0]["email"],
        to_emails=json.dumps([p["email"] for p in result["data"]["to"]]),
        is_draft=False
    )
    
    db.add(email_record)
    db.commit()
    
    return {
        "message": "Reply sent successfully",
        "nylas_message_id": result["data"]["id"]
    }

@router.post("/forward/{message_id}")
async def forward_email(message_id: str, forward: EmailForward, db: Session = Depends(get_db)):
    """Forward an email"""
    result = await nylas_service.forward_email(forward.forward_message_id, forward.to, forward.body)
    
    return {
        "message": "Email forwarded successfully",
        "nylas_message_id": result["data"]["id"]
    }

@router.get("/list", response_model=List[EmailRecordResponse])
async def list_emails(
    limit: int = Query(10, ge=1, le=100),
    unread: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Get list of emails from Nylas and sync with database"""
    messages = await nylas_service.get_messages(limit=limit, unread=unread)
    
    # Sync with database
    for msg in messages.get("data", []):
        existing = db.query(EmailRecord).filter(
            EmailRecord.nylas_message_id == msg["id"]
        ).first()
        
        if not existing:
            email_record = EmailRecord(
                nylas_message_id=msg["id"],
                grant_id=msg["grant_id"],
                thread_id=msg.get("thread_id"),
                subject=msg.get("subject"),
                from_email=msg["from"][0]["email"] if msg.get("from") else None,
                to_emails=json.dumps([p["email"] for p in msg.get("to", [])]),
                is_read=not msg.get("unread", False),
                is_starred=msg.get("starred", False),
                received_at=datetime.fromtimestamp(msg["date"]) if msg.get("date") else None
            )
            db.add(email_record)
    
    db.commit()
    
    # Return from database
    query = db.query(EmailRecord)
    if unread is not None:
        query = query.filter(EmailRecord.is_read == (not unread))
    
    records = query.order_by(EmailRecord.received_at.desc()).limit(limit).all()
    return records

@router.get("/{message_id}")
async def get_email(message_id: str, db: Session = Depends(get_db)):
    """Get full email content from Nylas"""
    # Check if exists in DB
    record = db.query(EmailRecord).filter(
        EmailRecord.nylas_message_id == message_id
    ).first()
    
    if not record:
        raise HTTPException(status_code=404, detail="Email not found in database")
    
    # Fetch full content from Nylas
    message = await nylas_service.get_message(message_id)
    
    return {
        "database_record": {
            "id": record.id,
            "subject": record.subject,
            "from_email": record.from_email,
            "is_read": record.is_read
        },
        "full_message": message
    }

@router.put("/{message_id}/read")
async def mark_email_read(message_id: str, db: Session = Depends(get_db)):
    """Mark email as read"""
    await nylas_service.mark_as_read(message_id)
    
    record = db.query(EmailRecord).filter(
        EmailRecord.nylas_message_id == message_id
    ).first()
    
    if record:
        record.is_read = True
        db.commit()
    
    return {"message": "Email marked as read"}

@router.put("/{message_id}/unread")
async def mark_email_unread(message_id: str, db: Session = Depends(get_db)):
    """Mark email as unread"""
    await nylas_service.mark_as_unread(message_id)
    
    record = db.query(EmailRecord).filter(
        EmailRecord.nylas_message_id == message_id
    ).first()
    
    if record:
        record.is_read = False
        db.commit()
    
    return {"message": "Email marked as unread"}

@router.delete("/{message_id}")
async def delete_email(message_id: str, db: Session = Depends(get_db)):
    """Delete email"""
    await nylas_service.delete_message(message_id)
    
    record = db.query(EmailRecord).filter(
        EmailRecord.nylas_message_id == message_id
    ).first()
    
    if record:
        db.delete(record)
        db.commit()
    
    return {"message": "Email deleted successfully"}
