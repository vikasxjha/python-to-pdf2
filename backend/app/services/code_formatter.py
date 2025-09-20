"""
Code formatting service with syntax highlighting.
"""

import ast
from typing import Dict, Any, Optional
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import TerminalFormatter
from pygments.styles import get_style_by_name
import structlog

logger = structlog.get_logger()


class CodeFormatterService:
    """Service for formatting and validating Python code."""
    
    def __init__(self):
        self.python_lexer = PythonLexer()
        
    def validate_python_syntax(self, code: str) -> Dict[str, Any]:
        """
        Validate Python syntax without executing code.
        
        Args:
            code: Python code to validate
            
        Returns:
            Dict with validation results
        """
        try:
            # Parse the code to check syntax
            ast.parse(code)
            return {
                "is_valid": True,
                "error_message": None,
                "line_number": None
            }
        except SyntaxError as e:
            logger.warning(
                "Python syntax validation failed",
                error=str(e),
                line_number=e.lineno,
                offset=e.offset
            )
            return {
                "is_valid": False,
                "error_message": str(e),
                "line_number": e.lineno,
                "offset": e.offset
            }
        except Exception as e:
            logger.error("Unexpected error during syntax validation", error=str(e))
            return {
                "is_valid": False,
                "error_message": f"Validation error: {str(e)}",
                "line_number": None
            }
    
    def format_code_for_pdf(self, code: str, style_name: str = "default") -> str:
        """
        Format Python code for PDF generation with consistent indentation.
        
        Args:
            code: Python code to format
            style_name: Pygments style name
            
        Returns:
            Formatted code string
        """
        try:
            # Remove extra whitespace and normalize line endings
            lines = code.splitlines()
            
            # Remove trailing whitespace from each line
            cleaned_lines = [line.rstrip() for line in lines]
            
            # Remove leading/trailing empty lines
            while cleaned_lines and not cleaned_lines[0].strip():
                cleaned_lines.pop(0)
            while cleaned_lines and not cleaned_lines[-1].strip():
                cleaned_lines.pop()
            
            formatted_code = "\n".join(cleaned_lines)
            
            logger.info(
                "Code formatted for PDF",
                original_lines=len(lines),
                formatted_lines=len(cleaned_lines)
            )
            
            return formatted_code
            
        except Exception as e:
            logger.error("Error formatting code for PDF", error=str(e))
            return code  # Return original code if formatting fails
    
    def get_syntax_tokens(self, code: str) -> list:
        """
        Get syntax tokens for highlighting in PDF.
        
        Args:
            code: Python code to tokenize
            
        Returns:
            List of tokens with types and values
        """
        try:
            tokens = []
            for token_type, value in self.python_lexer.get_tokens(code):
                tokens.append({
                    "type": str(token_type),
                    "value": value,
                    "is_keyword": "Keyword" in str(token_type),
                    "is_string": "String" in str(token_type),
                    "is_comment": "Comment" in str(token_type),
                    "is_number": "Number" in str(token_type),
                    "is_operator": "Operator" in str(token_type),
                })
            
            logger.info("Syntax tokens generated", token_count=len(tokens))
            return tokens
            
        except Exception as e:
            logger.error("Error generating syntax tokens", error=str(e))
            return []
    
    def get_line_count(self, code: str) -> int:
        """Get the number of lines in the code."""
        return len(code.splitlines())
    
    def estimate_pdf_pages(self, code: str, lines_per_page: int = 50) -> int:
        """
        Estimate the number of PDF pages needed.
        
        Args:
            code: Python code
            lines_per_page: Estimated lines per page
            
        Returns:
            Estimated number of pages
        """
        line_count = self.get_line_count(code)
        pages = max(1, (line_count + lines_per_page - 1) // lines_per_page)
        
        logger.info(
            "PDF page estimation",
            line_count=line_count,
            estimated_pages=pages
        )
        
        return pages