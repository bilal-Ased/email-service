# FastAPI Email Service with Nylas Integration

Complete email management system with database storage and webhook support.

## Features

- Send, reply, and forward emails
- Store email metadata in database (IDs only, query Nylas for full content)
- Webhook verification and processing
- Mark emails as read/unread
- Delete emails
- List and filter emails

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment variables in `.env`:
```
NYLAS_API_KEY=your_api_key
NYLAS_GRANT_ID=your_grant_id
NYLAS_CLIENT_SECRET=your_client_secret
```

3. Run the application:
```bash
python main.py
```

4. Access API documentation:
```
http://localhost:8000/docs
```

## API Endpoints

### Emails
- `POST /api/v1/emails/send` - Send new email
- `POST /api/v1/emails/reply/{message_id}` - Reply to email
- `POST /api/v1/emails/forward/{message_id}` - Forward email
- `GET /api/v1/emails/list` - List emails
- `GET /api/v1/emails/{message_id}` - Get email details
- `PUT /api/v1/emails/{message_id}/read` - Mark as read
- `PUT /api/v1/emails/{message_id}/unread` - Mark as unread
- `DELETE /api/v1/emails/{message_id}` - Delete email

### Webhooks
- `POST /api/v1/webhooks/nylas` - Nylas webhook endpoint
- `GET /api/v1/webhooks/logs` - View webhook logs

## Database Schema

### EmailRecord
- Stores email metadata (IDs, subject, sender, recipients)
- Full content retrieved from Nylas API when needed

### WebhookLog
- Logs all webhook events
- Tracks processing status

## Webhook Configuration

Configure webhook in Nylas dashboard:
- URL: `https://your-domain.com/api/v1/webhooks/nylas`
- Events: `message.created`, `message.updated`
