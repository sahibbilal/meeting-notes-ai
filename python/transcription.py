"""
Transcription service using Whisper for speech-to-text
"""
import logging
from faster_whisper import WhisperModel
from datetime import datetime
import numpy as np

logger = logging.getLogger(__name__)

class TranscriptionService:
    def __init__(self, model_size="base"):
        """
        Initialize Whisper model
        model_size: tiny, base, small, medium, large-v2, large-v3
        """
        logger.info(f"Loading Whisper model: {model_size}")
        self.model = WhisperModel(model_size, device="cpu", compute_type="int8")
        self.transcript_segments = []
        self.buffer = []
        
    def transcribe_chunk(self, audio_chunk, language='en'):
        """Transcribe audio chunk in real-time"""
        try:
            # Add to buffer
            self.buffer.append(audio_chunk)
            
            # Process when buffer reaches ~3 seconds
            if len(self.buffer) >= 48:  # 3 seconds at 16kHz
                audio_data = np.concatenate(self.buffer)
                self.buffer = []
                
                # Convert to float32 and normalize
                audio_float = audio_data.astype(np.float32) / 32768.0
                
                # Transcribe
                segments, info = self.model.transcribe(
                    audio_float,
                    language=language,
                    beam_size=5,
                    vad_filter=True
                )
                
                # Process segments
                result = None
                for segment in segments:
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    text = segment.text.strip()
                    
                    if text:
                        seg_data = {
                            'timestamp': timestamp,
                            'text': text,
                            'start': segment.start,
                            'end': segment.end
                        }
                        self.transcript_segments.append(seg_data)
                        result = seg_data
                
                return result
        except Exception as e:
            logger.error(f"Error transcribing chunk: {e}")
            return None
    
    def transcribe_file(self, audio_file, language='en'):
        """Transcribe entire audio file"""
        try:
            logger.info(f"Transcribing file: {audio_file}")
            
            segments, info = self.model.transcribe(
                audio_file,
                language=language,
                beam_size=5,
                vad_filter=True
            )
            
            transcript = []
            for segment in segments:
                timestamp = f"{segment.start:.1f}s - {segment.end:.1f}s"
                text = segment.text.strip()
                
                if text:
                    transcript.append({
                        'timestamp': timestamp,
                        'text': text,
                        'start': segment.start,
                        'end': segment.end
                    })
            
            logger.info(f"Transcribed {len(transcript)} segments")
            return transcript
        except Exception as e:
            logger.error(f"Error transcribing file: {e}")
            raise
    
    def get_full_transcript(self):
        """Get complete transcript text"""
        return '\n'.join([seg['text'] for seg in self.transcript_segments])
    
    def get_transcript_segments(self):
        """Get all transcript segments"""
        return self.transcript_segments
    
    def clear(self):
        """Clear transcript buffer"""
        self.transcript_segments = []
        self.buffer = []
