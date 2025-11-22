from fastapi import APIRouter, Depends, HTTPException, Header, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.email_models import WebhookLog, EmailRecord
from app.utils.webhook_verification import verify_webhook_signature
import json
from datetime import datetime

router = APIRouter()

@router.post("/nylas")
async def handle_nylas_webhook(
    request: Request,
    x_nylas_signature: str = Header(None),
    db: Session = Depends(get_db)
):
    """Handle Nylas webhook notifications with signature verification"""
    
    # Get raw body for signature verification
    body = await request.body()
    
    # Verify webhook signature
    if x_nylas_signature:
        if not verify_webhook_signature(body, x_nylas_signature):
            raise HTTPException(status_code=401, detail="Invalid webhook signature")
    
    # Parse payload
    payload = await request.json()
    
    # Log webhook
    webhook_log = WebhookLog(
        webhook_id=payload.get("webhook_id"),
        trigger_type=payload.get("trigger"),
        object_type=payload.get("object"),
        object_id=payload.get("object_data", {}).get("id"),
        payload=payload,
        processed=False
    )
    
    db.add(webhook_log)
    db.commit()
    
    # Process webhook based on trigger type
    trigger = payload.get("trigger")
    object_data = payload.get("object_data", {})
    
    if trigger == "message.created":
        # New message received
        msg = object_data
        existing = db.query(EmailRecord).filter(
            EmailRecord.nylas_message_id == msg.get("id")
        ).first()
        
        if not existing:
            email_record = EmailRecord(
                nylas_message_id=msg.get("id"),
                grant_id=msg.get("grant_id"),
                thread_id=msg.get("thread_id"),
                subject=msg.get("subject"),
                from_email=msg.get("from", [{}])[0].get("email"),
                to_emails=json.dumps([p.get("email") for p in msg.get("to", [])]),
                is_read=not msg.get("unread", False),
                received_at=datetime.fromtimestamp(msg.get("date")) if msg.get("date") else None
            )
            db.add(email_record)
    
    elif trigger == "message.updated":
        # Message updated (e.g., marked as read)
        msg_id = object_data.get("id")
        record = db.query(EmailRecord).filter(
            EmailRecord.nylas_message_id == msg_id
        ).first()
        
        if record:
            record.is_read = not object_data.get("unread", False)
            record.is_starred = object_data.get("starred", False)
    
    # Mark webhook as processed
    webhook_log.processed = True
    db.commit()
    
    return {"status": "success", "message": "Webhook processed"}

@router.get("/logs")
async def get_webhook_logs(
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get recent webhook logs"""
    logs = db.query(WebhookLog).order_by(
        WebhookLog.created_at.desc()
    ).limit(limit).all()
    
    return {
        "count": len(logs),
        "logs": [
            {
                "id": log.id,
                "trigger_type": log.trigger_type,
                "object_type": log.object_type,
                "processed": log.processed,
                "created_at": log.created_at
            }
            for log in logs
        ]
    }

