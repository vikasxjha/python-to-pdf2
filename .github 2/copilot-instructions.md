# Copilot Instructions for Python-to-PDF Converter

## 🎯 Project Overview
This project is a **web application** that accepts **Python code as input** and converts it into a **professionally formatted, downloadable PDF file**.

## 📋 General Guidelines

### Code Quality Standards
- **Always** write modular, clean, and production-ready code
- Follow **SOLID principles** and **DRY** (Don't Repeat Yourself)
- Include comprehensive error handling and input validation
- Write self-documenting code with clear variable/function names
- Add docstrings for all functions and classes
- Include type hints for all function parameters and return values

### Technology Stack
- **Backend**: FastAPI (Python 3.11+)
- **Frontend**: React with TypeScript or vanilla HTML/CSS/JS
- **PDF Generation**: ReportLab or FPDF with syntax highlighting
- **Styling**: TailwindCSS for modern, responsive design
- **Testing**: pytest for backend, Jest for frontend
- **Containerization**: Docker for consistent deployment

## 🔒 Security Requirements
- **NEVER execute user-submitted Python code directly**
- Sanitize all user inputs before processing
- Implement rate limiting to prevent abuse
- Use CORS properly configured for production
- Validate file sizes and content types
- Implement proper authentication if storing user data

## 🏗️ Architecture Guidelines

### Backend Structure
```
backend/
├── app/
│   ├── main.py           # FastAPI application
│   ├── api/
│   │   ├── endpoints/
│   │   │   └── pdf.py    # PDF generation endpoints
│   │   └── dependencies.py
│   ├── core/
│   │   ├── config.py     # Configuration settings
│   │   └── security.py   # Security utilities
│   ├── services/
│   │   ├── pdf_generator.py  # PDF generation logic
│   │   └── code_formatter.py # Code formatting/highlighting
│   └── models/
│       └── schemas.py    # Pydantic models
├── tests/
├── requirements.txt
└── Dockerfile
```

### Frontend Structure
```
frontend/
├── src/
│   ├── components/
│   │   ├── CodeEditor.tsx
│   │   ├── DownloadButton.tsx
│   │   └── PreviewPane.tsx
│   ├── services/
│   │   └── api.ts        # API communication
│   ├── styles/
│   └── App.tsx
├── public/
├── package.json
└── Dockerfile
```

## 💻 Development Best Practices

### Python Backend
- Use **Pydantic** for data validation
- Implement proper logging with `structlog` or Python's `logging`
- Use **async/await** for all I/O operations
- Create reusable utility functions
- Use environment variables for configuration

### Frontend
- Create reusable React components
- Use React hooks effectively
- Implement proper error boundaries
- Add loading states and error messages
- Ensure accessibility (WCAG 2.1 AA compliance)

### PDF Generation
- Use syntax highlighting (e.g., Pygments)
- Include proper margins and page breaks
- Add headers with filename and timestamp
- Support different paper sizes (A4, Letter)
- Include line numbers for code

## 🧪 Testing Requirements
- Minimum 80% code coverage
- Unit tests for all business logic
- Integration tests for API endpoints
- E2E tests for critical user flows
- Performance tests for PDF generation

## 📦 Deployment Recommendations
- Use **Docker** containers for both frontend and backend
- Deploy on **AWS ECS**, **Google Cloud Run**, or **Azure Container Instances**
- Use **GitHub Actions** for CI/CD
- Implement health checks and monitoring
- Use CDN for static assets
- Consider serverless options for cost optimization

## 📝 Documentation Standards
- Include README with setup instructions
- API documentation with OpenAPI/Swagger
- Comment complex logic
- Maintain a CHANGELOG
- Document environment variables

## 🎨 UI/UX Guidelines
- Clean, minimalistic design
- Dark/Light mode support
- Responsive design (mobile-first)
- Clear call-to-action buttons
- Instant feedback on user actions
- Smooth animations and transitions

## ⚡ Performance Targets
- PDF generation under 2 seconds for typical code files
- Frontend bundle size under 200KB (gzipped)
- API response time under 100ms (excluding PDF generation)
- Support concurrent users (at least 100)

## 🔄 Version Control
- Use **conventional commits** for clear history
- Create feature branches from `develop`
- Squash commits before merging to main
- Tag releases with semantic versioning