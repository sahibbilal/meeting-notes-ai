"""
Storage service for meeting data using SQLite and file system
"""
import logging
import sqlite3
import json
from datetime import datetime
from pathlib import Path
import uuid

logger = logging.getLogger(__name__)

class StorageService:
    def __init__(self, db_path="data/meetings.db"):
        self.db_path = db_path
        Path("data").mkdir(exist_ok=True)
        self._init_database()
        
    def _init_database(self):
        """Initialize SQLite database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS meetings (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                date TEXT NOT NULL,
                start_time TEXT,
                end_time TEXT,
                duration TEXT,
                status TEXT,
                audio_path TEXT,
                transcript_path TEXT,
                notes_path TEXT,
                created_at TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("Database initialized")
    
    def create_meeting(self, title):
        """Create a new meeting entry"""
        meeting_id = str(uuid.uuid4())
        date = datetime.now().strftime("%Y-%m-%d")
        start_time = datetime.now().strftime("%H:%M:%S")
        created_at = datetime.now().isoformat()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO meetings (id, title, date, start_time, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (meeting_id, title, date, start_time, 'recording', created_at))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Created meeting: {meeting_id}")
        return meeting_id
    
    def save_meeting_data(self, meeting_id, transcript, notes, audio_path):
        """Save meeting transcript and notes"""
        # Save transcript to file
        transcript_path = f"data/meetings/{meeting_id}_transcript.txt"
        Path(transcript_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(transcript_path, 'w', encoding='utf-8') as f:
            f.write(transcript)
        
        # Save notes to file
        notes_path = f"data/meetings/{meeting_id}_notes.json"
        with open(notes_path, 'w', encoding='utf-8') as f:
            json.dump(notes, f, indent=2, ensure_ascii=False)
        
        # Calculate duration
        end_time = datetime.now().strftime("%H:%M:%S")
        
        # Update database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE meetings 
            SET end_time = ?, status = ?, audio_path = ?, 
                transcript_path = ?, notes_path = ?
            WHERE id = ?
        ''', (end_time, 'completed', audio_path, transcript_path, 
              notes_path, meeting_id))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Saved meeting data: {meeting_id}")
    
    def get_all_meetings(self):
        """Get list of all meetings"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, title, date, start_time, end_time, duration, status
            FROM meetings
            ORDER BY created_at DESC
        ''')
        
        meetings = []
        for row in cursor.fetchall():
            meetings.append(dict(row))
        
        conn.close()
        return meetings
    
    def get_meeting(self, meeting_id):
        """Get meeting details with transcript and notes"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM meetings WHERE id = ?
        ''', (meeting_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            raise Exception(f"Meeting not found: {meeting_id}")
        
        meeting = dict(row)
        
        # Load transcript
        if meeting['transcript_path']:
            try:
                with open(meeting['transcript_path'], 'r', encoding='utf-8') as f:
                    meeting['transcript'] = f.read()
            except Exception as e:
                logger.error(f"Error loading transcript: {e}")
                meeting['transcript'] = ""
        
        # Load notes
        if meeting['notes_path']:
            try:
                with open(meeting['notes_path'], 'r', encoding='utf-8') as f:
                    meeting['notes'] = json.load(f)
            except Exception as e:
                logger.error(f"Error loading notes: {e}")
                meeting['notes'] = {}
        
        return meeting
    
    def delete_meeting(self, meeting_id):
        """Delete a meeting and its associated files"""
        meeting = self.get_meeting(meeting_id)
        
        # Delete files
        for path_key in ['audio_path', 'transcript_path', 'notes_path']:
            path = meeting.get(path_key)
            if path:
                try:
                    Path(path).unlink(missing_ok=True)
                except Exception as e:
                    logger.error(f"Error deleting file {path}: {e}")
        
        # Delete from database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM meetings WHERE id = ?', (meeting_id,))
        conn.commit()
        conn.close()
        
        logger.info(f"Deleted meeting: {meeting_id}")
