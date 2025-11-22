import hmac
import hashlib
from app.core.config import settings

def verify_webhook_signature(payload: bytes, signature: str) -> bool:
    """
    Verify Nylas webhook signature
    """
    expected_signature = hmac.new(
        settings.NYLAS_CLIENT_SECRET.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()
    
    return hmac.compare_digest(signature, expected_signature)