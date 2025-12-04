class PCMPlayerProcessor extends AudioWorkletProcessor {
  constructor() {
    super();

    this.buffer = new Float32Array(24000 * 5); // 5-second ring buffer
    this.writePos = 0;
    this.readPos = 0;

    this.port.onmessage = (event) => {
      const samples = event.data;
      for (let i = 0; i < samples.length; i++) {
        this.buffer[this.writePos] = samples[i];
        this.writePos = (this.writePos + 1) % this.buffer.length;
      }
    };
  }

  process(inputs, outputs) {
    const output = outputs[0][0];

    for (let i = 0; i < output.length; i++) {
      if (this.readPos !== this.writePos) {
        output[i] = this.buffer[this.readPos];
        this.readPos = (this.readPos + 1) % this.buffer.length;
      } else {
        output[i] = 0.0;
      }
    }

    return true;
  }
}

registerProcessor("pcm-player", PCMPlayerProcessor);
