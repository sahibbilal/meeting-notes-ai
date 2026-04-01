const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const { spawn } = require('child_process');
const isDev = process.env.NODE_ENV === 'development' || !app.isPackaged;

let mainWindow = null;
let pythonProcess = null;

// Start Python backend
function startPythonBackend() {
  // Use 'py' on Windows, 'python3' on Unix
  const pythonCmd = process.platform === 'win32' ? 'py' : 'python3';
  
  const pythonPath = isDev
    ? pythonCmd
    : path.join(process.resourcesPath, 'python', 'venv', 'Scripts', 'python.exe');
  
  const scriptPath = isDev
    ? path.join(__dirname, '..', 'python', 'main.py')
    : path.join(process.resourcesPath, 'python', 'main.py');

  console.log('Starting Python backend:', pythonPath, scriptPath);

  pythonProcess = spawn(pythonPath, [scriptPath]);

  pythonProcess.stdout.on('data', (data) => {
    console.log(`Python: ${data}`);
    if (mainWindow) {
      mainWindow.webContents.send('python-log', data.toString());
    }
  });

  pythonProcess.stderr.on('data', (data) => {
    console.error(`Python Error: ${data}`);
  });

  pythonProcess.on('close', (code) => {
    console.log(`Python process exited with code ${code}`);
  });
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true,
    },
  });

  if (isDev) {
    const devServerUrl = 'http://localhost:5173';
    console.log('Loading from dev server:', devServerUrl);
    mainWindow.loadURL(devServerUrl);
    mainWindow.webContents.openDevTools();
  } else {
    mainWindow.loadFile(path.join(__dirname, '..', 'dist', 'index.html'));
  }

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

app.whenReady().then(() => {
  createWindow();
  startPythonBackend();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('before-quit', () => {
  if (pythonProcess) {
    pythonProcess.kill();
  }
});

// IPC Handlers
ipcMain.handle('python-request', async (event, request) => {
  return new Promise((resolve, reject) => {
    // Send request to Python via stdin
    pythonProcess.stdin.write(JSON.stringify(request) + '\n');

    // Listen for response (simplified - in production use proper message queue)
    const timeout = setTimeout(() => {
      reject(new Error('Python request timeout'));
    }, 30000);

    pythonProcess.stdout.once('data', (data) => {
      clearTimeout(timeout);
      try {
        const response = JSON.parse(data.toString());
        resolve(response);
      } catch (error) {
        reject(error);
      }
    });
  });
});

// Start recording
ipcMain.handle('start-recording', async (event, config) => {
  console.log('Starting recording with config:', config);
  return await sendPythonRequest({ action: 'start_recording', config });
});

// Stop recording
ipcMain.handle('stop-recording', async () => {
  console.log('Stopping recording');
  return await sendPythonRequest({ action: 'stop_recording' });
});

// Get meetings list
ipcMain.handle('get-meetings', async () => {
  return await sendPythonRequest({ action: 'get_meetings' });
});

// Get meeting details
ipcMain.handle('get-meeting', async (event, meetingId) => {
  return await sendPythonRequest({ action: 'get_meeting', meeting_id: meetingId });
});

// Export meeting
ipcMain.handle('export-meeting', async (event, meetingId, format) => {
  return await sendPythonRequest({ 
    action: 'export_meeting', 
    meeting_id: meetingId,
    format: format 
  });
});

// Helper function to send requests to Python
function sendPythonRequest(request) {
  return new Promise((resolve, reject) => {
    if (!pythonProcess) {
      reject(new Error('Python backend not running'));
      return;
    }

    const requestId = Date.now().toString();
    request.request_id = requestId;

    pythonProcess.stdin.write(JSON.stringify(request) + '\n');

    const timeout = setTimeout(() => {
      reject(new Error('Python request timeout'));
    }, 30000);

    const responseHandler = (data) => {
      try {
        const response = JSON.parse(data.toString());
        if (response.request_id === requestId) {
          clearTimeout(timeout);
          pythonProcess.stdout.removeListener('data', responseHandler);
          resolve(response);
        }
      } catch (error) {
        // Ignore parse errors, might be log messages
      }
    };

    pythonProcess.stdout.on('data', responseHandler);
  });
}
