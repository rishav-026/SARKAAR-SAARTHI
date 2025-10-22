Sarkaar Saathi - Government Schemes AI Assistant
A complete RAG (Retrieval-Augmented Generation) based AI product for accessing Indian government schemes with multi-language voice and text support.

🎯 Features
Multi-language Support: Text & voice queries in 10+ Indian languages

RAG Pipeline: Intelligent retrieval from government scheme databases

Voice Interface: Speech-to-text and text-to-speech capabilities

Modern UI: React-based responsive chat interface

Admin Dashboard: Upload PDFs and manage scheme data

Containerized Deployment: Docker-based deployment with local and cloud options

🏗️ Architecture
text
Frontend (React + Vite + Tailwind)
    ↓
Backend (FastAPI)
    ↓
RAG Pipeline → Vector Store (FAISS/Pinecone) → LLM (Ollama/Gemini)
    ↓
MongoDB (User data, Analytics)
📋 Prerequisites
Required Software
Node.js 18.x LTS or higher

Python 3.11 or higher

Git (latest)

Docker Desktop (with WSL2 enabled for Windows)

VS Code with extensions (see below)

VS Code Extensions
Python (ms-python.python)

ESLint (dbaeumer.vscode-eslint)

Prettier (esbenp.prettier-vscode)

Docker (ms-azuretools.vscode-docker)

Remote - Containers (ms-vscode-remote.remote-containers)

GitLens (eamodio.gitlens)

🚀 Quick Start (Windows)
Step 1: Install Dependencies
Open PowerShell as Administrator:

powershell
# Install winget packages
winget install OpenJS.NodeJS.LTS
winget install Python.Python.3.11
winget install Git.Git
winget install Docker.DockerDesktop
winget install MongoDB.Server

# Verify installations
node -v
python --version
git --version
docker --version
Step 2: Clone and Setup
powershell
# Clone repository
git clone https://github.com/yourusername/sarkaar-saathi.git
cd sarkaar-saathi

# Run automated setup
.\scripts\setup.ps1
Step 3: Configure Environment
powershell
# Copy environment template
cp .env.example .env

# Edit .env with your API keys (optional for local development)
notepad .env
Step 4: Start Services
powershell
# Option A: Docker Compose (Recommended)
docker-compose up -d

# Option B: Local Development
.\scripts\run_local.ps1
Step 5: Seed Sample Data
powershell
.\scripts\seed_db.ps1
Step 6: Access Application
Frontend: http://localhost:5173

Backend API: http://localhost:8000

API Docs: http://localhost:8000/docs

MongoDB: localhost:27017

📁 Project Structure
text
sarkaar-saathi/
├── backend/           # FastAPI backend
├── frontend/          # React frontend
├── ingestion/         # Data ingestion scripts
├── infra/            # Docker & infrastructure
├── scripts/          # Automation scripts
└── .github/          # CI/CD workflows
🔧 Development Workflow
Backend Development
powershell
cd backend

# Create virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run tests
pytest tests/ -v
Frontend Development
powershell
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build

# Run tests
npm test
🐳 Docker Deployment
Local Development
powershell
# Build and start all services
docker-compose up --build

# View logs
docker-compose logs -f

# Stop services
docker-compose down
Production Build
powershell
# Build production images
docker-compose -f docker-compose.prod.yml build

# Deploy
docker-compose -f docker-compose.prod.yml up -d
🧪 Testing
Backend Tests
powershell
cd backend
pytest tests/ -v --cov=app --cov-report=html
Frontend Tests
powershell
cd frontend
npm test -- --coverage
End-to-End Demo
powershell
.\scripts\demo_run.ps1
🔑 Configuration Options
Local-First (Offline Development)
text
# .env
VECTOR_STORE=faiss
LLM_PROVIDER=ollama
LLM_MODEL=llama2:7b
MONGO_URI=mongodb://localhost:27017
STT_PROVIDER=whisper_local
Cloud-Ready (Production)
text
# .env
VECTOR_STORE=pinecone
PINECONE_API_KEY=your_key_here
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_key_here
MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net
STT_PROVIDER=google_cloud
📊 API Endpoints
Query Endpoints
POST /api/query - Submit text or voice query

GET /api/schemes/{id} - Get scheme details

GET /api/schemes/search - Search schemes

Admin Endpoints
POST /api/admin/upload-scheme - Upload PDF

POST /api/ingest/pdf - Process and index PDF

GET /api/admin/analytics - View usage analytics

Auth Endpoints
POST /api/auth/register - Register user

POST /api/auth/login - Login user

GET /api/auth/me - Get current user

Health Check
GET /api/health - Service health status

🌍 Supported Languages
Hindi (हिंदी)

English

Tamil (தமிழ்)

Telugu (తెలుగు)

Marathi (मराठी)

Bengali (বাংলা)

Gujarati (ગુજરાતી)

Kannada (ಕನ್ನಡ)

Malayalam (മലയാളം)

Punjabi (ਪੰਜਾਬੀ)

Urdu (اردو)

🔒 Security Considerations
Development
Never commit .env files

Use environment variables for secrets

Enable CORS only for trusted origins

Production
Enable HTTPS/TLS

Implement rate limiting (included)

Use JWT with short expiration

Regular security audits

Input validation and sanitization

MongoDB authentication enabled

📈 Monitoring & Logging
powershell
# View application logs
docker-compose logs -f backend

# MongoDB logs
docker-compose logs -f mongo

# Frontend logs
docker-compose logs -f frontend
🚢 Deployment
Vercel (Frontend)
powershell
cd frontend
npm install -g vercel
vercel --prod
Render (Backend)
Connect GitHub repository

Select backend as root directory

Build command: pip install -r requirements.txt

Start command: uvicorn app.main:app --host 0.0.0.0 --port $PORT

AWS (Full Stack)
See infra/terraform/ for IaC templates.

🐛 Troubleshooting
Docker Issues
powershell
# Reset Docker
docker-compose down -v
docker system prune -a

# Rebuild
docker-compose up --build
MongoDB Connection Issues
powershell
# Check MongoDB status
docker-compose ps mongo

# Reset MongoDB
docker-compose restart mongo
Port Conflicts
powershell
# Check what's using a port
netstat -ano | findstr :8000

# Kill process
taskkill /PID <process_id> /F
📝 License
MIT License - see LICENSE file for details

🤝 Contributing
Fork the repository

Create feature branch (git checkout -b feature/AmazingFeature)

Commit changes (git commit -m 'Add AmazingFeature')

Push to branch (git push origin feature/AmazingFeature)

Open Pull Request

📞 Support
Issues: https://github.com/yourusername/sarkaar-saathi/issues

Discussions: https://github.com/yourusername/sarkaar-saathi/discussions

Email: support@sarkaarsaathi.in

🙏 Acknowledgments
Government of India Open Data Platform

LangChain community

FastAPI framework

React community

Built with ❤️ for Digital India