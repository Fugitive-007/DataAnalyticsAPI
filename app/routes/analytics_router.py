from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, JSONResponse, Response
from app.services.file_service import get_status
from app.services.analysis_history import get_recent_analyses
from app.utils.file_utils import task_output_paths
from pathlib import Path
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import json
from io import BytesIO

router = APIRouter()

@router.get("/api/v1/analyses", tags=["Analyses"])
async def get_recent_analyses_list():
    """
    Get the last 5 completed analyses.
    """
    return {"analyses": get_recent_analyses()}

@router.get("/api/v1/analyses/{task_id}/status", tags=["Analyses"])
async def get_analysis_status(task_id: str):
    """
    Get the processing status of an analysis task.
    """
    task = get_status(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Analysis task not found")
    return task

@router.get("/api/v1/analyses/{task_id}/report", tags=["Analyses"])
async def download_analysis_report(task_id: str):
    """
    Download the JSON summary report for a completed analysis.
    """
    paths = task_output_paths(task_id)
    summary_file = paths["summary"]
    if not Path(summary_file).exists():
        raise HTTPException(status_code=404, detail="Report not ready")
    return FileResponse(summary_file, filename=f"summary_{task_id}.json", media_type="application/json")

@router.get("/api/v1/analyses/{task_id}/charts/{chart_name}", tags=["Analyses"])
async def get_analysis_chart(task_id: str, chart_name: str):
    """
    Get a chart image for an analysis (histogram or correlation matrix).
    Valid chart_name values: 'hist' or 'corr'
    """
    paths = task_output_paths(task_id)
    mapping = {"hist": paths["hist"], "corr": paths["corr"]}
    if chart_name not in mapping:
        raise HTTPException(404, "Chart not found. Valid values: 'hist', 'corr'")
    path = mapping[chart_name]
    if not Path(path).exists():
        raise HTTPException(404, "Chart not ready")
    return FileResponse(path, media_type="image/png")

@router.get("/api/v1/analyses/{task_id}/pdf", tags=["Analyses"])
async def download_pdf_report(task_id: str):
    """Generate and download a PDF report with summary data and charts"""
    paths = task_output_paths(task_id)
    summary_file = paths["summary"]
    hist_file = paths["hist"]
    corr_file = paths["corr"]
    
    if not Path(summary_file).exists():
        raise HTTPException(status_code=404, detail="Report not ready")
    
    # Read summary data
    with open(summary_file) as f:
        summary = json.load(f)
    
    # Create PDF in memory
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, 
                           topMargin=72, bottomMargin=72)
    
    # Container for the 'Flowable' objects
    story = []
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=30,
        alignment=1  # Center alignment
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=12,
        spaceBefore=20
    )
    
    # Title
    story.append(Paragraph("Data Analytics Report", title_style))
    story.append(Paragraph(f"Task ID: {task_id}", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Summary Section
    story.append(Paragraph("Dataset Summary", heading_style))
    story.append(Paragraph(f"<b>Total Rows:</b> {summary['count']}", styles['Normal']))
    story.append(Paragraph(f"<b>Columns:</b> {', '.join(summary['columns'])}", styles['Normal']))
    story.append(Spacer(1, 0.2*inch))
    
    # Statistics Tables
    if summary.get('mean'):
        story.append(Paragraph("Mean Values", heading_style))
        mean_data = [['Column', 'Mean']]
        for col, val in summary['mean'].items():
            mean_data.append([col, f"{val:.4f}"])
        
        mean_table = Table(mean_data, colWidths=[4*inch, 2*inch])
        mean_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
        ]))
        story.append(mean_table)
        story.append(Spacer(1, 0.3*inch))
    
    if summary.get('median'):
        story.append(Paragraph("Median Values", heading_style))
        median_data = [['Column', 'Median']]
        for col, val in summary['median'].items():
            median_data.append([col, f"{val:.4f}"])
        
        median_table = Table(median_data, colWidths=[4*inch, 2*inch])
        median_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
        ]))
        story.append(median_table)
        story.append(Spacer(1, 0.3*inch))
    
    # Add charts if they exist
    if Path(hist_file).exists():
        story.append(PageBreak())
        story.append(Paragraph("Histogram Analysis", heading_style))
        img = Image(hist_file, width=5*inch, height=4*inch)
        story.append(img)
        story.append(Spacer(1, 0.2*inch))
    
    if Path(corr_file).exists():
        story.append(Paragraph("Correlation Matrix", heading_style))
        img = Image(corr_file, width=5*inch, height=4*inch)
        story.append(img)
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    
    return Response(
        content=buffer.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=analytics_report_{task_id}.pdf"}
    )
