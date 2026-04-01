// Type definitions for Electron API
export interface ElectronAPI {
  startRecording: (config: { title: string; language: string }) => Promise<any>;
  stopRecording: () => Promise<any>;
  getMeetings: () => Promise<any>;
  getMeeting: (meetingId: string) => Promise<any>;
  exportMeeting: (meetingId: string, format: 'markdown' | 'pdf') => Promise<any>;
  onTranscriptUpdate: (callback: (data: any) => void) => void;
  onNotesUpdate: (callback: (data: any) => void) => void;
  onRecordingStatus: (callback: (status: string) => void) => void;
  onPythonLog: (callback: (log: string) => void) => void;
  removeAllListeners: (channel: string) => void;
}

declare global {
  interface Window {
    electronAPI: ElectronAPI;
  }
}

export {};
