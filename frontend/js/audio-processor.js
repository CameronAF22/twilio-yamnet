
/**
 * A robust AudioWorkletProcessor that implements a jitter buffer using a RingBuffer.
 * This smooths out audio playback by introducing a small, controlled latency,
 * which absorbs variations in network packet arrival times.
 */

/**
 * A highly efficient circular buffer implementation for audio data.
 */
class RingBuffer {
    constructor(capacity) {
        this.buffer = new Float32Array(capacity);
        this.capacity = capacity;
        this.writeIndex = 0;
        this.readIndex = 0;
        this.size = 0;
    }

    /**
     * Writes data to the buffer.
     * @param {Float32Array} data - The data to write.
     * @returns {number} The number of samples written.
     */
    write(data) {
        const availableSpace = this.capacity - this.size;
        if (data.length > availableSpace) {
            console.warn(`Buffer overflow: dropping ${data.length - availableSpace} samples.`);
            data = data.subarray(0, availableSpace);
        }

        const firstPart = Math.min(data.length, this.capacity - this.writeIndex);
        const secondPart = data.length - firstPart;

        this.buffer.set(data.subarray(0, firstPart), this.writeIndex);
        if (secondPart > 0) {
            this.buffer.set(data.subarray(firstPart), 0);
        }

        this.writeIndex = (this.writeIndex + data.length) % this.capacity;
        this.size += data.length;
        return data.length;
    }

    /**
     * Reads data from the buffer.
     * @param {Float32Array} outputArray - The array to write the data into.
     * @returns {number} The number of samples read.
     */
    read(outputArray) {
        const readable = this.size;
        if (outputArray.length > readable) {
            console.warn(`Buffer underflow: requested ${outputArray.length}, available ${readable}.`);
            // Fill the entire output with silence if we can't satisfy the read
            outputArray.fill(0);
            return 0; // Indicate nothing was read from the buffer
        }

        const firstPart = Math.min(outputArray.length, this.capacity - this.readIndex);
        const secondPart = outputArray.length - firstPart;

        outputArray.set(this.buffer.subarray(this.readIndex, this.readIndex + firstPart), 0);
        if (secondPart > 0) {
            outputArray.set(this.buffer.subarray(0, secondPart), firstPart);
        }

        this.readIndex = (this.readIndex + outputArray.length) % this.capacity;
        this.size -= outputArray.length;
        return outputArray.length;
    }
}

class AudioPlayerProcessor extends AudioWorkletProcessor {
    constructor() {
        super();
        // Create a buffer that can hold 2 seconds of audio at the current sample rate.
        // This provides a generous cushion for network jitter.
        const bufferCapacity = sampleRate * 2; 
        this.jitterBuffer = new RingBuffer(bufferCapacity);
        
        // We won't start playing until the buffer is at least 25% full.
        // This pre-buffering is the key to absorbing jitter.
        this.playoutThreshold = bufferCapacity * 0.25;
        this.isPlaying = false;

        this.port.onmessage = (event) => {
            this.jitterBuffer.write(event.data);
        };
    }

    process(inputs, outputs, parameters) {
        const outputChannel = outputs[0][0];
        const bufferSize = outputChannel.length;

        // Check if we should start or continue playing.
        if (!this.isPlaying && this.jitterBuffer.size >= this.playoutThreshold) {
            console.log("Buffer threshold reached. Starting playback.");
            this.isPlaying = true;
        } else if (this.isPlaying && this.jitterBuffer.size < bufferSize) {
            // If the buffer runs dry, stop playing and wait to re-buffer.
            console.warn("Buffer ran dry. Stopping playback to re-buffer.");
            this.isPlaying = false;
        }

        if (this.isPlaying) {
            // If we are in a playing state, read data from our jitter buffer.
            this.jitterBuffer.read(outputChannel);
        } else {
            // Otherwise, output silence.
            outputChannel.fill(0);
        }

        // Return true to keep the processor alive.
        return true;
    }
}

registerProcessor('audio-player-processor', AudioPlayerProcessor);
