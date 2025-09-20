"""
Security utilities and helpers.
"""

import hashlib
import hmac
from typing import Optional

from app.core.config import settings


def generate_safe_filename(filename: str, request_id: str) -> str:
    """
    Generate a safe filename for PDF downloads.
    
    Args:
        filename: Base filename from user input
        request_id: Unique request identifier
        
    Returns:
        Safe filename with extension
    """
    # Sanitize filename
    safe_chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"
    sanitized = "".join(c if c in safe_chars else "_" for c in filename)
    
    # Limit length
    if len(sanitized) > 50:
        sanitized = sanitized[:50]
    
    # Add request ID suffix for uniqueness
    short_id = request_id.split("-")[0]  # First part of UUID
    
    return f"{sanitized}_{short_id}.pdf"


def validate_input_size(content: str, max_size_mb: int = None) -> bool:
    """
    Validate that input content doesn't exceed size limits.
    
    Args:
        content: Content to validate
        max_size_mb: Maximum size in MB (defaults to config setting)
        
    Returns:
        True if content size is acceptable
        
    Raises:
        ValueError: If content exceeds size limit
    """
    if max_size_mb is None:
        max_size_mb = settings.MAX_CODE_SIZE_MB
    
    content_size_mb = len(content.encode('utf-8')) / (1024 * 1024)
    
    if content_size_mb > max_size_mb:
        raise ValueError(
            f"Content size ({content_size_mb:.2f}MB) exceeds limit ({max_size_mb}MB)"
        )
    
    return True


def create_content_hash(content: str) -> str:
    """
    Create a hash of the content for caching purposes.
    
    Args:
        content: Content to hash
        
    Returns:
        SHA256 hash of the content
    """
    return hashlib.sha256(content.encode('utf-8')).hexdigest()


def verify_content_integrity(content: str, expected_hash: str) -> bool:
    """
    Verify content integrity using hash comparison.
    
    Args:
        content: Content to verify
        expected_hash: Expected hash value
        
    Returns:
        True if content matches expected hash
    """
    actual_hash = create_content_hash(content)
    return hmac.compare_digest(actual_hash, expected_hash)