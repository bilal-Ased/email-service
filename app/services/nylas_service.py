import httpx
from typing import List, Optional, Dict, Any
from app.core.config import settings
from fastapi import HTTPException

class NylasService:
    def __init__(self):
        self.api_key = settings.NYLAS_API_KEY
        self.api_uri = settings.NYLAS_API_URI
        self.grant_id = settings.NYLAS_GRANT_ID
        self.headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    async def send_email(self, to: List[str], subject: str, body: str, 
                        cc: Optional[List[str]] = None, 
                        bcc: Optional[List[str]] = None) -> Dict[str, Any]:
        url = f"{self.api_uri}/v3/grants/{self.grant_id}/messages/send"
        
        payload = {
            "to": [{"email": email} for email in to],
            "subject": subject,
            "body": body
        }
        
        if cc:
            payload["cc"] = [{"email": email} for email in cc]
        if bcc:
            payload["bcc"] = [{"email": email} for email in bcc]
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=self.headers, json=payload)
            
            if response.status_code not in [200, 201]:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Failed to send email: {response.text}"
                )
            
            return response.json()
    
    async def reply_to_email(self, message_id: str, body: str) -> Dict[str, Any]:
        # First get the original message
        original = await self.get_message(message_id)
        
        url = f"{self.api_uri}/v3/grants/{self.grant_id}/messages/send"
        
        payload = {
            "to": [{"email": original["from"][0]["email"]}],
            "subject": f"Re: {original.get('subject', '')}",
            "body": body,
            "reply_to_message_id": message_id
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=self.headers, json=payload)
            
            if response.status_code not in [200, 201]:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Failed to reply: {response.text}"
                )
            
            return response.json()
    
    async def forward_email(self, message_id: str, to: List[str], body: str) -> Dict[str, Any]:
        original = await self.get_message(message_id)
        
        url = f"{self.api_uri}/v3/grants/{self.grant_id}/messages/send"
        
        forward_body = f"{body}\n\n---------- Forwarded message ----------\n{original.get('body', '')}"
        
        payload = {
            "to": [{"email": email} for email in to],
            "subject": f"Fwd: {original.get('subject', '')}",
            "body": forward_body
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=self.headers, json=payload)
            
            if response.status_code not in [200, 201]:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Failed to forward: {response.text}"
                )
            
            return response.json()
    
    async def get_messages(self, limit: int = 10, unread: Optional[bool] = None) -> Dict[str, Any]:
        url = f"{self.api_uri}/v3/grants/{self.grant_id}/messages"
        params = {"limit": limit}
        
        if unread is not None:
            params["unread"] = str(unread).lower()
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers, params=params)
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Failed to fetch messages: {response.text}"
                )
            
            return response.json()
    
    async def get_message(self, message_id: str) -> Dict[str, Any]:
        url = f"{self.api_uri}/v3/grants/{self.grant_id}/messages/{message_id}"
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers)
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Failed to fetch message: {response.text}"
                )
            
            return response.json()
    
    async def mark_as_read(self, message_id: str) -> Dict[str, Any]:
        url = f"{self.api_uri}/v3/grants/{self.grant_id}/messages/{message_id}"
        payload = {"unread": False}
        
        async with httpx.AsyncClient() as client:
            response = await client.put(url, headers=self.headers, json=payload)
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Failed to mark as read: {response.text}"
                )
            
            return response.json()
    
    async def mark_as_unread(self, message_id: str) -> Dict[str, Any]:
        url = f"{self.api_uri}/v3/grants/{self.grant_id}/messages/{message_id}"
        payload = {"unread": True}
        
        async with httpx.AsyncClient() as client:
            response = await client.put(url, headers=self.headers, json=payload)
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Failed to mark as unread: {response.text}"
                )
            
            return response.json()
    
    async def delete_message(self, message_id: str) -> bool:
        url = f"{self.api_uri}/v3/grants/{self.grant_id}/messages/{message_id}"
        
        async with httpx.AsyncClient() as client:
            response = await client.delete(url, headers=self.headers)
            
            if response.status_code != 204:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Failed to delete message: {response.text}"
                )
            
            return True
