from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER
from io import BytesIO
import re

def generate_pdf_from_text(text, title="Humanized Document"):
    """
    Generate a properly formatted PDF from humanized text.
    Preserves paragraph structure and formatting.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18,
    )
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    
    # Title style
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor='darkblue',
        spaceAfter=30,
        alignment=TA_CENTER,
    )
    
    # Heading style (for chapters/sections)
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor='darkblue',
        spaceAfter=12,
        spaceBefore=12,
        alignment=TA_LEFT,
    )
    
    # Body text style
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontSize=12,
        alignment=TA_JUSTIFY,
        spaceAfter=12,
        leading=14,
    )
    
    # Add title
    elements.append(Paragraph(title, title_style))
    elements.append(Spacer(1, 0.3*inch))
    
    # Process text by paragraphs
    paragraphs = text.split('\n\n')
    
    for para in paragraphs:
        if not para.strip():
            continue
            
        # Check if it's a heading (all caps, short, or starts with Chapter/Section)
        is_heading = (
            len(para.split()) <= 10 and 
            (para.isupper() or 
             para.strip().startswith(('Chapter', 'CHAPTER', 'Section', 'SECTION')) or
             re.match(r'^[A-Z][^.!?]*$', para.strip()))
        )
        
        if is_heading:
            elements.append(Spacer(1, 0.2*inch))
            elements.append(Paragraph(para.strip(), heading_style))
        else:
            # Split by single newlines within paragraph
            lines = para.split('\n')
            for line in lines:
                if line.strip():
                    elements.append(Paragraph(line.strip(), body_style))
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer

def generate_structured_pdf_from_text(text, title="Humanized Document", preserve_structure=True):
    """
    Generate a PDF with better structure detection.
    Automatically detects chapters, sections, and paragraphs.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18,
    )
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor='navy',
        spaceAfter=30,
        spaceBefore=20,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold',
    )
    
    chapter_style = ParagraphStyle(
        'Chapter',
        parent=styles['Heading1'],
        fontSize=18,
        textColor='darkblue',
        spaceAfter=20,
        spaceBefore=30,
        fontName='Helvetica-Bold',
    )
    
    section_style = ParagraphStyle(
        'Section',
        parent=styles['Heading2'],
        fontSize=14,
        textColor='darkblue',
        spaceAfter=12,
        spaceBefore=20,
        fontName='Helvetica-Bold',
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['BodyText'],
        fontSize=11,
        alignment=TA_JUSTIFY,
        spaceAfter=12,
        leading=16,
        fontName='Times-Roman',
    )
    
    # Add document title
    elements.append(Paragraph(title, title_style))
    elements.append(Spacer(1, 0.5*inch))
    
    # Split text into blocks (double newline separated)
    blocks = text.split('\n\n')
    
    for block in blocks:
        if not block.strip():
            continue
        
        # Detect block type
        stripped = block.strip()
        
        # Chapter detection
        if re.match(r'^(Chapter|CHAPTER)\s+\d+', stripped, re.IGNORECASE):
            elements.append(PageBreak())
            elements.append(Paragraph(stripped, chapter_style))
            continue
        
        # Section/heading detection  
        if (len(stripped.split()) <= 15 and 
            (stripped[0].isupper() and not stripped.endswith('.') or
             re.match(r'^[A-Z][A-Za-z\s]+$', stripped))):
            elements.append(Paragraph(stripped, section_style))
            continue
        
        # Regular paragraph - preserve internal line breaks
        lines = block.split('\n')
        for line in lines:
            if line.strip():
                # Escape special characters for ReportLab
                safe_line = line.strip().replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                elements.append(Paragraph(safe_line, body_style))
    
    # Build the PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer