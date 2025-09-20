"""
PDF generation service using ReportLab.
"""

import io
from datetime import datetime
from typing import Optional, Dict, Any, BinaryIO

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import Color, black, blue, red, green, purple
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.platypus import Table, TableStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.pdfgen import canvas
from reportlab.lib import colors
import structlog

from app.services.code_formatter import CodeFormatterService
from app.core.config import settings

logger = structlog.get_logger()


class PDFGeneratorService:
    """Service for generating PDF files from Python code."""
    
    # Color scheme for syntax highlighting
    SYNTAX_COLORS = {
        "keyword": Color(0, 0, 0.8),      # Blue for keywords
        "string": Color(0, 0.6, 0),       # Green for strings
        "comment": Color(0.5, 0.5, 0.5),  # Gray for comments
        "number": Color(0.8, 0, 0.8),     # Purple for numbers
        "operator": Color(0.8, 0, 0),     # Red for operators
        "default": Color(0, 0, 0),        # Black for default text
    }
    
    def __init__(self):
        self.code_formatter = CodeFormatterService()
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Set up custom paragraph styles for code formatting."""
        # Code style
        self.styles.add(ParagraphStyle(
            name='CodeStyle',
            parent=self.styles['Normal'],
            fontName='Courier',
            fontSize=settings.PDF_FONT_SIZE,
            leading=settings.PDF_FONT_SIZE + 2,
            leftIndent=0,
            rightIndent=0,
            alignment=TA_LEFT,
            spaceAfter=0,
            spaceBefore=0,
        ))
        
        # Header style
        self.styles.add(ParagraphStyle(
            name='HeaderStyle',
            parent=self.styles['Heading1'],
            fontSize=16,
            alignment=TA_CENTER,
            spaceAfter=20,
            textColor=colors.darkblue,
        ))
        
        # Info style
        self.styles.add(ParagraphStyle(
            name='InfoStyle',
            parent=self.styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER,
            spaceAfter=10,
            textColor=colors.gray,
        ))
    
    def generate_pdf(
        self,
        code: str,
        filename: str = "python_code",
        font_size: int = 10,
        include_line_numbers: bool = True,
        page_size: str = "letter"
    ) -> Dict[str, Any]:
        """
        Generate a PDF from Python code.
        
        Args:
            code: Python code to convert
            filename: Base filename for the PDF
            font_size: Font size for the code
            include_line_numbers: Whether to include line numbers
            page_size: Page size (letter or A4)
            
        Returns:
            Dict with PDF generation results
        """
        try:
            # Validate code syntax
            validation_result = self.code_formatter.validate_python_syntax(code)
            if not validation_result["is_valid"]:
                logger.warning("Invalid Python syntax detected", **validation_result)
            
            # Format code
            formatted_code = self.code_formatter.format_code_for_pdf(code)
            
            # Create PDF buffer
            buffer = io.BytesIO()
            
            # Set page size
            page_size_obj = letter if page_size.lower() == "letter" else A4
            
            # Create document
            doc = SimpleDocTemplate(
                buffer,
                pagesize=page_size_obj,
                rightMargin=settings.PDF_MARGIN_INCHES * inch,
                leftMargin=settings.PDF_MARGIN_INCHES * inch,
                topMargin=settings.PDF_MARGIN_INCHES * inch,
                bottomMargin=settings.PDF_MARGIN_INCHES * inch,
                title=f"Python Code - {filename}",
                author="Python-to-PDF Converter",
                subject="Python Code Export",
            )
            
            # Build content
            story = []
            
            # Add header
            header_text = f"Python Code Export: {filename}"
            header = Paragraph(header_text, self.styles['HeaderStyle'])
            story.append(header)
            
            # Add generation info
            generation_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            line_count = self.code_formatter.get_line_count(formatted_code)
            
            info_text = f"Generated on {generation_time} • {line_count} lines • Font size: {font_size}pt"
            info = Paragraph(info_text, self.styles['InfoStyle'])
            story.append(info)
            story.append(Spacer(1, 20))
            
            # Add syntax validation info if there are issues
            if not validation_result["is_valid"]:
                error_text = f"<b>Syntax Warning:</b> {validation_result['error_message']}"
                if validation_result['line_number']:
                    error_text += f" (Line {validation_result['line_number']})"
                
                error_para = Paragraph(error_text, self.styles['Normal'])
                story.append(error_para)
                story.append(Spacer(1, 10))
            
            # Update font size in code style
            code_style = self.styles['CodeStyle']
            code_style.fontSize = font_size
            code_style.leading = font_size + 2
            
            # Add code content
            if include_line_numbers:
                story.extend(self._create_code_with_line_numbers(formatted_code, code_style))
            else:
                story.extend(self._create_code_paragraphs(formatted_code, code_style))
            
            # Build PDF
            doc.build(story, onFirstPage=self._add_page_header, onLaterPages=self._add_page_header)
            
            # Get PDF data
            pdf_data = buffer.getvalue()
            buffer.close()
            
            logger.info(
                "PDF generated successfully",
                filename=filename,
                size_bytes=len(pdf_data),
                pages=self.code_formatter.estimate_pdf_pages(formatted_code),
                line_count=line_count,
                syntax_valid=validation_result["is_valid"]
            )
            
            return {
                "success": True,
                "pdf_data": pdf_data,
                "size_bytes": len(pdf_data),
                "line_count": line_count,
                "syntax_valid": validation_result["is_valid"],
                "error_message": validation_result.get("error_message")
            }
            
        except Exception as e:
            logger.error("Error generating PDF", error=str(e))
            return {
                "success": False,
                "error": str(e),
                "pdf_data": None,
                "size_bytes": 0
            }
    
    def _create_code_paragraphs(self, code: str, style) -> list:
        """Create paragraph elements for code without line numbers."""
        paragraphs = []
        lines = code.splitlines()
        
        for line in lines:
            # Escape HTML characters and preserve spaces
            escaped_line = self._escape_html(line)
            if not escaped_line.strip():
                escaped_line = "&nbsp;"  # Non-breaking space for empty lines
            
            para = Paragraph(escaped_line, style)
            paragraphs.append(para)
        
        return paragraphs
    
    def _create_code_with_line_numbers(self, code: str, style) -> list:
        """Create table with line numbers and code."""
        lines = code.splitlines()
        table_data = []
        
        for i, line in enumerate(lines, 1):
            line_num = str(i).rjust(4)
            escaped_line = self._escape_html(line)
            if not escaped_line.strip():
                escaped_line = "&nbsp;"
            
            table_data.append([
                Paragraph(line_num, style),
                Paragraph(escaped_line, style)
            ])
        
        # Create table
        table = Table(
            table_data,
            colWidths=[0.6 * inch, None],  # Fixed width for line numbers
            hAlign='LEFT'
        )
        
        # Apply table style
        table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Courier'),
            ('FONTSIZE', (0, 0), (-1, -1), style.fontSize),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),  # Right-align line numbers
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),   # Left-align code
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('RIGHTPADDING', (0, 0), (0, -1), 10),  # Padding after line numbers
            ('LEFTPADDING', (1, 0), (1, -1), 5),   # Padding before code
            ('GRID', (0, 0), (0, -1), 0.5, colors.grey),  # Line number border
        ]))
        
        return [table]
    
    def _escape_html(self, text: str) -> str:
        """Escape HTML characters in text."""
        return (text
                .replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;')
                .replace("'", '&#x27;')
                .replace('\t', '&nbsp;&nbsp;&nbsp;&nbsp;'))  # Convert tabs to spaces
    
    def _add_page_header(self, canvas, doc):
        """Add header and footer to each page."""
        canvas.saveState()
        
        # Add footer with page number
        footer_text = f"Page {doc.page}"
        canvas.setFont('Helvetica', 9)
        canvas.setFillColor(colors.gray)
        # Calculate centered position manually
        text_width = canvas.stringWidth(footer_text, 'Helvetica', 9)
        canvas.drawString(
            (doc.pagesize[0] - text_width) / 2,
            0.5 * inch,
            footer_text
        )
        
        canvas.restoreState()