"""
PDF Service Module for Letter Generation
Generates PDF files from letter content using ReportLab
"""

from reportlab.lib.pagesizes import letter as letter_size
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY
from io import BytesIO
from datetime import datetime
from typing import Tuple


def generate_pdf(letter_content: str, letter_type: str) -> Tuple[BytesIO, str]:
    """
    Generates PDF from letter content
    
    Args:
        letter_content: The formatted letter text
        letter_type: Type of letter for filename
    
    Returns:
        Tuple of (PDF file as BytesIO, filename)
    """
    # Create BytesIO buffer
    buffer = BytesIO()
    
    # Create PDF document with proper margins
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter_size,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=0.75*inch,
        bottomMargin=0.75*inch
    )
    
    # Container for PDF elements
    story = []
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Create custom styles for letter formatting
    letter_style = ParagraphStyle(
        'LetterStyle',
        parent=styles['Normal'],
        fontSize=11,
        leading=16,
        alignment=TA_LEFT,
        spaceAfter=12
    )
    
    body_style = ParagraphStyle(
        'BodyStyle',
        parent=styles['Normal'],
        fontSize=11,
        leading=16,
        alignment=TA_JUSTIFY,
        spaceAfter=12
    )
    
    # Process letter content - preserve formatting
    paragraphs = letter_content.split('\n')
    
    for para_text in paragraphs:
        para_text = para_text.strip()
        
        if para_text:
            # Escape special characters for ReportLab
            para_text = para_text.replace('&', '&amp;')
            para_text = para_text.replace('<', '&lt;')
            para_text = para_text.replace('>', '&gt;')
            
            # Determine if this is a heading or body text
            if len(para_text) < 100 and (
                para_text.startswith('Subject:') or 
                para_text.startswith('Date:') or
                para_text.startswith('To:') or
                para_text.startswith('From:') or
                para_text.endswith(':')
            ):
                # Use letter style for headers
                para = Paragraph(para_text, letter_style)
            else:
                # Use body style for content
                para = Paragraph(para_text, body_style)
            
            story.append(para)
        else:
            # Add spacing for empty lines
            story.append(Spacer(1, 0.2*inch))
    
    # Build PDF
    doc.build(story)
    
    # Generate filename with timestamp
    filename = generate_filename(letter_type)
    
    # Reset buffer position
    buffer.seek(0)
    
    return buffer, filename


def generate_filename(letter_type: str) -> str:
    """
    Generates a filename for the PDF with letter type and timestamp
    
    Args:
        letter_type: Type of letter
    
    Returns:
        Formatted filename string
    """
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    # Clean letter type for filename
    clean_type = letter_type.replace('_', '-')
    filename = f"{clean_type}_{timestamp}.pdf"
    return filename


def validate_letter_content(letter_content: str) -> bool:
    """
    Validates letter content before PDF generation
    
    Args:
        letter_content: The letter text to validate
    
    Returns:
        True if valid, False otherwise
    """
    if not letter_content or not letter_content.strip():
        return False
    
    # Check minimum length
    if len(letter_content.strip()) < 50:
        return False
    
    return True
