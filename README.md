# Meeting Notes AI

Desktop application for recording meetings, generating live transcripts, and producing structured AI meeting notes (detailed notes, key points, decisions, and action items) using local models.

## Overview

Meeting Notes AI combines:

- Electron for desktop shell and process orchestration
- React + TypeScript + Material UI for UI
- Python for audio capture, transcription, summarization, storage, and export
- Ollama for local LLM-based note generation
- SQLite + filesystem for persistence

The app is designed for local-first usage so meeting audio and notes remain on your machine.

## Core Features

- Live meeting recording from microphone input
- Near real-time transcription updates in the UI
- AI-generated output from transcript:
	- Detailed notes
	- Key points
	- Decisions
	- Action items
- Meeting history view with details dialog
- Export to Markdown and PDF (PDF falls back to Markdown if WeasyPrint is unavailable)

## Architecture

### 1) Desktop layer (Electron)

- Creates the desktop window
- Starts the Python backend process
- Exposes secure IPC methods via preload script
- Routes renderer requests to Python (`start-recording`, `stop-recording`, `get-meetings`, `get-meeting`, `export-meeting`)

### 2) UI layer (React)

- Recording page:
	- meeting title input
	- start/stop recording controls
	- live transcript panel
- Meetings page:
	- list of past meetings from SQLite
	- detailed meeting dialog
	- export buttons

### 3) Backend layer (Python)

- `audio_capture.py`: captures audio and writes `.wav`
- `transcription.py`: runs Whisper (`faster-whisper`) for chunk/file transcription
- `ollama_service.py`: generates structured notes via Ollama API
- `storage.py`: stores metadata in SQLite and transcript/notes on disk
- `export.py`: exports Markdown/PDF artifacts

## Tech Stack

- Frontend: React 18, TypeScript, Vite, Material UI
- Desktop: Electron
- Python AI/backend: sounddevice, faster-whisper, httpx
- Storage: SQLite + JSON/TXT files
- Packaging: electron-builder

## Prerequisites

- Node.js 18+
- Python 3.10+
- Ollama installed and running locally

Recommended Ollama model:

- `llama3` (default in current Python service)

## Setup

### Windows quick setup

```powershell
.\setup.ps1
```

### Manual setup (all platforms)

```bash
# 1) Install Node dependencies
npm install

# 2) Create Python virtual environment
python -m venv venv

# 3) Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 4) Install Python dependencies
pip install -r requirements.txt

# 5) Ensure data directories exist
mkdir -p data/recordings data/meetings data/exports
```

## Ollama setup

```bash
# Start Ollama service
ollama serve

# Pull model (default expected by backend)
ollama pull llama3
```

You can use another model, but update `python/ollama_service.py` if needed.

## Run in Development

```bash
npm run dev
```

This starts:

- Vite dev server on port `5173`
- Electron app that loads from the Vite URL
- Python backend process launched by Electron

## Build for Production

```bash
npm run build
npm run build:electron
```

Build artifacts are written to `dist-electron/`.

## How Data Is Stored

- Database: `data/meetings.db`
- Raw recordings: `data/recordings/*.wav`
- Transcript files: `data/meetings/*_transcript.txt`
- Notes JSON: `data/meetings/*_notes.json`
- Exports: `data/exports/*`
- Logs: `meeting-notes.log`

## IPC Contract Summary

Renderer (React) invokes Electron preload API, Electron forwards to Python:

- `startRecording(config)` -> `start_recording`
- `stopRecording()` -> `stop_recording`
- `getMeetings()` -> `get_meetings`
- `getMeeting(meetingId)` -> `get_meeting`
- `exportMeeting(meetingId, format)` -> `export_meeting`

Python responses include `success` and optional payload/error.

## Scripts

- `npm run dev`: run Vite + Electron in dev mode
- `npm run build`: build frontend
- `npm run build:electron`: package desktop app
- `npm run preview`: preview built frontend
- `npm run lint`: run ESLint
- `npm run format`: format source files

## Troubleshooting

### Python dependencies fail to import

- Ensure your virtual environment is activated before launching from terminal.
- Verify modules quickly with:

```bat
test-python.bat
```

### Ollama connection issues

- Confirm Ollama daemon is running: `ollama serve`
- Confirm model is installed: `ollama list`
- Pull model if missing: `ollama pull llama3`

### No transcript updates

- Check microphone permissions in OS settings
- Verify input device is available
- Review `meeting-notes.log` and Electron console output

### PDF export not generated

- `weasyprint` is optional and not installed by default
- Without it, export gracefully falls back to Markdown

## Project Structure

```text
meeting-notes-ai/
|- electron/
|  |- main.js
|  |- preload.js
|- python/
|  |- main.py
|  |- audio_capture.py
|  |- transcription.py
|  |- ollama_service.py
|  |- storage.py
|  |- export.py
|- src/
|  |- App.tsx
|  |- components/
|     |- RecordingView.tsx
|     |- MeetingsView.tsx
|- data/
|  |- exports/
|  |- meetings.db
|- setup.ps1
|- requirements.txt
|- package.json
```

## License

MIT
