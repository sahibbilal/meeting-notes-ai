# Meeting Notes AI - Planning Draft

## Plan: Multi-Platform Live Meeting Notes

DRAFT: We'll build a personal desktop application that captures meetings live using local audio (mic + speaker), generates multilingual detailed notes + key points + decisions + action items using local Ollama models, and saves results locally (with optional future cloud sync/email). This is for personal record-keeping, not professional/enterprise use. Architecture will be modular so platform connectors (Zoom/Meet/Teams metadata) can be added later without reworking core logic.

## Steps
1. Define product scope + acceptance criteria in `docs/product/scope.md` with clear MVP outcomes (local audio capture, multilingual via Ollama, local storage, plain export formats).
2. Define desktop architecture in `docs/architecture/desktop-app.md`: audio capture (mic + speaker loopback), real-time STT, local Ollama integration, local file storage.
3. Specify transcription and intelligence pipeline in `docs/architecture/pipeline.md` for `AudioCaptureService` -> `TranscriptionService` -> `NoteSynthesisService` (Ollama) -> `ActionItemExtractor` (Ollama).
4. Define personal data handling in `docs/security/personal-data.md`: local-only by default, user consent flow, optional encryption, no cloud by default.
5. Define output contracts in `docs/product/output-schema.md` for `MeetingNote`, `KeyPoint`, `Decision`, `ActionItem` (owner, due date, confidence).
6. Design local storage and export in `docs/product/delivery.md`: local folder structure, Markdown/PDF export, settings persistence.
7. Produce the PRD draft in `docs/prd/meeting-notes-prd.md` with personal use cases, user stories, NFRs, edge cases, and release phases.
8. Finalize execution backlog in `docs/plan/implementation-phases.md` with milestones (M0 desktop foundation, M1 local capture + STT, M2 Ollama integration, M3 export + polish).

## Verification
- Validate PRD completeness against a checklist in `docs/prd/prd-checklist.md` (scope, UX, NFRs, security, local storage).
- Run architecture review against failure scenarios in `docs/architecture/failure-modes.md` (dropped audio, low-confidence transcription, mixed-language meetings, Ollama model errors).
- Confirm MVP readiness gates in `docs/plan/release-gates.md`: note quality thresholds, latency targets, local export success rates.

## Decisions
- Live capture is required from MVP using local audio (mic + speaker).
- Output must include detailed notes, key points, decisions, and action items.
- Multilingual support is required from MVP using local Ollama models.
- Product target is personal desktop app for individual record-keeping.
- Delivery channels for MVP: local file storage, Markdown/PDF export.
- Platform strategy: desktop-first with optional future connectors for Zoom/Google Meet/Teams metadata.
- No cloud services required for MVP; all processing and storage is local.

---

## Technology Stack (Recommended)

### Selected Stack: Electron + React + Python

**Architecture:**
- **Frontend:** React + TypeScript (running in Electron renderer process)
- **Desktop Shell:** Electron (Node.js) for window management and IPC
- **Backend/Processing:** Python for audio capture, STT, and Ollama integration
- **Communication:** Electron IPC bridge between React frontend and Python backend

**Why This Combination:**
- React provides modern, reactive UI with rich component ecosystem
- Electron handles cross-platform desktop packaging and distribution
- Python excels at audio processing, ML/AI workflows, and Ollama integration
- Clean separation: UI (React) ↔ IPC (Electron) ↔ Processing (Python)

### Frontend Stack (React in Electron)
- **Framework:** React 18+ with TypeScript
- **UI Components:** Material-UI (MUI) or Shadcn/ui
- **State Management:** Zustand (lightweight) or Redux Toolkit
- **Build Tool:** Vite + electron-vite for fast dev experience
- **Styling:** Tailwind CSS or styled-components
- **IPC Client:** Custom hooks for Electron IPC communication

### Desktop Layer (Electron)
- **Version:** Electron 28+ (latest stable)
- **Packager:** Electron Forge or electron-builder
- **IPC:** electron.ipcMain/ipcRenderer for React ↔ Python bridge
- **Process Manager:** Node.js child_process to spawn Python backend
- **Auto-update:** electron-updater for future releases

### Backend Stack (Python)
- **Version:** Python 3.10+
- **Audio Capture:**
  - `pyaudio` or `sounddevice` for microphone input
  - `pydub` for audio processing
  - Platform-specific system audio capture (WASAPI/PulseAudio/Core Audio)
- **Speech-to-Text:**
  - `faster-whisper` for real-time local transcription
  - `whisper.cpp` Python bindings as alternative
  - Supports multilingual and speaker diarization
- **Ollama Integration:**
  - `requests` or `httpx` for REST API calls to localhost:11434
  - Streaming responses for real-time note generation
- **Storage:**
  - `sqlite3` (built-in) for meeting metadata
  - JSON files for structured notes
  - File system for transcripts and exports
- **Export:**
  - `markdown` library for formatted notes
  - `reportlab` or `weasyprint` for PDF generation
- **IPC Server:**
  - Python subprocess listening on stdin/stdout
  - Or simple HTTP server on localhost (Flask/FastAPI)

### Data Flow
```
User Action (React UI)
  ↓
Electron IPC (ipcRenderer.invoke)
  ↓
Electron Main Process (ipcMain.handle)
  ↓
Python Backend (subprocess/HTTP)
  ↓
Audio Capture → Whisper STT → Ollama → Storage
  ↓
Response via IPC
  ↓
React UI Update (live transcription/notes)
```

### File Structure
```
meeting-notes-ai/
├── electron/           # Electron main process
│   ├── main.js         # Entry point, window management
│   ├── preload.js      # IPC bridge (secure context)
│   └── python-bridge.js # Python subprocess manager
├── src/                # React frontend
│   ├── components/     # UI components
│   ├── hooks/          # Custom hooks (IPC, state)
│   ├── pages/          # Main views
│   ├── App.tsx         # Root component
│   └── main.tsx        # React entry
├── python/             # Python backend
│   ├── main.py         # Backend entry point
│   ├── audio_capture.py # Audio recording
│   ├── transcription.py # Whisper STT
│   ├── ollama_service.py # Note generation
│   ├── storage.py      # SQLite + file storage
│   └── export.py       # Markdown/PDF export
├── package.json        # Node dependencies
├── requirements.txt    # Python dependencies
└── electron.config.js  # Build configuration
```

### Development Tools
- **TypeScript:** Type safety across React and Electron
- **ESLint + Prettier:** Code formatting
- **Concurrently:** Run Electron + React dev servers together
- **Python venv:** Isolated Python environment
- **Hot Reload:** Vite HMR for React, electron-reloader for main process

### Deployment & Distribution
- **Bundling:** Electron builder packages app + Python runtime
- **Python Distribution:** PyInstaller or embed Python in bundle
- **Installers:** 
  - Windows: `.exe` (NSIS installer)
  - macOS: `.dmg` or `.app` (code-signed)
  - Linux: `.AppImage` or `.deb`
- **Size:** ~150-250MB (includes Electron + Python + dependencies)

---

## API and Integration Requirements

### Meeting Platform APIs (Desktop Approach)
**For MVP:** No platform APIs required - using local audio capture instead.

- **Desktop Audio Capture:**
  - Microphone input capture (user's voice and local audio).
  - System audio/speaker loopback capture (remote participants' voices).
  - OS-level permissions required (not silent/hidden capture).
  - User consent and recording indicator displayed in app.
  - All capture happens locally; no platform API integration needed.

- **Future Enhancements (Optional):**
  - **Zoom API:** OAuth for calendar sync, meeting metadata, participant list.
  - **Google Meet / Workspace APIs:** Meeting schedule and participant info.
  - **Microsoft Teams / Graph APIs:** Meeting events and attendance data.
  - Note: Platform APIs would only provide metadata enrichment, not audio capture.

### Core Product APIs (to build)
- **Future only:** Auth API: signup/login, tenant creation, role management (not needed for personal local use).
- **Future only:** Connector API: connect/disconnect Zoom, Meet, Teams accounts (optional metadata enrichment).
- Local App API (internal): start/stop capture session, meeting metadata (manual entry or auto-detect).
- Storage API (local): save/retrieve notes, key points, decisions, action items from local files.
- Export API (local): Markdown/PDF generation and file system save.

### External Service APIs
- Speech-to-Text API (real-time + batch), multilingual diarization support (e.g., Whisper locally or cloud STT if needed).
- **Local Ollama models** for summarization and action-item extraction (no external LLM API).
- **Future only:** Email API (e.g., SendGrid/AWS SES/Microsoft Graph Mail) - for now, all output saved locally.
- **Future only:** Optional notification API (Slack/Teams webhooks).
- **Not needed for MVP:** Object storage API - using local file system instead.

### Security/Compliance Controls (Personal Use)
- **Optional:** Local encryption for sensitive notes (user-controlled password/key).
- **Future only:** Secret management (vault/KMS) if cloud sync is added.
- Local audit log (simple file-based logging of capture sessions).
- User-controlled data retention and deletion (delete local files).

---

## Expense / Cost Estimate (Personal Desktop App)

> Personal use case with local processing. Costs are primarily hardware/development time, not recurring cloud bills.

### 1) One-time Build Cost (self-development or small contract)
- MVP desktop app development (4-8 weeks, solo or small team): **$5,000 - $25,000** (if outsourced) or **free** (self-build).
- UX/design for simple desktop UI: **$500 - $3,000** or **free** (basic UI frameworks).
- Testing/QA on Windows/Mac/Linux: **$500 - $2,000** or **free** (self-test).
- **Total one-time range:** **$6,000 - $30,000** (outsourced) or **$0 - minimal** (self-build).

### 2) Monthly Running Cost (personal use)
- **$0/month** for MVP - all processing is local.
- Optional STT API if not using local Whisper: **$0 - $50/month** (light personal use).
- Optional cloud backup/sync (future): **$5 - $20/month**.
- **Total monthly range for MVP:** **$0 - $5/month** (essentially free).

### 3) Hardware Requirements
- CPU: Modern quad-core or better for real-time STT.
- RAM: 8GB minimum, 16GB recommended for smooth Ollama performance.
- Storage: 10-50GB for Ollama models + meeting archives.
- GPU (optional): Speeds up Ollama inference; not required but helpful.

### 4) Per-Meeting Cost
- **$0** - all processing is local, no API charges.
- Electricity cost negligible (< $0.01 per hour of processing).

### 5) Cost Optimization for Personal Use
- Use smaller Ollama models (7B params) for faster processing on modest hardware.
- Limit audio retention; delete raw audio after transcription if not needed.
- Incremental summarization during meeting reduces post-meeting processing time.
- Cache common meeting patterns/templates to speed up note generation.

---

## Proposed PRD Finalization Inputs (Next)
Before final PRD sign-off, confirm:
1. Desktop platform priority (Windows first, then Mac/Linux, or all at once).
2. Real-time quality target (latency and note accuracy thresholds for live capture).
3. Local storage strategy (folder structure, file formats, backup recommendations).
4. Ollama model selection (which models for summarization, action extraction, multilingual support).
5. Future feature priority (cloud sync, email delivery, platform API connectors).
