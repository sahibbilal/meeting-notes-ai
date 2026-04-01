const { contextBridge, ipcRenderer } = require('electron');

// Expose protected methods that allow the renderer process to use
// the ipcRenderer without exposing the entire object
contextBridge.exposeInMainWorld('electronAPI', {
  // Recording controls
  startRecording: (config) => ipcRenderer.invoke('start-recording', config),
  stopRecording: () => ipcRenderer.invoke('stop-recording'),
  
  // Meetings
  getMeetings: () => ipcRenderer.invoke('get-meetings'),
  getMeeting: (meetingId) => ipcRenderer.invoke('get-meeting', meetingId),
  exportMeeting: (meetingId, format) => ipcRenderer.invoke('export-meeting', meetingId, format),
  
  // Events from Python
  onTranscriptUpdate: (callback) => {
    ipcRenderer.on('transcript-update', (event, data) => callback(data));
  },
  onNotesUpdate: (callback) => {
    ipcRenderer.on('notes-update', (event, data) => callback(data));
  },
  onRecordingStatus: (callback) => {
    ipcRenderer.on('recording-status', (event, status) => callback(status));
  },
  onPythonLog: (callback) => {
    ipcRenderer.on('python-log', (event, log) => callback(log));
  },
  
  // Remove listeners
  removeAllListeners: (channel) => {
    ipcRenderer.removeAllListeners(channel);
  },
});
