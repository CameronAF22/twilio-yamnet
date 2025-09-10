# Phase 2: Twilio Integration and Audio Streaming

## Overview
Implement Twilio webhook handling and basic audio streaming infrastructure to receive and process live call audio data.

## Goals
- Set up Twilio webhook endpoints for call handling
- Establish bidirectional streaming connection with Twilio
- Handle incoming audio data from Twilio streams
- Implement basic audio data validation and logging

## Deliverables
- Twilio webhook endpoint for call initiation
- WebSocket endpoint for Twilio media streaming
- Audio data collection and basic validation
- Twilio configuration and authentication
- Comprehensive logging for call events

## Tasks

### 2.1 Twilio Configuration Setup
- Load Twilio credentials from environment variables:
  - `TWILIO_ACCOUNT_SID`: From .env file
  - `TWILIO_AUTH_TOKEN`: From .env file
  - `TWILIO_NUMBER`: From .env file
- Set up TwiML generation for call handling
- Create Twilio client initialization using loaded credentials
- Configure webhook URLs using `NGROK_URL` from .env for public access

### 2.2 Webhook Endpoints
- `POST /twilio/webhook/incoming`: Handle incoming call requests
- `POST /twilio/webhook/status`: Handle call status updates
- Generate TwiML responses for call connection and streaming setup
- Configure webhook URLs using `NGROK_URL` environment variable
- Implement proper Twilio request validation (X-Twilio-Signature)

### 2.3 Media Streaming Infrastructure
- `WebSocket /twilio/stream`: Handle bidirectional streaming with Twilio
- Implement Twilio's streaming protocol requirements
- Handle stream start/stop events
- Basic audio packet validation (sequence numbers, timestamps)

### 2.4 Audio Data Collection
- Parse incoming audio packets from Twilio stream
- Extract audio metadata (format, sample rate, encoding)
- Implement basic audio data buffering
- Add logging for audio stream statistics

### 2.5 Error Handling and Monitoring
- Handle connection drops and reconnections
- Implement retry logic for failed streams
- Add monitoring for stream health and audio quality
- Create alert system for streaming issues

## Technical Specifications

### Audio Format Expectations
- Input: μ-law encoded audio (Twilio default)
- Sample Rate: 8kHz (Twilio standard)
- Channels: Mono
- Packet Size: Variable (Twilio streaming packets)

### WebSocket Protocol
- Use Twilio's Media Stream protocol
- Handle JSON control messages
- Process binary audio data
- Maintain connection state

## Acceptance Criteria
- [ ] Twilio webhook endpoints respond correctly to test requests
- [ ] WebSocket connection establishes successfully with Twilio
- [ ] Audio data is received and logged from test calls
- [ ] Proper error handling for invalid requests
- [ ] Request validation passes Twilio signature checks

## Dependencies
- Phase 1: Basic FastAPI application
- twilio-python library
- WebSocket support (built into FastAPI)

## Integration Points
- Provides raw audio data for Phase 3 (Audio Processing)
- Establishes WebSocket foundation for Phase 5
- Feeds into audio buffering system

## Testing Strategy
- Use configured Twilio credentials from .env for development
- Implement mock Twilio client for unit tests
- Test with actual phone calls using `TWILIO_NUMBER` for integration testing
- Monitor audio stream quality and connection stability
- Validate webhook URLs resolve correctly with `NGROK_URL`

## Security Considerations
- Validate all incoming Twilio requests
- Use HTTPS for webhook endpoints
- Implement rate limiting for webhook endpoints
- Secure WebSocket connections with proper authentication
