# Python-to-PDF Converter

A modern web application that converts Python code into professionally formatted, downloadable PDF files with syntax highlighting.

## 🚀 Features

- **Monaco Editor**: Professional code editor with syntax highlighting
- **PDF Generation**: High-quality PDFs with syntax highlighting and line numbers
- **Responsive Design**: Works on desktop and mobile with TailwindCSS
- **Fast & Secure**: Sub-2-second generation, no code execution
- **Production Ready**: Docker deployment, comprehensive testing, CI/CD pipeline
- **Developer Friendly**: FastAPI backend with auto-generated docs

## 🏗️ Architecture

- **Backend**: FastAPI (Python 3.11+) with ReportLab for PDF generation
- **Frontend**: Vanilla JavaScript with Monaco Editor and TailwindCSS
- **PDF Generation**: ReportLab with Pygments syntax highlighting
- **Testing**: pytest with 80%+ coverage, comprehensive test suite
- **CI/CD**: GitHub Actions with automated testing and Docker builds
- **Containerization**: Multi-stage Docker builds for production optimization

## 📦 Quick Start

### One-Command Setup (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd python-to-pdf-converter

# Run the quick start script
./start.sh
```

The script will:
- Check Docker installation
- Build and start all services
- Verify health checks
- Display access URLs

### Manual Docker Setup

```bash
# Build and run with Docker Compose
docker-compose up --build

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Development Setup

#### Backend Development

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Development

```bash
cd frontend

# Serve with a simple HTTP server
python -m http.server 3000

# Or use any static file server
npx serve . -p 3000
```

## 🧪 Testing

### Backend Tests (Comprehensive Suite)

```bash
cd backend

# Run all tests with coverage
pytest --cov=app --cov-report=html tests/

# Run specific test categories
pytest tests/test_pdf_endpoints.py -v
pytest tests/test_pdf_generator.py -v
pytest tests/test_security.py -v

# Code quality checks
black --check app tests
flake8 app
mypy app
bandit -r app
```

### Integration Tests

```bash
# Full integration test with Docker
docker-compose up -d
curl -X POST http://localhost:8000/api/v1/generate-pdf \
  -H "Content-Type: application/json" \
  -d '{"code": "print(\"Hello, World!\")", "filename": "test"}' \
  --output test.pdf
```

## 📝 API Documentation

### Interactive Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

#### `POST /api/v1/generate-pdf`
Convert Python code to PDF

**Request Body:**
```json
{
  "code": "print('Hello, World!')",
  "filename": "my_script",
  "font_size": 10,
  "include_line_numbers": true
}
```

**Response:** PDF file download

#### `GET /health`
Application health check

#### `GET /api/v1/health`
PDF service health check

## 🔒 Security Features

- **Input Validation**: Pydantic models with strict validation
- **Rate Limiting**: Configurable request limits per IP
- **Size Limits**: Configurable maximum code size (default 10MB)
- **No Code Execution**: Only parsing and formatting
- **Filename Sanitization**: Safe filename generation
- **CORS Configuration**: Properly configured for production
- **Security Headers**: Standard security headers applied
- **Dependency Scanning**: Automated vulnerability checks

## 🚀 Deployment

### Docker Production

```bash
# Build production images
docker build -t pdfgen-backend ./backend
docker build -t pdfgen-frontend ./frontend

# Run in production mode
docker run -d -p 8000:8000 --env-file .env pdfgen-backend
docker run -d -p 3000:3000 pdfgen-frontend
```

### Cloud Deployment

The application is ready for deployment on:
- **AWS ECS/Fargate**: Use provided Docker images
- **Google Cloud Run**: Serverless container deployment
- **Azure Container Instances**: Quick container deployment
- **Kubernetes**: Helm charts can be created from Docker compose
- **Railway/Render**: Simple platform deployment

### Environment Variables

```bash
# Backend (.env)
ENVIRONMENT=production
CORS_ORIGINS=["https://yourdomain.com"]
ALLOWED_HOSTS=["yourdomain.com"]
RATE_LIMIT_REQUESTS=1000/hour
MAX_CODE_SIZE_MB=10
SECRET_KEY=your-production-secret-key
```

## 🔧 Development

### Project Structure

```
.
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Configuration and security
│   │   ├── models/         # Pydantic models
│   │   └── services/       # Business logic
│   ├── tests/              # Comprehensive test suite
│   ├── Dockerfile          # Production-ready container
│   └── requirements.txt    # Python dependencies
├── frontend/               # Frontend application
│   ├── index.html         # Main interface
│   ├── app.js             # Application logic
│   └── Dockerfile         # Static file server
├── .github/workflows/     # CI/CD pipelines
├── docker-compose.yml     # Development environment
└── start.sh              # Quick start script
```

### Code Quality

- **Black**: Code formatting
- **Flake8**: Linting
- **MyPy**: Type checking
- **Bandit**: Security analysis
- **Safety**: Dependency vulnerability scanning
- **pytest**: Testing with 80%+ coverage requirement

### CI/CD Pipeline

GitHub Actions workflow includes:
- Automated testing on push/PR
- Code quality checks
- Security scanning with Trivy
- Docker image building
- Integration testing
- Automated deployment on main branch

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`pytest --cov=app tests/`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

### Development Guidelines

- Follow the existing code style (Black formatting)
- Add tests for new features (maintain 80%+ coverage)
- Update documentation for API changes
- Use conventional commits for clear history
- Ensure all CI checks pass

## 🆘 Troubleshooting

### Common Issues

1. **Port conflicts**: Change ports in docker-compose.yml
2. **Permission issues**: Ensure Docker has proper permissions
3. **Memory issues**: Increase Docker memory allocation
4. **CORS errors**: Check CORS_ORIGINS in backend .env

### Logs and Debugging

```bash
# View application logs
docker-compose logs -f

# View specific service logs
docker-compose logs backend
docker-compose logs frontend

# Debug backend container
docker-compose exec backend bash

# Check service status
docker-compose ps
```

## 📄 License

MIT License - see LICENSE file for details.

## 🙏 Acknowledgments

- **FastAPI** for the excellent Python web framework
- **ReportLab** for PDF generation capabilities
- **Monaco Editor** for the professional code editing experience
- **TailwindCSS** for rapid UI development
- **Pygments** for syntax highlighting