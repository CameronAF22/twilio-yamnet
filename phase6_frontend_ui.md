# Phase 6: Frontend UI

## Overview
Create a responsive web interface that displays real-time audio playback and YAMNet classification results with an intuitive and visually appealing design.

## Goals
- Build responsive web interface for audio visualization
- Display real-time classification results
- Provide audio playback controls
- Ensure cross-browser compatibility and mobile support

## Deliverables
- HTML/CSS/JavaScript frontend application
- Real-time audio player with WebSocket integration
- Live classification display with confidence indicators
- Responsive design for desktop and mobile
- Error handling and connection status indicators

## Tasks

### 6.1 HTML Structure and Layout
- Create semantic HTML structure
- Implement responsive grid layout
- Add accessibility features (ARIA labels, keyboard navigation)
- Set up audio player container and controls

### 6.2 CSS Styling and Responsive Design
- Modern CSS with CSS Grid/Flexbox
- Mobile-first responsive design
- Dark/light theme support
- Smooth animations for classification updates
- Loading states and transitions

### 6.3 WebSocket Client Integration
- Connect to audio streaming WebSocket
- Connect to classification WebSocket
- Handle connection states and reconnection logic
- Parse and display incoming data

### 6.4 Audio Player Component
- HTML5 Audio API integration for playback
- Custom audio controls (play/pause, volume, progress)
- Real-time audio visualization (waveform/FFT)
- Handle audio stream buffering and synchronization

### 6.5 Classification Display
- Live classification results with confidence bars
- Historical classification timeline/chart
- Top-N results display
- Classification filtering and search

### 6.6 User Interface Components
- Connection status indicator
- Audio quality meter
- Classification confidence visualization
- Settings panel for customization
- Error messages and retry mechanisms

## Technical Specifications

### Browser Support
- Chrome 80+
- Firefox 75+
- Safari 13+
- Edge 80+
- Mobile browsers (iOS Safari, Chrome Mobile)

### WebSocket Integration
```javascript
// Use NGROK_URL from environment for WebSocket connections
const WS_BASE_URL = process.env.NGROK_URL || 'wss://localhost:8000';

// Audio WebSocket
const audioWS = new WebSocket(`${WS_BASE_URL}/audio/stream`);
audioWS.onmessage = (event) => {
  // Handle binary audio data
  playAudio(event.data);
};

// Classification WebSocket
const classificationWS = new WebSocket(`${WS_BASE_URL}/classification/stream`);
classificationWS.onmessage = (event) => {
  const data = JSON.parse(event.data);
  updateClassification(data);
};
```

### UI Components
- Audio waveform visualization
- Confidence meter/progress bars
- Real-time classification tags
- Connection status badges
- Settings modal/panel

## Acceptance Criteria
- [ ] Interface loads and connects to WebSockets successfully
- [ ] Audio plays smoothly with low latency
- [ ] Classification updates display in real-time
- [ ] Responsive design works on mobile devices
- [ ] Error states handled gracefully

## Dependencies
- Phase 5: WebSocket endpoints
- Modern web browser with WebSocket support
- HTML5 Audio API support

## Integration Points
- Consumes WebSocket streams from Phase 5
- Receives classification data from Phase 4
- Provides user interaction feedback

## User Experience Features
- Intuitive audio controls
- Clear classification display
- Responsive design for all screen sizes
- Accessibility compliance (WCAG 2.1)
- Offline/error state handling

## Performance Considerations
- Efficient WebSocket message handling
- Minimal DOM updates for smooth UI
- Audio buffer management
- Memory management for long sessions

## Testing Strategy
- Cross-browser testing
- Mobile device testing
- Network condition simulation
- Accessibility testing
- Performance profiling

## Future Enhancements
- Advanced audio visualization (spectrogram)
- Classification history export
- Custom themes and layouts
- Multi-language support
- PWA capabilities (offline support)

## File Structure
```
frontend/
├── index.html
├── css/
│   ├── styles.css
│   └── themes.css
├── js/
│   ├── app.js
│   ├── websocket.js
│   ├── audio-player.js
│   ├── classification-display.js
│   └── utils.js
└── assets/
    ├── icons/
    └── images/
```
