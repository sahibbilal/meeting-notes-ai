"""
Main entry point for Python backend.
Handles IPC communication with Electron process.
"""
import sys
import json
import logging
from datetime import datetime
from audio_capture import AudioCapture
from transcription import TranscriptionService
from ollama_service import OllamaService
from storage import StorageService
from export import ExportService

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('meeting-notes.log'),
        logging.StreamHandler(sys.stderr)
    ]
)
logger = logging.getLogger(__name__)

class BackendService:
    def __init__(self):
        self.audio_capture = AudioCapture()
        self.transcription = TranscriptionService()
        self.ollama = OllamaService()
        self.storage = StorageService()
        self.export = ExportService()
        self.current_meeting_id = None
        self.is_recording = False
        
    def handle_request(self, request):
        """Handle incoming requests from Electron"""
        action = request.get('action')
        request_id = request.get('request_id')
        
        try:
            if action == 'start_recording':
                result = self.start_recording(request.get('config', {}))
            elif action == 'stop_recording':
                result = self.stop_recording()
            elif action == 'get_meetings':
                result = self.get_meetings()
            elif action == 'get_meeting':
                result = self.get_meeting(request.get('meeting_id'))
            elif action == 'export_meeting':
                result = self.export_meeting(
                    request.get('meeting_id'),
                    request.get('format', 'markdown')
                )
            else:
                result = {'success': False, 'error': f'Unknown action: {action}'}
        except Exception as e:
            logger.error(f"Error handling request: {e}", exc_info=True)
            result = {'success': False, 'error': str(e)}
        
        # Add request_id to response
        result['request_id'] = request_id
        return result
    
    def start_recording(self, config):
        """Start audio recording and transcription"""
        try:
            if self.is_recording:
                return {'success': False, 'error': 'Already recording'}
            
            # Create new meeting
            title = config.get('title', 'Untitled Meeting')
            language = config.get('language', 'en')
            
            self.current_meeting_id = self.storage.create_meeting(title)
            
            # Start audio capture
            self.audio_capture.start(
                callback=self.on_audio_data,
                language=language
            )
            
            self.is_recording = True
            logger.info(f"Started recording meeting: {self.current_meeting_id}")
            
            return {
                'success': True,
                'meeting_id': self.current_meeting_id
            }
        except Exception as e:
            logger.error(f"Error starting recording: {e}", exc_info=True)
            return {'success': False, 'error': str(e)}
    
    def stop_recording(self):
        """Stop recording and process notes"""
        try:
            if not self.is_recording:
                return {'success': False, 'error': 'Not recording'}
            
            # Stop audio capture
            audio_file = self.audio_capture.stop()
            self.is_recording = False
            
            # Get full transcript
            transcript = self.transcription.get_full_transcript()
            
            # Generate notes using Ollama
            notes = self.ollama.generate_notes(transcript)
            
            # Save to storage
            self.storage.save_meeting_data(
                self.current_meeting_id,
                transcript=transcript,
                notes=notes,
                audio_path=audio_file
            )
            
            logger.info(f"Stopped recording meeting: {self.current_meeting_id}")
            
            return {
                'success': True,
                'meeting_id': self.current_meeting_id
            }
        except Exception as e:
            logger.error(f"Error stopping recording: {e}", exc_info=True)
            return {'success': False, 'error': str(e)}
    
    def on_audio_data(self, audio_chunk):
        """Callback for audio data - transcribe in real-time"""
        try:
            # Transcribe audio chunk
            result = self.transcription.transcribe_chunk(audio_chunk)
            
            if result:
                # Send transcript update to Electron
                self.send_transcript_update(result)
        except Exception as e:
            logger.error(f"Error processing audio: {e}")
    
    def send_transcript_update(self, transcript_data):
        """Send transcript update to Electron (via stdout)"""
        update = {
            'type': 'transcript-update',
            'data': transcript_data
        }
        print(json.dumps(update), flush=True)
    
    def get_meetings(self):
        """Get list of all meetings"""
        try:
            meetings = self.storage.get_all_meetings()
            return {
                'success': True,
                'meetings': meetings
            }
        except Exception as e:
            logger.error(f"Error getting meetings: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_meeting(self, meeting_id):
        """Get details of a specific meeting"""
        try:
            meeting = self.storage.get_meeting(meeting_id)
            return {
                'success': True,
                'meeting': meeting
            }
        except Exception as e:
            logger.error(f"Error getting meeting: {e}")
            return {'success': False, 'error': str(e)}
    
    def export_meeting(self, meeting_id, format):
        """Export meeting notes"""
        try:
            meeting = self.storage.get_meeting(meeting_id)
            
            if format == 'markdown':
                path = self.export.export_markdown(meeting)
            elif format == 'pdf':
                path = self.export.export_pdf(meeting)
            else:
                return {'success': False, 'error': f'Unknown format: {format}'}
            
            return {
                'success': True,
                'path': path
            }
        except Exception as e:
            logger.error(f"Error exporting meeting: {e}")
            return {'success': False, 'error': str(e)}

def main():
    """Main entry point"""
    logger.info("Starting Python backend service")
    service = BackendService()
    
    # Listen for requests from Electron (via stdin)
    for line in sys.stdin:
        try:
            request = json.loads(line.strip())
            response = service.handle_request(request)
            print(json.dumps(response), flush=True)
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON: {e}")
        except Exception as e:
            logger.error(f"Unexpected error: {e}", exc_info=True)

if __name__ == '__main__':
    main()
