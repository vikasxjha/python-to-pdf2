"""
Tests for the code formatter service.
"""

import pytest
from app.services.code_formatter import CodeFormatterService


class TestCodeFormatterService:
    """Test cases for the CodeFormatterService."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.formatter = CodeFormatterService()
    
    def test_validate_python_syntax_valid(self):
        """Test validation of valid Python syntax."""
        valid_code = '''
def hello_world():
    print("Hello, World!")
    return "Hello, World!"

if __name__ == "__main__":
    hello_world()
'''
        
        result = self.formatter.validate_python_syntax(valid_code)
        
        assert result["is_valid"] == True
        assert result["error_message"] is None
        assert result["line_number"] is None
    
    def test_validate_python_syntax_invalid(self):
        """Test validation of invalid Python syntax."""
        invalid_code = '''
def broken_function(
    print("Missing closing parenthesis")
    return "broken"
'''
        
        result = self.formatter.validate_python_syntax(invalid_code)
        
        assert result["is_valid"] == False
        assert result["error_message"] is not None
        assert result["line_number"] is not None
        assert result["line_number"] > 0
    
    def test_validate_python_syntax_empty(self):
        """Test validation of empty code."""
        result = self.formatter.validate_python_syntax("")
        
        assert result["is_valid"] == True  # Empty code is technically valid
    
    def test_format_code_for_pdf_basic(self):
        """Test basic code formatting for PDF."""
        code = '''
def test_function():
    print("Hello")    
    return True   


'''
        
        formatted = self.formatter.format_code_for_pdf(code)
        
        # Should remove leading/trailing empty lines and trailing whitespace
        lines = formatted.split('\n')
        assert lines[0].strip() != ""  # No leading empty line
        assert lines[-1].strip() != ""  # No trailing empty line
        assert not any(line.endswith(' ') or line.endswith('\t') for line in lines)  # No trailing whitespace
    
    def test_format_code_for_pdf_preserve_indentation(self):
        """Test that indentation is preserved."""
        code = '''def outer():
    def inner():
        print("nested")
    inner()
'''
        
        formatted = self.formatter.format_code_for_pdf(code)
        lines = formatted.split('\n')
        
        # Check indentation is preserved
        assert lines[1].startswith('    ')  # 4 spaces for inner function
        assert lines[2].startswith('        ')  # 8 spaces for print statement
    
    def test_get_syntax_tokens(self):
        """Test syntax token generation."""
        code = '''def hello():
    # This is a comment
    name = "World"
    number = 42
    print(f"Hello, {name}!")
'''
        
        tokens = self.formatter.get_syntax_tokens(code)
        
        assert len(tokens) > 0
        
        # Check that we have different token types
        token_types = set(token["type"] for token in tokens)
        assert len(token_types) > 1
        
        # Check for specific token classifications
        keyword_tokens = [t for t in tokens if t["is_keyword"]]
        string_tokens = [t for t in tokens if t["is_string"]]
        comment_tokens = [t for t in tokens if t["is_comment"]]
        number_tokens = [t for t in tokens if t["is_number"]]
        
        assert len(keyword_tokens) > 0  # Should have 'def', 'print', etc.
        assert len(string_tokens) > 0  # Should have string literals
        assert len(comment_tokens) > 0  # Should have the comment
        assert len(number_tokens) > 0  # Should have the number 42
    
    def test_get_line_count(self):
        """Test line counting."""
        code = '''line 1
line 2
line 3'''
        
        count = self.formatter.get_line_count(code)
        assert count == 3
        
        # Test with trailing newline
        code_with_newline = code + '\n'
        count_with_newline = self.formatter.get_line_count(code_with_newline)
        assert count_with_newline == 4  # Empty line at the end
    
    def test_estimate_pdf_pages(self):
        """Test PDF page estimation."""
        # Test with code that should fit on one page
        short_code = '''def test():
    print("Hello")
'''
        
        pages = self.formatter.estimate_pdf_pages(short_code, lines_per_page=50)
        assert pages == 1
        
        # Test with code that should span multiple pages
        long_code = '\n'.join([f'print("Line {i}")' for i in range(100)])
        pages = self.formatter.estimate_pdf_pages(long_code, lines_per_page=50)
        assert pages == 2
    
    def test_estimate_pdf_pages_empty(self):
        """Test PDF page estimation with empty code."""
        pages = self.formatter.estimate_pdf_pages("", lines_per_page=50)
        assert pages == 1  # Should always be at least 1 page
    
    def test_format_code_with_tabs(self):
        """Test formatting code with tab characters."""
        code = '''def test():
\tprint("Using tabs")
\treturn True
'''
        
        formatted = self.formatter.format_code_for_pdf(code)
        
        # Should preserve tabs (they'll be converted in PDF generation)
        assert '\t' in formatted
    
    def test_syntax_validation_edge_cases(self):
        """Test syntax validation with edge cases."""
        # Test with only whitespace
        result = self.formatter.validate_python_syntax("   \n\t\n   ")
        assert result["is_valid"] == True
        
        # Test with only comments
        result = self.formatter.validate_python_syntax("# This is just a comment\n# Another comment")
        assert result["is_valid"] == True
        
        # Test with complex valid syntax
        complex_code = '''
import sys
from typing import List, Dict, Optional

class TestClass:
    def __init__(self, value: int = 0):
        self._value = value
    
    @property
    def value(self) -> int:
        return self._value
    
    def process(self, items: List[str]) -> Dict[str, int]:
        return {item: len(item) for item in items if item}

def main():
    test = TestClass(42)
    result = test.process(["hello", "world", ""])
    print(f"Result: {result}")

if __name__ == "__main__":
    main()
'''
        
        result = self.formatter.validate_python_syntax(complex_code)
        assert result["is_valid"] == True