# Setup script for Windows

Write-Host "Setting up Meeting Notes AI..." -ForegroundColor Green

# Check Node.js
Write-Host "`nChecking Node.js..." -ForegroundColor Yellow
if (Get-Command node -ErrorAction SilentlyContinue) {
    $nodeVersion = node --version
    Write-Host "✓ Node.js found: $nodeVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Node.js not found. Please install Node.js 18+ from https://nodejs.org/" -ForegroundColor Red
    exit 1
}

# Check Python
Write-Host "`nChecking Python..." -ForegroundColor Yellow
if (Get-Command python -ErrorAction SilentlyContinue) {
    $pythonVersion = python --version
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Python not found. Please install Python 3.10+ from https://python.org/" -ForegroundColor Red
    exit 1
}

# Check Ollama
Write-Host "`nChecking Ollama..." -ForegroundColor Yellow
if (Get-Command ollama -ErrorAction SilentlyContinue) {
    Write-Host "✓ Ollama found" -ForegroundColor Green
} else {
    Write-Host "⚠ Ollama not found. Please install from https://ollama.ai/" -ForegroundColor Yellow
    Write-Host "  You can continue setup and install Ollama later." -ForegroundColor Yellow
}

# Install Node dependencies
Write-Host "`nInstalling Node.js dependencies..." -ForegroundColor Yellow
npm install
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Node.js dependencies installed" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to install Node.js dependencies" -ForegroundColor Red
    exit 1
}

# Setup Python virtual environment
Write-Host "`nSetting up Python environment..." -ForegroundColor Yellow
if (!(Test-Path "venv")) {
    python -m venv venv
    Write-Host "✓ Python virtual environment created" -ForegroundColor Green
} else {
    Write-Host "✓ Python virtual environment already exists" -ForegroundColor Green
}

# Activate venv and install dependencies
Write-Host "`nInstalling Python dependencies..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Python dependencies installed" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to install Python dependencies" -ForegroundColor Red
    exit 1
}

# Create data directories
Write-Host "`nCreating data directories..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "data/recordings" | Out-Null
New-Item -ItemType Directory -Force -Path "data/meetings" | Out-Null
New-Item -ItemType Directory -Force -Path "data/exports" | Out-Null
Write-Host "✓ Data directories created" -ForegroundColor Green

# Copy environment file
if (!(Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "✓ Created .env file" -ForegroundColor Green
}

Write-Host "`n✓ Setup complete!" -ForegroundColor Green
Write-Host "`nNext steps:" -ForegroundColor Cyan
Write-Host "1. Make sure Ollama is running: ollama serve" -ForegroundColor White
Write-Host "2. Pull an Ollama model: ollama pull llama3" -ForegroundColor White
Write-Host "3. Start the app: npm run dev" -ForegroundColor White
Write-Host "`nFor more information, see README.md" -ForegroundColor White
