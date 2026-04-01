import { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  CardActions,
  Button,
  Grid,
  Chip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  CircularProgress,
  Paper,
  Divider,
  Stack,
} from '@mui/material';
import DownloadIcon from '@mui/icons-material/Download';
import VisibilityIcon from '@mui/icons-material/Visibility';
import EventIcon from '@mui/icons-material/Event';
import AccessTimeIcon from '@mui/icons-material/AccessTime';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';

interface Meeting {
  id: string;
  title: string;
  date: string;
  duration: string;
  status: string;
}

interface MeetingDetails {
  id: string;
  title: string;
  date: string;
  duration: string;
  transcript: string;
  notes: {
    detailed_notes: string;
    key_points: string[];
    decisions: string[];
    action_items: Array<{
      task: string;
      owner?: string;
      due_date?: string;
    }>;
  };
}

export default function MeetingsView() {
  const [meetings, setMeetings] = useState<Meeting[]>([]);
  const [selectedMeeting, setSelectedMeeting] = useState<MeetingDetails | null>(null);
  const [loading, setLoading] = useState(false);
  const [dialogOpen, setDialogOpen] = useState(false);

  useEffect(() => {
    loadMeetings();
  }, []);

  const loadMeetings = async () => {
    try {
      setLoading(true);
      const result = await window.electronAPI.getMeetings();
      if (result.success) {
        setMeetings(result.meetings || []);
      }
    } catch (error) {
      console.error('Error loading meetings:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleViewMeeting = async (meetingId: string) => {
    try {
      setLoading(true);
      const result = await window.electronAPI.getMeeting(meetingId);
      if (result.success) {
        setSelectedMeeting(result.meeting);
        setDialogOpen(true);
      }
    } catch (error) {
      console.error('Error loading meeting:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleExport = async (meetingId: string, format: 'markdown' | 'pdf') => {
    try {
      const result = await window.electronAPI.exportMeeting(meetingId, format);
      if (result.success) {
        alert(`Meeting exported to: ${result.path}`);
      }
    } catch (error) {
      console.error('Error exporting meeting:', error);
    }
  };

  return (
    <Box>
      {/* Header */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" gutterBottom sx={{ fontWeight: 700, mb: 1 }}>
          Past Meetings
        </Typography>
        <Typography variant="body1" color="text.secondary">
          View, export, and manage your recorded meeting notes
        </Typography>
      </Box>

      {loading && meetings.length === 0 ? (
        <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: 300 }}>
          <CircularProgress size={48} />
        </Box>
      ) : meetings.length === 0 ? (
        <Card 
          elevation={0}
          sx={{ 
            border: '2px dashed',
            borderColor: 'divider',
            textAlign: 'center',
            py: 8,
          }}
        >
          <EventIcon sx={{ fontSize: 64, color: 'text.disabled', mb: 2 }} />
          <Typography variant="h6" color="text.secondary" gutterBottom>
            No meetings recorded yet
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Start your first meeting recording to see it here
          </Typography>
        </Card>
      ) : (
        <Grid container spacing={3}>
          {meetings.map((meeting) => (
            <Grid item xs={12} sm={6} lg={4} key={meeting.id}>
              <Card 
                elevation={0}
                sx={{ 
                  height: '100%',
                  display: 'flex',
                  flexDirection: 'column',
                  border: '1px solid',
                  borderColor: 'divider',
                  transition: 'all 0.2s',
                  '&:hover': {
                    borderColor: 'primary.main',
                    boxShadow: '0 4px 12px rgba(37, 99, 235, 0.15)',
                  },
                }}
              >
                <CardContent sx={{ flex: 1, p: 3 }}>
                  <Stack spacing={2}>
                    <Box>
                      <Typography variant="h6" gutterBottom sx={{ fontWeight: 600, mb: 1 }}>
                        {meeting.title}
                      </Typography>
                      <Chip
                        icon={<CheckCircleIcon sx={{ fontSize: 16 }} />}
                        label={meeting.status}
                        size="small"
                        color={meeting.status === 'completed' ? 'success' : 'default'}
                        sx={{ 
                          fontWeight: 600,
                          textTransform: 'capitalize',
                        }}
                      />
                    </Box>
                    
                    <Divider />
                    
                    <Stack spacing={1}>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <EventIcon sx={{ fontSize: 18, color: 'text.secondary' }} />
                        <Typography variant="body2" color="text.secondary">
                          {meeting.date}
                        </Typography>
                      </Box>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <AccessTimeIcon sx={{ fontSize: 18, color: 'text.secondary' }} />
                        <Typography variant="body2" color="text.secondary">
                          Duration: {meeting.duration}
                        </Typography>
                      </Box>
                    </Stack>
                  </Stack>
                </CardContent>
                <CardActions sx={{ p: 2, pt: 0, gap: 1 }}>
                  <Button
                    fullWidth
                    variant="outlined"
                    startIcon={<VisibilityIcon />}
                    onClick={() => handleViewMeeting(meeting.id)}
                  >
                    View Details
                  </Button>
                  <Button
                    fullWidth
                    variant="contained"
                    startIcon={<DownloadIcon />}
                    onClick={() => handleExport(meeting.id, 'markdown')}
                  >
                    Export
                  </Button>
                </CardActions>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}

      {/* Meeting Details Dialog */}
      <Dialog
        open={dialogOpen}
        onClose={() => setDialogOpen(false)}
        maxWidth="md"
        fullWidth
        PaperProps={{
          sx: {
            borderRadius: 3,
          }
        }}
      >
        <DialogTitle sx={{ pb: 1 }}>
          <Typography variant="h5" sx={{ fontWeight: 700 }}>
            {selectedMeeting?.title}
          </Typography>
          <Typography variant="body2" color="text.secondary">
            {selectedMeeting?.date}
          </Typography>
        </DialogTitle>
        <DialogContent dividers sx={{ p: 4 }}>
          {selectedMeeting && (
            <Stack spacing={4}>
              {/* Detailed Notes */}
              <Box>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 600, mb: 2 }}>
                  📝 Detailed Notes
                </Typography>
                <Paper 
                  elevation={0}
                  sx={{ 
                    p: 3, 
                    bgcolor: '#f8fafc',
                    border: '1px solid',
                    borderColor: 'divider',
                    borderRadius: 2,
                  }}
                >
                  <Typography
                    variant="body1"
                    sx={{ whiteSpace: 'pre-wrap', lineHeight: 1.8 }}
                  >
                    {selectedMeeting.notes.detailed_notes}
                  </Typography>
                </Paper>
              </Box>

              {/* Key Points */}
              <Box>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 600, mb: 2 }}>
                  🔑 Key Points
                </Typography>
                <Stack spacing={1.5}>
                  {selectedMeeting.notes.key_points.map((point, idx) => (
                    <Paper
                      key={idx}
                      elevation={0}
                      sx={{
                        p: 2,
                        bgcolor: '#dbeafe',
                        border: '1px solid #3b82f6',
                        borderRadius: 2,
                      }}
                    >
                      <Typography variant="body1">{point}</Typography>
                    </Paper>
                  ))}
                </Stack>
              </Box>

              {/* Decisions */}
              <Box>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 600, mb: 2 }}>
                  ✅ Decisions
                </Typography>
                <Stack spacing={1.5}>
                  {selectedMeeting.notes.decisions.map((decision, idx) => (
                    <Paper
                      key={idx}
                      elevation={0}
                      sx={{
                        p: 2,
                        bgcolor: '#dcfce7',
                        border: '1px solid #22c55e',
                        borderRadius: 2,
                      }}
                    >
                      <Typography variant="body1">{decision}</Typography>
                    </Paper>
                  ))}
                </Stack>
              </Box>

              {/* Action Items */}
              <Box>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 600, mb: 2 }}>
                  🎯 Action Items
                </Typography>
                <Stack spacing={1.5}>
                  {selectedMeeting.notes.action_items.map((item, idx) => (
                    <Paper
                      key={idx}
                      elevation={0}
                      sx={{
                        p: 2,
                        bgcolor: '#fef3c7',
                        border: '1px solid #f59e0b',
                        borderRadius: 2,
                      }}
                    >
                      <Typography variant="body1" sx={{ fontWeight: 500 }}>
                        {item.task}
                      </Typography>
                      {(item.owner || item.due_date) && (
                        <Box sx={{ display: 'flex', gap: 2, mt: 1 }}>
                          {item.owner && (
                            <Chip
                              label={`Owner: ${item.owner}`}
                              size="small"
                              sx={{ bgcolor: 'white' }}
                            />
                          )}
                          {item.due_date && (
                            <Chip
                              label={`Due: ${item.due_date}`}
                              size="small"
                              sx={{ bgcolor: 'white' }}
                            />
                          )}
                        </Box>
                      )}
                    </Paper>
                  ))}
                </Stack>
              </Box>
            </Stack>
          )}
        </DialogContent>
        <DialogActions sx={{ p: 3, gap: 1 }}>
          <Button 
            onClick={() => handleExport(selectedMeeting!.id, 'pdf')}
            startIcon={<DownloadIcon />}
            variant="outlined"
          >
            Export PDF
          </Button>
          <Button 
            onClick={() => handleExport(selectedMeeting!.id, 'markdown')}
            startIcon={<DownloadIcon />}
            variant="outlined"
          >
            Export Markdown
          </Button>
          <Box sx={{ flex: 1 }} />
          <Button onClick={() => setDialogOpen(false)} variant="contained">
            Close
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
