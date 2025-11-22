from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

class EmailBase(BaseModel):
    subject: str
    body: str
    to: List[EmailStr]
    cc: Optional[List[EmailStr]] = None
    bcc: Optional[List[EmailStr]] = None

class EmailSend(EmailBase):
    pass

class EmailReply(BaseModel):
    body: str
    reply_to_message_id: str

class EmailForward(BaseModel):
    body: str
    forward_message_id: str
    to: List[EmailStr]

class EmailRecordResponse(BaseModel):
    id: int
    nylas_message_id: str
    grant_id: str
    subject: Optional[str]
    from_email: Optional[str]
    to_emails: Optional[List[str]]
    is_read: bool
    received_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True

class WebhookPayload(BaseModel):
    id: str
    trigger: str
    webhook_id: str
    object: str
    object_data: dict
