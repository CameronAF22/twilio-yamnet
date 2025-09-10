document.addEventListener('DOMContentLoaded', () => {
    const callForm = document.getElementById('call-form');
    const phoneNumberInput = document.getElementById('phone-number');
    const callButton = document.getElementById('call-button');
    const statusDisplay = document.getElementById('status-display');

    let audioContext;
    let audioWorkletNode;
    let ws;

    const updateStatus = (message, statusClass) => {
        statusDisplay.textContent = message;
        statusDisplay.className = `status-${statusClass}`;
    };

    const initAudioPlayback = async () => {
        if (audioContext) return;

        try {
            audioContext = new (window.AudioContext || window.webkitAudioContext)({
                sampleRate: 16000
            });

            if (audioContext.state === 'suspended') {
                await audioContext.resume();
            }

            // Load the custom audio processor
            await audioContext.audioWorklet.addModule('/js/audio-processor.js');

            // Create an AudioWorkletNode
            audioWorkletNode = new AudioWorkletNode(audioContext, 'audio-player-processor');

            // Connect the node to the audio output (speakers)
            audioWorkletNode.connect(audioContext.destination);
            
            console.log('AudioWorklet pipeline initialized successfully.');

        } catch (error) {
            console.error('Error initializing Web Audio API with AudioWorklet:', error);
            updateStatus('Error initializing audio playback.', 'error');
            throw error;
        }
    };

    const initWebSocket = () => {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/audio`;

        ws = new WebSocket(wsUrl);

        ws.onopen = () => {
            console.log('WebSocket connection established.');
            updateStatus('Connected. Waiting for audio...', 'connected');
        };

        ws.onmessage = async (event) => {
            if (event.data instanceof Blob && audioWorkletNode) {
                const arrayBuffer = await event.data.arrayBuffer();
                // Convert 16-bit PCM to Float32 and normalize
                const pcm16 = new Int16Array(arrayBuffer);
                const pcmFloat32 = new Float32Array(pcm16.length);
                for (let i = 0; i < pcm16.length; i++) {
                    pcmFloat32[i] = pcm16[i] / 32768.0;
                }
                // Send the audio data to the AudioWorklet processor
                audioWorkletNode.port.postMessage(pcmFloat32);
            }
        };

        ws.onclose = () => {
            console.log('WebSocket connection closed.');
            updateStatus('Disconnected', 'disconnected');
            if (audioContext) {
                audioContext.close().then(() => {
                    audioContext = null;
                    audioWorkletNode = null;
                });
            }
            callButton.disabled = false;
        };

        ws.onerror = (error) => {
            console.error('WebSocket error:', error);
            updateStatus('Connection Error', 'error');
        };
    };

    callForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const phoneNumber = phoneNumberInput.value;

        if (!phoneNumber) {
            updateStatus('Please enter a phone number.', 'error');
            return;
        }

        // Initialize audio context on user gesture
        try {
            await initAudioPlayback();
        } catch (error) {
            return; // Stop if audio context fails
        }

        updateStatus(`Calling ${phoneNumber}...`, 'calling');
        callButton.disabled = true;

        try {
            const response = await fetch('/call', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ phone_number: phoneNumber }),
            });

            const result = await response.json();

            if (result.success) {
                updateStatus('Call initiated. Connecting to audio stream...', 'calling');
                initWebSocket();
            } else {
                throw new Error(result.error || 'Failed to initiate call.');
            }
        } catch (error) {
            console.error('Error making call:', error);
            updateStatus(`Error: ${error.message}`, 'error');
            callButton.disabled = false;
            if (audioContext) {
                audioContext.close();
                audioContext = null;
            }
        }
    });
});