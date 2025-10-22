# Deployment Script for Sarkaar Saathi
# Supports multiple deployment targets

param(
    [Parameter(Mandatory=$false)]
    [ValidateSet('local', 'docker', 'cloud', 'vercel', 'render')]
    [string]$Target = 'docker',
    
    [Parameter(Mandatory=$false)]
    [switch]$Production
)

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Sarkaar Saathi Deployment" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host "Target: $Target" -ForegroundColor Yellow
Write-Host "Mode: $(if($Production){'Production'}else{'Development'})" -ForegroundColor Yellow
Write-Host ""

function Deploy-Local {
    Write-Host "Deploying locally..." -ForegroundColor Yellow
    
    # Check if .env exists
    if (!(Test-Path .env)) {
        Write-Host "Creating .env from .env.example..." -ForegroundColor Yellow
        Copy-Item .env.example .env
        Write-Host "⚠️  Please edit .env file with your configuration" -ForegroundColor Yellow
    }
    
    # Start MongoDB
    Write-Host "Starting MongoDB..." -ForegroundColor Yellow
    Start-Process mongod -WindowStyle Hidden
    Start-Sleep -Seconds 5
    
    # Seed database
    Write-Host "Seeding database..." -ForegroundColor Yellow
    .\scripts\seed_db.ps1
    
    # Start backend
    Write-Host "Starting backend..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend; uvicorn app.main:app --reload"
    
    # Start frontend
    Write-Host "Starting frontend..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd frontend; yarn dev"
    
    Start-Sleep -Seconds 10
    
    Write-Host "`n✅ Local deployment complete!" -ForegroundColor Green
    Write-Host "Frontend: http://localhost:5173" -ForegroundColor Cyan
    Write-Host "Backend: http://localhost:8000" -ForegroundColor Cyan
    Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
}

function Deploy-Docker {
    Write-Host "Deploying with Docker..." -ForegroundColor Yellow
    
    # Check if Docker is running
    try {
        docker ps | Out-Null
    } catch {
        Write-Host "ERROR: Docker is not running" -ForegroundColor Red
        Write-Host "Please start Docker Desktop" -ForegroundColor Yellow
        exit 1
    }
    
    # Create .env if not exists
    if (!(Test-Path .env)) {
        Copy-Item .env.example .env
    }
    
    # Build and start containers
    if ($Production) {
        Write-Host "Building production containers..." -ForegroundColor Yellow
        docker-compose -f docker-compose.yml build --no-cache
        docker-compose -f docker-compose.yml up -d
    } else {
        Write-Host "Building development containers..." -ForegroundColor Yellow
        docker-compose -f docker-compose.yml -f docker-compose.dev.yml build
        docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d
    }
    
    # Wait for services
    Write-Host "Waiting for services to start..." -ForegroundColor Yellow
    Start-Sleep -Seconds 15
    
    # Seed database
    Write-Host "Seeding database..." -ForegroundColor Yellow
    .\scripts\seed_db.ps1
    
    # Check status
    docker-compose ps
    
    Write-Host "`n✅ Docker deployment complete!" -ForegroundColor Green
    Write-Host "Frontend: http://localhost:5173" -ForegroundColor Cyan
    Write-Host "Backend: http://localhost:8000" -ForegroundColor Cyan
    Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
    Write-Host "`nTo view logs: docker-compose logs -f" -ForegroundColor Yellow
    Write-Host "To stop: docker-compose down" -ForegroundColor Yellow
}

function Deploy-Cloud {
    Write-Host "Cloud deployment guide..." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "AWS Deployment Steps:" -ForegroundColor Cyan
    Write-Host "1. Create EC2 instance (t2.medium or larger)"
    Write-Host "2. Install Docker and Docker Compose"
    Write-Host "3. Clone repository: git clone <repo-url>"
    Write-Host "4. Configure .env file with production settings"
    Write-Host "5. Run: docker-compose up -d"
    Write-Host "6. Configure security groups (ports 80, 443, 8000)"
    Write-Host "7. Setup SSL certificate (Let's Encrypt)"
    Write-Host ""
    Write-Host "Azure Deployment Steps:" -ForegroundColor Cyan
    Write-Host "1. Create Azure Container Instances or App Service"
    Write-Host "2. Setup Azure Database for MongoDB"
    Write-Host "3. Configure environment variables"
    Write-Host "4. Deploy using Azure CLI or Portal"
    Write-Host ""
    Write-Host "For detailed instructions, see: docs/DEPLOYMENT.md" -ForegroundColor Yellow
}

function Deploy-Vercel {
    Write-Host "Deploying frontend to Vercel..." -ForegroundColor Yellow
    
    # Check if Vercel CLI is installed
    if (!(Get-Command vercel -ErrorAction SilentlyContinue)) {
        Write-Host "Installing Vercel CLI..." -ForegroundColor Yellow
        npm install -g vercel
    }
    
    Set-Location frontend
    
    # Build frontend
    Write-Host "Building frontend..." -ForegroundColor Yellow
    yarn build
    
    # Deploy to Vercel
    if ($Production) {
        Write-Host "Deploying to production..." -ForegroundColor Yellow
        vercel --prod
    } else {
        Write-Host "Deploying to preview..." -ForegroundColor Yellow
        vercel
    }
    
    Set-Location ..
    
    Write-Host "`n✅ Vercel deployment complete!" -ForegroundColor Green
    Write-Host "⚠️  Don't forget to deploy backend separately!" -ForegroundColor Yellow
}

function Deploy-Render {
    Write-Host "Render deployment guide..." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Backend Deployment:" -ForegroundColor Cyan
    Write-Host "1. Connect GitHub repository to Render"
    Write-Host "2. Create new Web Service"
    Write-Host "3. Build Command: pip install -r backend/requirements.txt"
    Write-Host "4. Start Command: cd backend && uvicorn app.main:app --host 0.0.0.0"
    Write-Host "5. Add environment variables from .env"
    Write-Host ""
    Write-Host "Frontend Deployment:" -ForegroundColor Cyan
    Write-Host "1. Create new Static Site"
    Write-Host "2. Build Command: cd frontend && yarn install && yarn build"
    Write-Host "3. Publish Directory: frontend/dist"
    Write-Host "4. Add VITE_API_URL environment variable"
    Write-Host ""
    Write-Host "MongoDB:" -ForegroundColor Cyan
    Write-Host "1. Use MongoDB Atlas (free tier available)"
    Write-Host "2. Update MONGO_URI in backend environment variables"
}

# Main deployment logic
switch ($Target) {
    'local' { Deploy-Local }
    'docker' { Deploy-Docker }
    'cloud' { Deploy-Cloud }
    'vercel' { Deploy-Vercel }
    'render' { Deploy-Render }
}

Write-Host "`n================================" -ForegroundColor Green
Write-Host "Deployment process completed!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green
