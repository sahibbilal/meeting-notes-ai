import { useState, useEffect } from 'react';
import {
  Box,
  Button,
  Card,
  CardContent,
  Typography,
  TextField,
  CircularProgress,
  Alert,
  Paper,
  Chip,
} from '@mui/material';
import MicIcon from '@mui/icons-material/Mic';
import StopIcon from '@mui/icons-material/Stop';
import FiberManualRecordIcon from '@mui/icons-material/FiberManualRecord';

interface TranscriptSegment {
  timestamp: string;
  speaker?: string;
  text: string;
}

export default function RecordingView() {
  const [isRecording, setIsRecording] = useState(false);
  const [meetingTitle, setMeetingTitle] = useState('');
  const [transcript, setTranscript] = useState<TranscriptSegment[]>([]);
  const [status, setStatus] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    // Listen for transcript updates from Python
    window.electronAPI?.onTranscriptUpdate((data: TranscriptSegment) => {
      setTranscript((prev) => [...prev, data]);
    });

    window.electronAPI?.onRecordingStatus((status: string) => {
      setStatus(status);
    });

    return () => {
      window.electronAPI?.removeAllListeners('transcript-update');
      window.electronAPI?.removeAllListeners('recording-status');
    };
  }, []);

  const handleStartRecording = async () => {
    try {
      setError('');
      setTranscript([]);
      
      // Check if electronAPI is available
      if (!window.electronAPI) {
        setError('Electron API not loaded. Please ensure the app is running in Electron.');
        console.error('window.electronAPI is undefined');
        return;
      }
      
      const result = await window.electronAPI.startRecording({
        title: meetingTitle || 'Untitled Meeting',
        language: 'en',
      });
      
      if (result.success) {
        setIsRecording(true);
        setStatus('Recording...');
      } else {
        setError(result.error || 'Failed to start recording');
      }
    } catch (err) {
      setError('Error starting recording: ' + (err as Error).message);
    }
  };

  const handleStopRecording = async () => {
    try {
      const result = await window.electronAPI.stopRecording();
      if (result.success) {
        setIsRecording(false);
        setStatus('Processing notes...');
      } else {
        setError(result.error || 'Failed to stop recording');
      }
    } catch (err) {
      setError('Error stopping recording: ' + (err as Error).message);
    }
  };

  return (
    <Box>
      {/* Recording Control Card */}
      <Card 
        elevation={0}
        sx={{ 
          mb: 4,
          background: isRecording 
            ? 'linear-gradient(135deg, #fef3c7 0%, #fed7aa 100%)'
            : 'linear-gradient(135deg, #dbeafe 0%, #e0e7ff 100%)',
          border: '1px solid',
          borderColor: isRecording ? '#fbbf24' : '#3b82f6',
        }}
      >
        <CardContent sx={{ p: 4 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 3 }}>
            <Box>
              <Typography variant="h5" gutterBottom sx={{ fontWeight: 700, mb: 0.5 }}>
                {isRecording ? 'Recording in Progress' : 'Ready to Record'}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {isRecording ? status : 'Enter a title and start your meeting recording'}
              </Typography>
            </Box>
            {isRecording && (
              <Chip
                icon={<FiberManualRecordIcon sx={{ fontSize: 16, animation: 'pulse 2s infinite' }} />}
                label="LIVE"
                color="error"
                sx={{ fontWeight: 700 }}
              />
            )}
          </Box>

          <TextField
            fullWidth
            label="Meeting Title"
            placeholder="e.g., Weekly Team Sync, Client Review Meeting"
            value={meetingTitle}
            onChange={(e) => setMeetingTitle(e.target.value)}
            disabled={isRecording}
            sx={{ 
              mb: 3,
              '& .MuiOutlinedInput-root': {
                bgcolor: 'white',
              }
            }}
          />

          <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
            {!isRecording ? (
              <Button
                variant="contained"
                color="primary"
                startIcon={<MicIcon />}
                onClick={handleStartRecording}
                size="large"
                sx={{
                  px: 4,
                  py: 1.5,
                  fontSize: '1rem',
                  boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
                }}
              >
                Start Recording
              </Button>
            ) : (
              <Button
                variant="contained"
                color="error"
                startIcon={<StopIcon />}
                onClick={handleStopRecording}
                size="large"
                sx={{
                  px: 4,
                  py: 1.5,
                  fontSize: '1rem',
                  boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)',
                }}
              >
                Stop Recording
              </Button>
            )}

            {isRecording && (
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <CircularProgress size={24} thickness={5} />
                <Typography variant="body1" sx={{ fontWeight: 500 }}>
                  Processing audio...
                </Typography>
              </Box>
            )}
          </Box>

          {error && (
            <Alert 
              severity="error" 
              sx={{ 
                mt: 3,
                borderRadius: 2,
                '& .MuiAlert-message': {
                  fontWeight: 500,
                }
              }}
            >
              {error}
            </Alert>
          )}
        </CardContent>
      </Card>

      {/* Live Transcript */}
      {transcript.length > 0 && (
        <Card elevation={0} sx={{ border: '1px solid', borderColor: 'divider' }}>
          <CardContent sx={{ p: 4 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 3 }}>
              <Typography variant="h6" sx={{ fontWeight: 600 }}>
                Live Transcript
              </Typography>
              <Chip 
                label={`${transcript.length} segments`} 
                size="small" 
                sx={{ bgcolor: 'primary.50', color: 'primary.main', fontWeight: 600 }}
              />
            </Box>
            
            <Paper
              elevation={0}
              sx={{
                maxHeight: '500px',
                overflow: 'auto',
                p: 3,
                bgcolor: '#f8fafc',
                border: '1px solid',
                borderColor: 'divider',
                borderRadius: 2,
              }}
            >
              {transcript.map((segment, index) => (
                <Box 
                  key={index} 
                  sx={{ 
                    mb: 2.5,
                    pb: 2.5,
                    borderBottom: index < transcript.length - 1 ? '1px solid' : 'none',
                    borderColor: 'divider',
                  }}
                >
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 0.5 }}>
                    <Typography 
                      variant="caption" 
                      sx={{ 
                        color: 'primary.main',
                        fontWeight: 600,
                        bgcolor: 'primary.50',
                        px: 1,
                        py: 0.25,
                        borderRadius: 1,
                      }}
                    >
                      {segment.timestamp}
                    </Typography>
                    {segment.speaker && (
                      <Typography variant="caption" sx={{ color: 'text.secondary', fontWeight: 500 }}>
                        {segment.speaker}
                      </Typography>
                    )}
                  </Box>
                  <Typography variant="body1" sx={{ lineHeight: 1.7 }}>
                    {segment.text}
                  </Typography>
                </Box>
              ))}
            </Paper>
          </CardContent>
        </Card>
      )}
    </Box>
  );
}
