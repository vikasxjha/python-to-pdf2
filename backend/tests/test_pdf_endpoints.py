"""
Tests for PDF generation endpoints.
"""

import pytest
import json
from fastapi.testclient import TestClient


class TestPDFGenerationEndpoint:
    """Test cases for the PDF generation endpoint."""
    
    def test_generate_pdf_success(self, client: TestClient, sample_python_code: str):
        """Test successful PDF generation."""
        payload = {
            "code": sample_python_code,
            "filename": "test_code",
            "font_size": 10,
            "include_line_numbers": True
        }
        
        response = client.post("/api/v1/generate-pdf", json=payload)
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/pdf"
        assert "Content-Disposition" in response.headers
        assert "attachment" in response.headers["Content-Disposition"]
        assert "X-Request-ID" in response.headers
        assert "X-PDF-Size" in response.headers
        assert "X-Line-Count" in response.headers
        assert "X-Syntax-Valid" in response.headers
        
        # Check that we got PDF content
        content = response.content
        assert len(content) > 0
        assert content.startswith(b"%PDF")  # PDF magic number
    
    def test_generate_pdf_minimal_payload(self, client: TestClient):
        """Test PDF generation with minimal payload."""
        payload = {
            "code": "print('Hello, World!')"
        }
        
        response = client.post("/api/v1/generate-pdf", json=payload)
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/pdf"
    
    def test_generate_pdf_custom_settings(self, client: TestClient, sample_python_code: str):
        """Test PDF generation with custom settings."""
        payload = {
            "code": sample_python_code,
            "filename": "custom_test",
            "font_size": 12,
            "include_line_numbers": False
        }
        
        response = client.post("/api/v1/generate-pdf", json=payload)
        
        assert response.status_code == 200
        assert "custom_test" in response.headers["Content-Disposition"]
    
    def test_generate_pdf_empty_code(self, client: TestClient):
        """Test PDF generation with empty code."""
        payload = {
            "code": ""
        }
        
        response = client.post("/api/v1/generate-pdf", json=payload)
        
        assert response.status_code == 422  # Validation error
    
    def test_generate_pdf_whitespace_only(self, client: TestClient):
        """Test PDF generation with whitespace-only code."""
        payload = {
            "code": "   \n\t\n   "
        }
        
        response = client.post("/api/v1/generate-pdf", json=payload)
        
        assert response.status_code == 422  # Validation error
    
    def test_generate_pdf_invalid_syntax(self, client: TestClient, invalid_python_code: str):
        """Test PDF generation with invalid Python syntax."""
        payload = {
            "code": invalid_python_code,
            "filename": "invalid_test"
        }
        
        response = client.post("/api/v1/generate-pdf", json=payload)
        
        # Should still generate PDF but with syntax warning
        assert response.status_code == 200
        assert response.headers["X-Syntax-Valid"] == "false"
    
    def test_generate_pdf_large_code(self, client: TestClient, large_python_code: str):
        """Test PDF generation with large code input."""
        payload = {
            "code": large_python_code[:1000000],  # Limit to 1MB for test
            "filename": "large_test"
        }
        
        response = client.post("/api/v1/generate-pdf", json=payload)
        
        assert response.status_code == 200
        
        # Check that PDF size is reasonable
        pdf_size = int(response.headers["X-PDF-Size"])
        assert pdf_size > 1000  # Should be substantial
    
    def test_generate_pdf_oversized_code(self, client: TestClient):
        """Test PDF generation with oversized code input."""
        # Create code that exceeds the limit
        oversized_code = "print('x')\n" * 1000000  # Very large code
        
        payload = {
            "code": oversized_code
        }
        
        response = client.post("/api/v1/generate-pdf", json=payload)
        
        assert response.status_code == 400  # Bad request due to size limit
        data = response.json()
        assert data["success"] == False
        assert "input_too_large" in data["error"]
    
    def test_generate_pdf_invalid_font_size(self, client: TestClient):
        """Test PDF generation with invalid font size."""
        payload = {
            "code": "print('test')",
            "font_size": 50  # Too large
        }
        
        response = client.post("/api/v1/generate-pdf", json=payload)
        
        assert response.status_code == 422  # Validation error
    
    def test_generate_pdf_unsafe_filename(self, client: TestClient):
        """Test PDF generation with unsafe filename characters."""
        payload = {
            "code": "print('test')",
            "filename": "test<>:\"/\\|?*file"
        }
        
        response = client.post("/api/v1/generate-pdf", json=payload)
        
        assert response.status_code == 200
        # Filename should be sanitized in the response
        content_disp = response.headers["Content-Disposition"]
        assert "<" not in content_disp
        assert ">" not in content_disp
        assert ":" not in content_disp
    
    def test_generate_pdf_missing_code_field(self, client: TestClient):
        """Test PDF generation without required code field."""
        payload = {
            "filename": "test"
        }
        
        response = client.post("/api/v1/generate-pdf", json=payload)
        
        assert response.status_code == 422  # Validation error
    
    def test_generate_pdf_invalid_json(self, client: TestClient):
        """Test PDF generation with invalid JSON."""
        response = client.post(
            "/api/v1/generate-pdf",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 422  # Validation error


class TestPDFServiceHealth:
    """Test cases for the PDF service health endpoint."""
    
    def test_pdf_service_health_success(self, client: TestClient):
        """Test PDF service health check."""
        response = client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == "healthy"
        assert data["service"] == "pdf-generator"
        assert data["test_result"] == "passed"
        assert "capabilities" in data
        
        capabilities = data["capabilities"]
        assert capabilities["syntax_validation"] == True
        assert capabilities["line_numbers"] == True
        assert capabilities["custom_fonts"] == True
        assert capabilities["multi_page"] == True