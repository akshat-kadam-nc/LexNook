"""Generate print-ready answer booklets from the site's question data."""
import json
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, KeepTogether

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dist" / "pdfs"
OUT.mkdir(exist_ok=True)
PAGES = ROOT / "dist" / "pages"
PAGES.mkdir(exist_ok=True)
NODE = Path(r"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\node\bin\node.exe")
script = "const vm=require('vm'),fs=require('fs');let c={};vm.createContext(c);vm.runInContext(fs.readFileSync('dist/data.js','utf8')+'; globalThis.exported={ANSWERS,SUBJECTS}',c);process.stdout.write(JSON.stringify(c.exported))"
data = json.loads(subprocess.check_output([str(NODE), "-e", script], cwd=ROOT, text=True, encoding="utf-8"))

pdfmetrics.registerFont(TTFont("Georgia", r"C:\Windows\Fonts\georgia.ttf"))
pdfmetrics.registerFont(TTFont("Georgia-Bold", r"C:\Windows\Fonts\georgiab.ttf"))
pdfmetrics.registerFont(TTFont("Arial", r"C:\Windows\Fonts\arial.ttf"))

ink = colors.HexColor("#202b26")
muted = colors.HexColor("#637168")
accent = colors.HexColor("#815b3c")
styles = {
    "title": ParagraphStyle("title", fontName="Georgia-Bold", fontSize=17, leading=23, textColor=ink, spaceAfter=6),
    "question": ParagraphStyle("question", fontName="Georgia", fontSize=10.5, leading=16, textColor=muted, spaceAfter=14),
    "label": ParagraphStyle("label", fontName="Arial", fontSize=8, leading=11, textColor=accent, spaceBefore=14, spaceAfter=7),
    "body": ParagraphStyle("body", fontName="Georgia", fontSize=10.5, leading=18, textColor=ink, spaceAfter=9),
    "synopsis": ParagraphStyle("synopsis", fontName="Georgia", fontSize=10, leading=17, leftIndent=12, textColor=ink, spaceAfter=2),
    "case": ParagraphStyle("case", fontName="Georgia", fontSize=9.5, leading=15, leftIndent=12, textColor=ink, spaceAfter=7),
}

class AnswerDoc(BaseDocTemplate):
    def __init__(self, filename, subject, **kw):
        super().__init__(filename, pagesize=A4, leftMargin=25*mm, rightMargin=24*mm,
                         topMargin=27*mm, bottomMargin=22*mm, **kw)
        self.subject = subject
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="page", showBoundary=0)
        self.addPageTemplates(PageTemplate(id="answer", frames=[frame], onPage=self.decorate))

    def decorate(self, canvas, doc):
        canvas.saveState()
        w, h = A4
        canvas.setStrokeColor(colors.HexColor("#c9c4b8"))
        canvas.setLineWidth(.5)
        canvas.line(25*mm, h-20*mm, w-24*mm, h-20*mm)
        canvas.setFont("Arial", 8)
        canvas.setFillColor(accent)
        canvas.drawString(25*mm, h-17*mm, "LEXNOOK  /  SEMESTER III")
        canvas.setFillColor(muted)
        canvas.drawRightString(w-24*mm, h-17*mm, self.subject.upper())
        canvas.line(25*mm, 17*mm, w-24*mm, 17*mm)
        canvas.drawString(25*mm, 12*mm, "15-MARK MODEL ANSWER")
        canvas.drawRightString(w-24*mm, 12*mm, f"{doc.page}")
        canvas.restoreState()

def para(text, kind="body"):
    return Paragraph(escape(text), styles[kind])

for a in data["ANSWERS"]:
    path = OUT / f"answer-{a['id']:02d}.pdf"
    subject = data["SUBJECTS"][a["subject"]]["name"]
    story = [para(a["short"], "title"), para(a["title"], "question"), para("SYNOPSIS", "label")]
    story.extend(para(f"{i}. {item}", "synopsis") for i, item in enumerate(a["synopsis"], 1))
    story.extend([para("INTRODUCTION", "label"), para(a["intro"])])
    for part in a["body"]:
        story.append(para(part["heading"].upper(), "label"))
        story.append(para(part["text"]))
    story.append(para("LEADING AUTHORITIES", "label"))
    for case in a["cases"]:
        story.append(Paragraph(f"<font name='Georgia-Bold'>{escape(case['name'])}.</font> {escape(case['note'])}", styles["case"]))
    story.extend([para("ILLUSTRATION", "label"), para(a["illustration"]),
                  para("CONCLUSION", "label"), para(a["conclusion"])])
    AnswerDoc(str(path), subject).build(story)
    subprocess.run(["pdftoppm", "-scale-to", "1400", "-png", str(path),
                    str(PAGES / f"answer-{a['id']:02d}")], check=True)
print(f"Generated {len(data['ANSWERS'])} PDFs and page previews")
