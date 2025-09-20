"""
Tests for security utilities.
"""

import pytest
from app.core.security import (
    generate_safe_filename,
    validate_input_size,
    create_content_hash,
    verify_content_integrity
)


class TestSecurityUtilities:
    """Test cases for security utility functions."""
    
    def test_generate_safe_filename_basic(self):
        """Test basic safe filename generation."""
        filename = "test_code"
        request_id = "12345678-1234-1234-1234-123456789abc"
        
        safe_filename = generate_safe_filename(filename, request_id)
        
        assert safe_filename.endswith(".pdf")
        assert "test_code" in safe_filename
        assert "12345678" in safe_filename  # First part of request ID
    
    def test_generate_safe_filename_special_chars(self):
        """Test safe filename generation with special characters."""
        filename = "test<>:\"/\\|?*code"
        request_id = "12345678-1234-1234-1234-123456789abc"
        
        safe_filename = generate_safe_filename(filename, request_id)
        
        # Special characters should be replaced with underscores
        assert "<" not in safe_filename
        assert ">" not in safe_filename
        assert ":" not in safe_filename
        assert "\"" not in safe_filename
        assert "/" not in safe_filename
        assert "\\" not in safe_filename
        assert "|" not in safe_filename
        assert "?" not in safe_filename
        assert "*" not in safe_filename
        
        assert safe_filename.endswith(".pdf")
    
    def test_generate_safe_filename_long(self):
        """Test safe filename generation with long filename."""
        filename = "a" * 100  # Very long filename
        request_id = "12345678-1234-1234-1234-123456789abc"
        
        safe_filename = generate_safe_filename(filename, request_id)
        
        # Should be truncated but still have request ID and extension
        assert len(safe_filename) < 70  # Should be reasonable length
        assert safe_filename.endswith(".pdf")
        assert "12345678" in safe_filename
    
    def test_validate_input_size_valid(self):
        """Test input size validation with valid input."""
        content = "print('Hello, World!')"
        
        # Should not raise an exception
        result = validate_input_size(content, max_size_mb=10)
        assert result == True
    
    def test_validate_input_size_invalid(self):
        """Test input size validation with oversized input."""
        # Create content larger than 1MB
        large_content = "x" * (1024 * 1024 + 1)  # Just over 1MB
        
        with pytest.raises(ValueError) as exc_info:
            validate_input_size(large_content, max_size_mb=1)
        
        assert "exceeds limit" in str(exc_info.value)
    
    def test_validate_input_size_default_limit(self):
        """Test input size validation with default limit."""
        content = "print('Hello, World!')"
        
        # Should use default limit from settings
        result = validate_input_size(content)
        assert result == True
    
    def test_create_content_hash(self):
        """Test content hash creation."""
        content1 = "print('Hello, World!')"
        content2 = "print('Hello, World!')"
        content3 = "print('Goodbye, World!')"
        
        hash1 = create_content_hash(content1)
        hash2 = create_content_hash(content2)
        hash3 = create_content_hash(content3)
        
        # Same content should produce same hash
        assert hash1 == hash2
        
        # Different content should produce different hash
        assert hash1 != hash3
        
        # Hash should be 64 characters (SHA256 hex)
        assert len(hash1) == 64
        assert all(c in '0123456789abcdef' for c in hash1)
    
    def test_verify_content_integrity_valid(self):
        """Test content integrity verification with valid hash."""
        content = "print('Hello, World!')"
        expected_hash = create_content_hash(content)
        
        result = verify_content_integrity(content, expected_hash)
        assert result == True
    
    def test_verify_content_integrity_invalid(self):
        """Test content integrity verification with invalid hash."""
        content = "print('Hello, World!')"
        wrong_hash = create_content_hash("print('Goodbye, World!')")
        
        result = verify_content_integrity(content, wrong_hash)
        assert result == False
    
    def test_verify_content_integrity_malformed_hash(self):
        """Test content integrity verification with malformed hash."""
        content = "print('Hello, World!')"
        malformed_hash = "not_a_valid_hash"
        
        result = verify_content_integrity(content, malformed_hash)
        assert result == False
    
    def test_content_hash_unicode(self):
        """Test content hash with unicode characters."""
        content_unicode = "print('Hello, 世界! 🌍')"
        
        hash_result = create_content_hash(content_unicode)
        
        # Should handle unicode properly
        assert len(hash_result) == 64
        assert all(c in '0123456789abcdef' for c in hash_result)
        
        # Verify integrity works with unicode
        result = verify_content_integrity(content_unicode, hash_result)
        assert result == True
    
    def test_filename_edge_cases(self):
        """Test filename generation edge cases."""
        # Empty filename
        safe_filename = generate_safe_filename("", "12345678-1234-1234-1234-123456789abc")
        assert safe_filename.endswith(".pdf")
        assert "12345678" in safe_filename
        
        # Only special characters
        safe_filename = generate_safe_filename("<>:\"/\\|?*", "12345678-1234-1234-1234-123456789abc")
        assert safe_filename.endswith(".pdf")
        assert "12345678" in safe_filename
        
        # Unicode characters
        safe_filename = generate_safe_filename("测试文件", "12345678-1234-1234-1234-123456789abc")
        assert safe_filename.endswith(".pdf")
        assert "12345678" in safe_filename