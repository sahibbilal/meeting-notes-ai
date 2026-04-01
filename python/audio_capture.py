"""
Audio capture module - captures microphone and system audio
"""
import logging
import wave
import time
from datetime import datetime
import sounddevice as sd
import numpy as np
from pathlib import Path

logger = logging.getLogger(__name__)

class AudioCapture:
    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate
        self.is_recording = False
        self.audio_data = []
        self.stream = None
        self.output_file = None
        
    def start(self, callback=None, language='en'):
        """Start audio capture"""
        if self.is_recording:
            raise Exception("Already recording")
        
        self.is_recording = True
        self.audio_data = []
        self.callback = callback
        
        # Create output directory
        Path('data/recordings').mkdir(parents=True, exist_ok=True)
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.output_file = f"data/recordings/{timestamp}.wav"
        
        logger.info(f"Starting audio capture: {self.output_file}")
        
        # Start audio stream
        self.stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype='int16',
            callback=self._audio_callback
        )
        self.stream.start()
        
        return self.output_file
    
    def _audio_callback(self, indata, frames, time_info, status):
        """Callback for audio stream"""
        if status:
            logger.warning(f"Audio callback status: {status}")
        
        # Store audio data
        audio_chunk = indata.copy()
        self.audio_data.append(audio_chunk)
        
        # Send to transcription callback if provided
        if self.callback:
            self.callback(audio_chunk)
    
    def stop(self):
        """Stop audio capture and save file"""
        if not self.is_recording:
            return None
        
        self.is_recording = False
        
        if self.stream:
            self.stream.stop()
            self.stream.close()
        
        # Save audio to WAV file
        if self.audio_data:
            audio_array = np.concatenate(self.audio_data)
            
            with wave.open(self.output_file, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)  # 16-bit
                wf.setframerate(self.sample_rate)
                wf.writeframes(audio_array.tobytes())
            
            logger.info(f"Saved audio to: {self.output_file}")
        
        return self.output_file
    
    def get_devices(self):
        """Get list of available audio devices"""
        return sd.query_devices()
