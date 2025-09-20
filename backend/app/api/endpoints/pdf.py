"""
PDF generation API endpoints.
"""

from fastapi import APIRouter, Request, HTTPException, Depends
from fastapi.responses import Response
from slowapi import Limiter
from slowapi.util import get_remote_address
import structlog

from app.models.schemas import CodeInput, PDFResponse, ErrorResponse
from app.services.pdf_generator import PDFGeneratorService
from app.core.security import generate_safe_filename, validate_input_size
from app.api.dependencies import get_request_id, get_settings
from app.core.config import settings

logger = structlog.get_logger()

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)

# Initialize PDF generator service
pdf_service = PDFGeneratorService()


@router.post(
    "/generate-pdf",
    response_model=PDFResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Bad Request"},
        422: {"model": ErrorResponse, "description": "Validation Error"},
        429: {"model": ErrorResponse, "description": "Rate Limit Exceeded"},
        500: {"model": ErrorResponse, "description": "Internal Server Error"},
    },
    summary="Generate PDF from Python code",
    description="""
    Convert Python code into a professionally formatted PDF file.
    
    Features:
    - Syntax highlighting and validation
    - Optional line numbers
    - Customizable font size
    - Professional formatting with headers and footers
    
    Security:
    - Input validation and sanitization
    - Size limits enforced
    - Rate limiting applied
    - No code execution
    """,
)
@limiter.limit(settings.RATE_LIMIT_REQUESTS)
async def generate_pdf(
    request: Request,
    code_input: CodeInput,
    request_id: str = Depends(get_request_id),
    app_settings = Depends(get_settings),
) -> Response:
    """
    Generate a PDF from Python code.
    
    Args:
        request: FastAPI request object
        code_input: Code input with validation
        request_id: Unique request identifier
        app_settings: Application settings
        
    Returns:
        PDF file as binary response
        
    Raises:
        HTTPException: For various error conditions
    """
    try:
        logger.info(
            "PDF generation request received",
            request_id=request_id,
            filename=code_input.filename,
            code_length=len(code_input.code),
            font_size=code_input.font_size,
            include_line_numbers=code_input.include_line_numbers,
            client_ip=get_remote_address(request),
        )
        
        # Validate input size
        try:
            validate_input_size(code_input.code, app_settings.MAX_CODE_SIZE_MB)
        except ValueError as e:
            logger.warning(
                "Input size validation failed",
                request_id=request_id,
                error=str(e)
            )
            raise HTTPException(
                status_code=400,
                detail={
                    "success": False,
                    "error": "input_too_large",
                    "message": str(e),
                    "request_id": request_id
                }
            )
        
        # Generate PDF
        result = pdf_service.generate_pdf(
            code=code_input.code,
            filename=code_input.filename or "python_code",
            font_size=code_input.font_size or app_settings.PDF_FONT_SIZE,
            include_line_numbers=code_input.include_line_numbers,
            page_size="letter"  # Could be made configurable
        )
        
        if not result["success"]:
            logger.error(
                "PDF generation failed",
                request_id=request_id,
                error=result.get("error"),
            )
            raise HTTPException(
                status_code=500,
                detail={
                    "success": False,
                    "error": "pdf_generation_failed",
                    "message": f"Failed to generate PDF: {result.get('error', 'Unknown error')}",
                    "request_id": request_id
                }
            )
        
        # Generate safe filename
        safe_filename = generate_safe_filename(
            code_input.filename or "python_code",
            request_id
        )
        
        logger.info(
            "PDF generated successfully",
            request_id=request_id,
            filename=safe_filename,
            size_bytes=result["size_bytes"],
            line_count=result["line_count"],
            syntax_valid=result["syntax_valid"],
        )
        
        # Return PDF as binary response
        return Response(
            content=result["pdf_data"],
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{safe_filename}"',
                "Content-Length": str(result["size_bytes"]),
                "X-Request-ID": request_id,
                "X-PDF-Size": str(result["size_bytes"]),
                "X-Line-Count": str(result["line_count"]),
                "X-Syntax-Valid": str(result["syntax_valid"]).lower(),
            }
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(
            "Unexpected error in PDF generation endpoint",
            request_id=request_id,
            error=str(e),
            exc_info=True,
        )
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "error": "internal_error",
                "message": "An unexpected error occurred during PDF generation",
                "request_id": request_id
            }
        )


@router.get(
    "/health",
    response_model=dict,
    summary="PDF service health check",
    description="Check if the PDF generation service is operational",
)
async def pdf_service_health() -> dict:
    """
    Health check for PDF generation service.
    
    Returns:
        Service health status
    """
    try:
        # Test basic PDF generation functionality
        test_code = "print('Hello, World!')"
        result = pdf_service.generate_pdf(
            code=test_code,
            filename="health_check",
            font_size=10,
            include_line_numbers=False
        )
        
        if result["success"]:
            return {
                "status": "healthy",
                "service": "pdf-generator",
                "test_result": "passed",
                "capabilities": {
                    "syntax_validation": True,
                    "line_numbers": True,
                    "custom_fonts": True,
                    "multi_page": True
                }
            }
        else:
            return {
                "status": "unhealthy",
                "service": "pdf-generator",
                "test_result": "failed",
                "error": result.get("error", "Unknown error")
            }
            
    except Exception as e:
        logger.error("PDF service health check failed", error=str(e))
        return {
            "status": "unhealthy",
            "service": "pdf-generator",
            "test_result": "failed",
            "error": str(e)
        }