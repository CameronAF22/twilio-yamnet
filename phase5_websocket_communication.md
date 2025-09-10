# Phase 5: WebSocket Communication

## Overview
Implement real-time WebSocket communication system for broadcasting audio and classification data to connected clients while managing connection lifecycle and data synchronization.

## Goals
- Establish WebSocket endpoints for client connections
- Implement efficient broadcasting system
- Handle connection management and cleanup
- Ensure reliable real-time data delivery

## Deliverables
- Audio streaming WebSocket endpoint
- Classification data WebSocket endpoint
- Connection management system
- Broadcasting service with load balancing
- Client synchronization mechanisms

## Tasks

### 5.1 WebSocket Infrastructure
- Set up FastAPI WebSocket endpoints
- Implement connection acceptance and validation
- Add connection state management
- Create connection pooling and limits

### 5.2 Audio Broadcasting Service
- `WebSocket /audio/stream`: Stream processed audio to clients
- Implement audio packet queuing and delivery
- Handle multiple concurrent clients
- Add audio stream synchronization

### 5.3 Classification Broadcasting Service
- `WebSocket /classification/stream`: Stream classification results
- Format classification data for client consumption
- Implement result caching and delta updates
- Add classification history streaming

### 5.4 Connection Management
- Track active client connections
- Handle connection drops and reconnections
- Implement heartbeat/ping-pong for health checks
- Add connection rate limiting and security

### 5.5 Broadcasting Optimization
- Implement efficient broadcasting algorithms
- Add message queuing for high-throughput scenarios
- Handle backpressure and slow clients
- Optimize for large numbers of concurrent connections

## Technical Specifications

### WebSocket Endpoints
- `/audio/stream`: Binary audio data streaming
- `/classification/stream`: JSON classification results
- `/health/ws`: WebSocket health monitoring
- Use `NGROK_URL` from .env for secure WebSocket connections (wss://)

### Message Formats
```json
// Classification message
{
  "timestamp": 1640995200000,
  "label": "Speech",
  "confidence": 0.85,
  "top_results": [
    {"label": "Speech", "confidence": 0.85},
    {"label": "Music", "confidence": 0.12}
  ]
}

// Audio metadata message
{
  "type": "metadata",
  "sample_rate": 16000,
  "channels": 1,
  "format": "pcm16"
}
```

### Performance Requirements
- Support 100+ concurrent WebSocket connections
- Latency < 50ms for classification updates
- Handle audio streaming at 128kbps (16kHz PCM)
- Maintain connection stability under network issues

## Acceptance Criteria
- [ ] WebSocket connections establish successfully
- [ ] Audio data streams to clients without gaps
- [ ] Classification updates arrive in real-time
- [ ] Connection recovery works after network issues
- [ ] System handles multiple concurrent clients

## Dependencies
- Phase 1: FastAPI WebSocket support
- Phase 3: Processed audio data
- Phase 4: Classification results

## Integration Points
- Receives audio from Phase 3 processing pipeline
- Receives classifications from Phase 4 YAMNet service
- Provides data to Phase 6 frontend clients

## Client Connection Flow
1. Client connects to WebSocket endpoints
2. Server validates connection and sends metadata
3. Audio streaming begins immediately
4. Classification updates sent as available
5. Connection maintained with heartbeat messages

## Error Handling
- Connection timeout handling
- Invalid message format handling
- Network interruption recovery
- Client disconnect cleanup

## Security Considerations
- Origin validation for WebSocket connections
- Authentication tokens for secure connections
- Rate limiting for connection attempts
- Message size limits and validation

## Monitoring and Metrics
- Active connection count
- Message throughput rates
- Connection duration statistics
- Error rates and types
- Latency measurements

## Scaling Considerations
- Horizontal scaling with Redis pub/sub
- Load balancer WebSocket sticky sessions
- Message queue integration for high throughput
- Database connection pooling for state management
