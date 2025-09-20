"""
Tests for the PDF generator service.
"""

import pytest
import io
from app.services.pdf_generator import PDFGeneratorService


class TestPDFGeneratorService:
    """Test cases for the PDFGeneratorService."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.generator = PDFGeneratorService()
    
    def test_generate_pdf_success(self):
        """Test successful PDF generation."""
        code = '''def hello_world():
    """A simple hello world function."""
    print("Hello, World!")
    return "Hello, World!"

hello_world()
'''
        
        result = self.generator.generate_pdf(
            code=code,
            filename="test_code",
            font_size=10,
            include_line_numbers=True
        )
        
        assert result["success"] == True
        assert result["pdf_data"] is not None
        assert result["size_bytes"] > 0
        assert result["line_count"] > 0
        assert isinstance(result["syntax_valid"], bool)
        
        # Check that it's a valid PDF
        pdf_data = result["pdf_data"]
        assert pdf_data.startswith(b"%PDF")  # PDF magic number
        assert b"%%EOF" in pdf_data  # PDF end marker
    
    def test_generate_pdf_without_line_numbers(self):
        """Test PDF generation without line numbers."""
        code = "print('Hello, World!')"
        
        result = self.generator.generate_pdf(
            code=code,
            filename="no_lines",
            include_line_numbers=False
        )
        
        assert result["success"] == True
        assert result["pdf_data"] is not None
    
    def test_generate_pdf_custom_font_size(self):
        """Test PDF generation with custom font size."""
        code = "print('Hello, World!')"
        
        # Test different font sizes
        for font_size in [8, 12, 16]:
            result = self.generator.generate_pdf(
                code=code,
                font_size=font_size
            )
            
            assert result["success"] == True
            assert result["pdf_data"] is not None
    
    def test_generate_pdf_invalid_syntax(self):
        """Test PDF generation with invalid Python syntax."""
        invalid_code = '''def broken_function(
    print("Missing closing parenthesis")
    return "broken"
'''
        
        result = self.generator.generate_pdf(
            code=invalid_code,
            filename="invalid_syntax"
        )
        
        assert result["success"] == True  # Should still generate PDF
        assert result["syntax_valid"] == False
        assert result["error_message"] is not None
    
    def test_generate_pdf_empty_code(self):
        """Test PDF generation with empty code."""
        result = self.generator.generate_pdf(
            code="",
            filename="empty"
        )
        
        assert result["success"] == True
        assert result["line_count"] == 1  # splitlines() on empty string returns ['']
    
    def test_generate_pdf_long_code(self):
        """Test PDF generation with long code that spans multiple pages."""
        # Generate code with many lines
        lines = []
        for i in range(100):
            lines.append(f'print("This is line {i + 1}")')
        
        long_code = '\n'.join(lines)
        
        result = self.generator.generate_pdf(
            code=long_code,
            filename="long_code"
        )
        
        assert result["success"] == True
        assert result["line_count"] == 100
        assert result["size_bytes"] > 5000  # Should be substantial
    
    def test_generate_pdf_special_characters(self):
        """Test PDF generation with special characters."""
        code = '''# Special characters: àáâãäåæçèéêë
def test_unicode():
    message = "Hello, 世界! 🌍"
    symbols = "< > & \" '"
    print(f"Message: {message}")
    print(f"Symbols: {symbols}")
    return message
'''
        
        result = self.generator.generate_pdf(
            code=code,
            filename="special_chars"
        )
        
        assert result["success"] == True
        assert result["pdf_data"] is not None
    
    def test_generate_pdf_different_page_sizes(self):
        """Test PDF generation with different page sizes."""
        code = "print('Hello, World!')"
        
        for page_size in ["letter", "A4"]:
            result = self.generator.generate_pdf(
                code=code,
                page_size=page_size
            )
            
            assert result["success"] == True
    
    def test_escape_html_method(self):
        """Test HTML escaping functionality."""
        test_cases = [
            ("Hello & World", "Hello &amp; World"),
            ("<script>", "&lt;script&gt;"),
            ('"quoted"', '&quot;quoted&quot;'),
            ("'single'", "&#x27;single&#x27;"),
            ("\t", "&nbsp;&nbsp;&nbsp;&nbsp;"),  # Tab to spaces
        ]
        
        for input_text, expected in test_cases:
            escaped = self.generator._escape_html(input_text)
            assert escaped == expected
    
    def test_create_code_paragraphs(self):
        """Test code paragraph creation."""
        code = '''def test():
    print("Hello")
    return True
'''
        
        style = self.generator.styles['CodeStyle']
        paragraphs = self.generator._create_code_paragraphs(code, style)
        
        assert len(paragraphs) > 0
        # Should have one paragraph per line
        assert len(paragraphs) == len(code.splitlines())
    
    def test_create_code_with_line_numbers(self):
        """Test code creation with line numbers."""
        code = '''def test():
    print("Hello")
    return True
'''
        
        style = self.generator.styles['CodeStyle']
        elements = self.generator._create_code_with_line_numbers(code, style)
        
        assert len(elements) > 0
        # Should return a table
        assert hasattr(elements[0], '_cellvalues')  # Table has cell values
    
    def test_generate_pdf_filename_sanitization(self):
        """Test that filenames are handled properly."""
        code = "print('test')"
        
        # Test with None filename
        result = self.generator.generate_pdf(code=code, filename=None)
        assert result["success"] == True
        
        # Test with empty filename
        result = self.generator.generate_pdf(code=code, filename="")
        assert result["success"] == True
        
        # Test with special characters in filename
        result = self.generator.generate_pdf(code=code, filename="test<>file")
        assert result["success"] == True
    
    def test_pdf_metadata(self):
        """Test that PDF contains proper metadata."""
        code = "print('Hello, World!')"
        
        result = self.generator.generate_pdf(
            code=code,
            filename="metadata_test"
        )
        
        assert result["success"] == True
        
        # Check PDF content contains expected elements
        pdf_content = result["pdf_data"].decode('latin-1', errors='ignore')
        
        # Should contain title and metadata
        assert "Python Code Export" in pdf_content
        assert "Python-to-PDF Converter" in pdf_content