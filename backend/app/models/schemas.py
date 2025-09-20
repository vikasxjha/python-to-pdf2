"""
Pydantic models for request/response schemas.
"""

from typing import Optional
from pydantic import BaseModel, Field, validator


class CodeInput(BaseModel):
    """Schema for Python code input."""
    
    code: str = Field(
        ...,
        description="Python code to convert to PDF",
        min_length=1,
        max_length=1_000_000  # 1MB limit for code
    )
    
    filename: Optional[str] = Field(
        default="python_code",
        description="Optional filename for the PDF",
        max_length=100
    )
    
    font_size: Optional[int] = Field(
        default=10,
        description="Font size for the code in PDF",
        ge=8,
        le=16
    )
    
    include_line_numbers: Optional[bool] = Field(
        default=True,
        description="Whether to include line numbers in the PDF"
    )
    
    @validator('code')
    def validate_code_content(cls, v):
        """Validate that code is valid UTF-8 and not empty."""
        if not v.strip():
            raise ValueError("Code cannot be empty")
        
        try:
            v.encode('utf-8')
        except UnicodeEncodeError:
            raise ValueError("Code must be valid UTF-8")
        
        return v
    
    @validator('filename')
    def validate_filename(cls, v):
        """Validate filename contains only safe characters."""
        if v is None:
            return v
        
        # Remove file extension if present
        if v.endswith('.pdf'):
            v = v[:-4]
        
        # Replace unsafe characters
        unsafe_chars = '<>:"/\\|?*'
        for char in unsafe_chars:
            v = v.replace(char, '_')
        
        return v


class PDFResponse(BaseModel):
    """Schema for PDF generation response."""
    
    success: bool = Field(..., description="Whether PDF generation was successful")
    message: str = Field(..., description="Response message")
    request_id: str = Field(..., description="Unique request identifier")
    filename: Optional[str] = Field(None, description="Generated filename")
    size_bytes: Optional[int] = Field(None, description="Size of generated PDF in bytes")


class ErrorResponse(BaseModel):
    """Schema for error responses."""
    
    success: bool = Field(default=False, description="Always false for errors")
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Human-readable error message")
    request_id: str = Field(..., description="Unique request identifier")
    details: Optional[str] = Field(None, description="Additional error details")


class HealthResponse(BaseModel):
    """Schema for health check response."""
    
    status: str = Field(..., description="Health status")
    service: str = Field(..., description="Service name")
    version: str = Field(..., description="Service version")
    environment: str = Field(..., description="Environment name")