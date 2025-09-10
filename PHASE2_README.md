# Phase 2: Twilio Integration and Audio Streaming

## Overview

Phase 2 implements Twilio webhook handling and basic audio streaming infrastructure to receive and process live call audio data. This phase establishes the foundation for real-time audio processing that will be enhanced in later phases.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file in the project root with your Twilio credentials:

```bash
# Copy the template
cp config_template.txt .env

# Edit .env with your actual Twilio credentials:
# TWILIO_ACCOUNT_SID=your_account_sid_here
# TWILIO_AUTH_TOKEN=your_auth_token_here
# TWILIO_NUMBER=+1234567890
# NGROK_URL=http://your-ngrok-url.ngrok.io
```

### 3. Run the Application

```bash
python run.py
```

The API will be available at `http://localhost:8000`

## 📡 API Endpoints

### Webhook Endpoints

- `POST /twilio/webhook/incoming` - Handle incoming Twilio calls
- `POST /twilio/webhook/status` - Handle call status updates

### WebSocket Endpoints

- `WebSocket /twilio/stream` - Twilio media streaming (internal)
- `WebSocket /audio` - Frontend audio playback
- `WebSocket /classification` - Real-time classification results

### Utility Endpoints

- `GET /` - API information
- `GET /health` - Health check
- `GET /stats` - Application statistics

## 🏗️ Architecture

### Service Modules

The application is organized into modular services:

```
app/
├── main.py                 # FastAPI application
├── services/
│   ├── twilio_service.py   # Twilio client operations
│   ├── audio_service.py    # Audio processing
│   └── websocket_service.py # WebSocket management
```

### Data Flow

```
Twilio Call → Webhook → TwiML Response → Media Stream → Audio Processing → WebSocket Broadcast
```

## 🔧 Configuration

### Required Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `TWILIO_ACCOUNT_SID` | Your Twilio Account SID | Yes |
| `TWILIO_AUTH_TOKEN` | Your Twilio Auth Token | Yes |
| `TWILIO_NUMBER` | Your Twilio phone number | Yes |
| `NGROK_URL` | Public URL for webhooks (ngrok/localtunnel) | Yes |

### Optional Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `VALIDATE_TWILIO_REQUESTS` | Enable Twilio request validation | `false` |
| `DEBUG` | Enable debug logging | `true` |
| `PORT` | Server port | `8000` |
| `HOST` | Server host | `0.0.0.0` |

## 🧪 Testing

### 1. Health Check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "twilio_configured": true,
  "webhook_url": "http://your-ngrok-url.ngrok.io"
}
```

### 2. API Documentation

Visit `http://localhost:8000/docs` for interactive API documentation.

### 3. Test Call (Production)

1. Set up ngrok: `ngrok http 8000`
2. Update `NGROK_URL` in your `.env` file
3. Configure Twilio webhook URL to point to your ngrok URL
4. Make a test call to your Twilio number

## 🔍 Monitoring

### Application Statistics

```bash
curl http://localhost:8000/stats
```

Returns:
```json
{
  "twilio_configured": true,
  "websocket_connections": {
    "total_connections": 5,
    "active_connections": 2,
    "audio_clients": 1,
    "classification_clients": 1
  },
  "audio_buffer_size": 0,
  "webhook_url": "http://your-ngrok-url.ngrok.io"
}
```

## 🛠️ Development

### Code Structure

- **main.py**: Main FastAPI application with all endpoints
- **twilio_service.py**: Twilio client operations and TwiML generation
- **audio_service.py**: Audio data validation and processing
- **websocket_service.py**: WebSocket connection management

### Adding New Features

1. Create new service methods in the appropriate service module
2. Add API endpoints in `main.py`
3. Update this README with new configuration options

## 🔒 Security Considerations

- **Request Validation**: Twilio request signatures can be validated (currently disabled for development)
- **CORS**: Configured for frontend access (restrict in production)
- **Rate Limiting**: Not implemented yet (consider adding for production)

## 🚨 Troubleshooting

### Common Issues

1. **Twilio not configured**: Check your `.env` file has correct credentials
2. **Webhook URL not reachable**: Ensure ngrok is running and `NGROK_URL` is set
3. **WebSocket connections failing**: Check firewall settings and CORS configuration

### Logs

Check the console output for detailed logging information. Set `DEBUG=true` for verbose logging.

## 📋 Next Steps

Phase 2 provides the foundation for:

- **Phase 3**: Audio processing and YAMNet integration
- **Phase 4**: Real-time classification
- **Phase 5**: Frontend UI development
- **Phase 6**: Production deployment

## 📚 Additional Resources

- [Twilio Voice Documentation](https://www.twilio.com/docs/voice)
- [Twilio Media Streams](https://www.twilio.com/docs/voice/media-streams)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [WebSocket Protocol](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API)
