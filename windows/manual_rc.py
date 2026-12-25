"""Generate the actual bilingual RC guide from the bundled plain-text help."""
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak

def generate(root, output):
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='ManualTitle',fontName='Helvetica-Bold',fontSize=22,leading=26,textColor=colors.HexColor('#17324d'),spaceAfter=12))
    styles.add(ParagraphStyle(name='ManualHeading',fontName='Helvetica-Bold',fontSize=12,leading=15,textColor=colors.HexColor('#176d75'),spaceBefore=10,spaceAfter=4,keepWithNext=True))
    styles.add(ParagraphStyle(name='ManualBody',fontName='Helvetica',fontSize=10.5,leading=15,textColor=colors.HexColor('#263849'),spaceAfter=5))
    story=[]
    for i,filename in enumerate(('GUIDE_DEV_IT.txt','GUIDE_DEV_EN.txt')):
        if i:story.append(PageBreak())
        lines=(root/filename).read_text(encoding='utf-8').splitlines()
        for j,line in enumerate(lines):
            if not line.strip():continue
            kind='ManualTitle' if j==0 else 'ManualHeading' if line[0].isdigit() and '. ' in line[:5] else 'ManualBody'
            story.append(Paragraph(escape(line),styles[kind]))
    def footer(canvas,doc):
        canvas.setStrokeColor(colors.HexColor('#b9c9d1'));canvas.line(18*mm,17*mm,192*mm,17*mm)
        canvas.setFillColor(colors.HexColor('#47596b'));canvas.setFont('Helvetica',9)
        canvas.drawString(18*mm,12*mm,'FotoSfoltimento 3.1.0 RC 1  |  Pietro Morena')
        canvas.drawRightString(192*mm,12*mm,str(doc.page))
    doc=SimpleDocTemplate(str(output),pagesize=A4,leftMargin=18*mm,rightMargin=18*mm,topMargin=17*mm,bottomMargin=24*mm,title='FotoSfoltimento 3.1.0 RC 1 - Guida / User guide',author='Pietro Morena')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
