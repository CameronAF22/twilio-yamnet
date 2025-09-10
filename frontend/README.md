# Twilio-YAMNet Frontend

A responsive web interface for real-time audio classification using YAMNet and Twilio streams.

## Features

- **Real-time Audio Streaming**: Live audio playback with WebSocket integration
- **Audio Classification Display**: Live classification results with confidence indicators
- **Waveform Visualization**: Real-time audio waveform visualization
- **Responsive Design**: Mobile-first design that works on all screen sizes
- **Dark/Light Theme**: Automatic theme detection with manual toggle
- **Settings Panel**: Comprehensive settings for customization
- **Connection Monitoring**: Real-time connection status and audio quality indicators
- **Keyboard Shortcuts**: Full keyboard navigation support
- **Performance Optimized**: Efficient WebSocket handling and DOM updates

## Browser Support

- Chrome 80+
- Firefox 75+
- Safari 13+
- Edge 80+
- Mobile browsers (iOS Safari, Chrome Mobile)

## Quick Start

1. **Serve the files**: The frontend files should be served from a web server (not opened directly as file://)

2. **WebSocket Connection**: The frontend will automatically detect and connect to the backend WebSocket endpoints:
   - `/audio/stream` - Audio streaming
   - `/classification/stream` - Classification results
   - `/health/ws` - Health monitoring

3. **Auto-detection**: The frontend automatically detects the WebSocket URL based on the current domain

## Manual WebSocket URL Configuration

If auto-detection doesn't work, you can manually set the WebSocket URL in the settings panel:

1. Click the ⚙️ (Settings) button
2. Scroll to "Connection Settings"
3. Enter your WebSocket URL in the "WebSocket URL" field
4. The URL should point to your backend server (e.g., `wss://your-domain.com` or `ws://localhost:8000`)

## Keyboard Shortcuts

- **Space/K**: Play/Pause audio
- **M**: Toggle mute
- **T**: Toggle theme
- **Ctrl/Cmd + S**: Open settings panel
- **↑/↓**: Volume up/down
- **Ctrl/Cmd + C**: Clear classification history

## Settings

### Audio Settings
- **Auto-play on connection**: Automatically start playback when connected
- **Enable waveform visualization**: Show/hide real-time waveform
- **Buffer size**: Audio buffer size in seconds (1-5 seconds)

### Classification Settings
- **Confidence threshold**: Minimum confidence percentage to display (0-100%)
- **Max history items**: Maximum number of historical classifications to keep
- **Show timestamps**: Display timestamps with classifications

### Connection Settings
- **Auto-reconnect**: Automatically reconnect on disconnection
- **Reconnect interval**: Time between reconnection attempts (1-10 seconds)
- **WebSocket URL**: Manual WebSocket URL override

### Performance Settings
- **Update frequency**: UI update frequency in FPS (1-60)

## Architecture

### Core Modules

1. **WebSocket Client** (`websocket.js`)
   - Manages WebSocket connections
   - Handles reconnection logic
   - Processes audio and classification data

2. **Audio Player** (`audio-player.js`)
   - HTML5 audio playback
   - Waveform visualization
   - Real-time audio processing

3. **Classification Display** (`classification-display.js`)
   - Live classification results
   - Top-N results display
   - Historical timeline visualization

4. **Main Application** (`app.js`)
   - Coordinates all modules
   - UI event handling
   - Settings management

5. **Utilities** (`utils.js`)
   - Theme management
   - Settings persistence
   - Notification system
   - Canvas drawing utilities

### File Structure

```
frontend/
├── index.html              # Main HTML file
├── css/
│   ├── styles.css          # Main styles
│   └── themes.css          # Theme styles
├── js/
│   ├── utils.js            # Utility functions
│   ├── websocket.js        # WebSocket client
│   ├── audio-player.js     # Audio player
│   ├── classification-display.js  # Classification display
│   └── app.js              # Main application
└── assets/
    ├── icons/              # Icons and favicons
    └── images/             # Images and graphics
```

## API Integration

The frontend communicates with the backend through WebSocket endpoints:

### Audio Stream (`/audio/stream`)
- Receives binary audio data
- Handles metadata updates
- Manages audio playback and visualization

### Classification Stream (`/classification/stream`)
- Receives JSON classification data
- Updates live display
- Maintains classification history

### Health Monitoring (`/health/ws`)
- Connection health checks
- Performance metrics
- System status updates

## Performance Considerations

- **WebSocket Message Queuing**: Prevents blocking with message queues
- **DOM Update Batching**: Minimizes DOM updates for smooth UI
- **Canvas Optimization**: Efficient canvas drawing for visualizations
- **Memory Management**: Automatic cleanup of old audio URLs and data
- **Responsive Updates**: Adjustable update frequency based on performance

## Troubleshooting

### Connection Issues
1. Check that the backend server is running
2. Verify WebSocket URL in settings
3. Check browser console for error messages
4. Ensure firewall allows WebSocket connections

### Audio Issues
1. Check browser audio permissions
2. Verify WebSocket audio stream is active
3. Check audio buffer settings
4. Try disabling visualization if performance is poor

### Display Issues
1. Clear browser cache
2. Check for JavaScript errors in console
3. Verify CSS is loading correctly
4. Try different browser or update browser version

## Development

### Adding New Features
1. Add functionality to appropriate module
2. Update settings if needed
3. Add UI controls to HTML
4. Add event handlers to app.js
5. Update CSS for styling

### Testing
- Test on multiple browsers
- Test on mobile devices
- Test with slow connections
- Test WebSocket reconnection scenarios

### Performance Monitoring
- Use browser dev tools
- Monitor WebSocket message rates
- Check memory usage
- Monitor frame rates

## Contributing

When contributing to the frontend:

1. Follow the existing code style
2. Add comments for complex logic
3. Test on multiple browsers
4. Update documentation
5. Consider performance implications

## License

This frontend is part of the Twilio-YAMNet project.
