# Sarkaar Saathi - Windows Setup Script
# Run as Administrator

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Sarkaar Saathi Setup" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "ERROR: Please run as Administrator" -ForegroundColor Red
    exit 1
}

# Install Chocolatey if not installed
if (!(Get-Command choco -ErrorAction SilentlyContinue)) {
    Write-Host "Installing Chocolatey..." -ForegroundColor Yellow
    Set-ExecutionPolicy Bypass -Scope Process -Force
    [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
    iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
}

# Install dependencies
Write-Host "`nInstalling dependencies..." -ForegroundColor Yellow

choco install nodejs-lts -y
choco install python311 -y
choco install git -y
choco install docker-desktop -y
choco install mongodb -y

# Verify installations
Write-Host "`nVerifying installations..." -ForegroundColor Yellow
node --version
python --version
git --version
docker --version
mongod --version

# Install global npm packages
Write-Host "`nInstalling global npm packages..." -ForegroundColor Yellow
npm install -g yarn

# Setup project
Write-Host "`nSetting up project..." -ForegroundColor Yellow

# Backend
Write-Host "Setting up backend..." -ForegroundColor Yellow
Set-Location backend
python -m pip install --upgrade pip
pip install -r requirements.txt
Set-Location ..

# Frontend
Write-Host "Setting up frontend..." -ForegroundColor Yellow
Set-Location frontend
yarn install
Set-Location ..

# Create .env file
if (!(Test-Path .env)) {
    Write-Host "Creating .env file..." -ForegroundColor Yellow
    Copy-Item .env.example .env
}

Write-Host "`n================================" -ForegroundColor Green
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green
Write-Host "`nNext steps:" -ForegroundColor Cyan
Write-Host "1. Edit .env file with your configuration"
Write-Host "2. Run: .\scripts\seed_db.ps1"
Write-Host "3. Run: docker-compose up"
