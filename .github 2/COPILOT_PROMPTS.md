# Copilot Prompts for Python-to-PDF Converter

## 🚀 Quick Start Prompts

### Initial Project Setup
```
Create a project structure for a Python-to-PDF converter with FastAPI backend and React frontend, including Docker configuration and GitHub Actions workflow.
```

## 🔧 Backend Development Prompts

### FastAPI Application Setup
```
Generate a FastAPI application with the following:
- CORS middleware configured for development and production
- Rate limiting middleware
- Global exception handler
- Health check endpoint
- Structured logging setup
- Environment-based configuration
```

### PDF Generation Endpoint
```
Create a FastAPI endpoint `/api/v1/generate-pdf` that:
- Accepts Python code as a POST request with JSON body
- Validates input (max 10MB, must be valid UTF-8)
- Generates a PDF with syntax-highlighted Python code
- Returns the PDF as a downloadable file with proper headers
- Includes error handling for invalid inputs
- Adds request ID for tracking
```

### Code Formatter Service
```
Write a Python service class that:
- Takes raw Python code as input
- Validates Python syntax without executing
- Applies syntax highlighting using Pygments
- Formats code with proper indentation
- Returns formatted code ready for PDF generation
```

### PDF Generator Service
```
Create a PDF generator service using ReportLab that:
- Adds a header with title "Python Code Export" and timestamp
- Includes syntax-highlighted code with line numbers
- Supports page breaks for long code
- Adds footer with page numbers
- Allows custom paper size (A4/Letter)
- Includes metadata (creation date, author)
```

### Input Validation
```
Implement Pydantic models for:
- Code submission request (code, title, options)
- PDF generation options (paper_size, font_size, line_numbers)
- API responses with proper status codes
- Error responses with detailed messages
```

## 🎨 Frontend Development Prompts

### React Application Setup
```
Create a React TypeScript application with:
- TailwindCSS for styling
- React Query for API state management
- React Hook Form for form handling
- Monaco Editor or CodeMirror for code input
- Toast notifications for user feedback
```

### Code Editor Component
```
Build a React component with a code editor that:
- Uses Monaco Editor with Python syntax highlighting
- Has a minimum height of 400px
- Includes line numbers and syntax validation
- Supports copy/paste and undo/redo
- Shows character/line count
- Has a clear button
```

### PDF Download Component
```
Create a React component that:
- Has a "Generate PDF" button with loading state
- Sends code to the backend API
- Handles the PDF blob response
- Triggers automatic download with filename "python_code_[timestamp].pdf"
- Shows success/error messages
- Disables when editor is empty
```

### Main Application Layout
```
Design a responsive layout with:
- Header with app title and dark mode toggle
- Main area with code editor (left) and preview pane (right)
- Footer with GitHub link and version info
- Mobile-responsive design that stacks vertically
- Loading overlay during PDF generation
```

### API Service Layer
```
Write a TypeScript API service that:
- Uses Axios or Fetch API
- Handles authentication if needed
- Includes request/response interceptors
- Manages API base URL from environment
- Handles blob responses for PDF downloads
- Includes proper error handling and retry logic
```

## 🧪 Testing Prompts

### Backend Unit Tests
```
Write pytest tests for:
- PDF generation with valid Python code
- Input validation (empty code, oversized input)
- Syntax highlighting functionality
- API endpoint responses and status codes
- Error handling scenarios
```

### Frontend Unit Tests
```
Create Jest/React Testing Library tests for:
- Code editor component rendering
- Button click triggers API call
- Loading states display correctly
- Error messages appear on failure
- PDF download triggers on success
```

### Integration Tests
```
Write integration tests that:
- Submit code through the API and verify PDF generation
- Test rate limiting functionality
- Verify CORS headers
- Check health endpoint
- Test concurrent requests
```

## 🐳 Docker & Deployment Prompts

### Docker Configuration
```
Create multi-stage Dockerfiles for:
- FastAPI backend with Python 3.11-slim
- React frontend with nginx
- Docker Compose for local development
- Environment variable configuration
- Volume mounts for development
```

### GitHub Actions Workflow
```
Set up GitHub Actions workflows for:
- Running tests on pull requests
- Building and pushing Docker images
- Deploying to staging on develop branch
- Deploying to production on main branch
- Security scanning with Trivy
```

### Kubernetes Deployment
```
Generate Kubernetes manifests for:
- Backend deployment with 3 replicas
- Frontend deployment with 2 replicas
- Services for both components
- Ingress configuration
- ConfigMaps for environment variables
- Horizontal Pod Autoscaler
```

## 🔒 Security Prompts

### Input Sanitization
```
Implement security measures to:
- Prevent code injection attacks
- Validate and sanitize all user inputs
- Implement rate limiting per IP
- Add CAPTCHA for public deployment
- Log suspicious activities
```

### Authentication System
```
Add optional authentication with:
- JWT token-based auth
- User registration and login
- Password reset functionality
- Session management
- Role-based access control
```

## 📊 Monitoring & Logging Prompts

### Observability Setup
```
Implement monitoring with:
- Prometheus metrics for API performance
- Structured logging with correlation IDs
- Error tracking with Sentry
- Health check endpoints
- Performance metrics dashboard
```

## 🎯 Advanced Features Prompts

### Multiple File Support
```
Extend the application to:
- Accept multiple Python files
- Generate a single PDF with all files
- Add table of contents
- Include file separators
- Support .py file uploads
```

### Code Analysis
```
Add features to:
- Display code complexity metrics
- Show import dependencies
- Count lines of code, comments, docstrings
- Identify potential issues with pylint
- Generate documentation from docstrings
```

### Export Options
```
Implement additional export formats:
- HTML with syntax highlighting
- Markdown with code blocks
- Plain text with formatting
- ZIP archive with all formats
- Email PDF directly
```

## 🚀 Performance Optimization Prompts

### Caching Implementation
```
Add Redis caching for:
- Recently generated PDFs
- Syntax highlighting results
- Rate limiting counters
- Session storage
- API response caching
```

### Async Processing
```
Implement background job processing with:
- Celery for long-running PDF generation
- WebSocket for real-time progress updates
- Job queue with priority levels
- Result storage in S3/Cloud Storage
```

## 📱 Mobile App Prompts

### React Native Version
```
Create a React Native app that:
- Allows code input on mobile
- Generates PDFs using the same API
- Supports share functionality
- Works offline with cached results
- Syncs when online
```

## 💡 Tips for Using These Prompts

1. **Start with the basics** - Use the setup prompts first
2. **Iterate and refine** - Modify prompts based on your needs
3. **Combine prompts** - Mix multiple prompts for complex features
4. **Add context** - Provide your specific requirements
5. **Test incrementally** - Build and test features one at a time

## 📚 Example Combined Prompt

```
Using FastAPI and React, create a complete Python-to-PDF converter with:
1. A backend endpoint that accepts Python code and returns a PDF
2. A frontend with Monaco Editor for code input
3. Syntax highlighting in the PDF using Pygments
4. Docker setup for both services
5. Basic error handling and validation
6. GitHub Actions for CI/CD
Make it production-ready with proper security and performance considerations.
```