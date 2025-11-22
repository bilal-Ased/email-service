from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON
from sqlalchemy.sql import func
from app.core.database import Base

class EmailRecord(Base):
    __tablename__ = "email_records"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nylas_message_id = Column(String(255), unique=True, index=True, nullable=False)
    grant_id = Column(String(255), index=True, nullable=False)
    thread_id = Column(String(255), index=True, nullable=True)
    subject = Column(String(500), nullable=True)
    from_email = Column(String(255), index=True, nullable=True)
    to_emails = Column(JSON, nullable=True)  # Store as JSON array
    cc_emails = Column(JSON, nullable=True)
    bcc_emails = Column(JSON, nullable=True)
    is_read = Column(Boolean, default=False, nullable=False)
    is_starred = Column(Boolean, default=False, nullable=False)
    is_draft = Column(Boolean, default=False, nullable=False)
    received_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=True)

class WebhookLog(Base):
    __tablename__ = "webhook_logs"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    webhook_id = Column(String(255), index=True, nullable=True)
    trigger_type = Column(String(100), nullable=True)
    object_type = Column(String(100), nullable=True)
    object_id = Column(String(255), nullable=True)
    payload = Column(JSON, nullable=True)
    processed = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)