"""Bind LexNook answer booklets into a bookmarked PDF."""
import json
import argparse
import subprocess
from pathlib import Path

from pypdf import PdfReader, PdfWriter

root = Path(__file__).resolve().parent
node = Path(r"C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\node\bin\node.exe")
script = "const vm=require('vm'),fs=require('fs');let c={};vm.createContext(c);vm.runInContext(fs.readFileSync('dist/data.js','utf8')+'; globalThis.exported={ANSWERS,SUBJECTS}',c);process.stdout.write(JSON.stringify(c.exported))"
data = json.loads(subprocess.check_output([str(node), "-e", script], cwd=root, text=True, encoding="utf-8"))
parser = argparse.ArgumentParser()
parser.add_argument("--jurisprudence-only", action="store_true")
args = parser.parse_args()

writer = PdfWriter()
subject_bookmarks = {}
answers = [a for a in data["ANSWERS"] if not args.jurisprudence_only or a["subject"] == "jurisprudence"]
for answer in answers:
    pdf = root / "dist" / "pdfs" / f"answer-{answer['id']:02d}.pdf"
    if not pdf.is_file():
        raise FileNotFoundError(pdf)
    page_start = len(writer.pages)
    subject = data["SUBJECTS"][answer["subject"]]["name"]
    if subject not in subject_bookmarks:
        subject_bookmarks[subject] = writer.add_outline_item(subject, page_start)
    writer.add_outline_item(answer["short"], page_start, parent=subject_bookmarks[subject])
    for page in PdfReader(str(pdf)).pages:
        writer.add_page(page)

title = "LexNook | Jurisprudence Answer Book" if args.jurisprudence_only else "LexNook | Semester III Answer Book"
writer.add_metadata({"/Title": title, "/Author": "LexNook", "/Subject": f"{len(answers)} Second Year LL.B. model answers"})
filename = "LexNook-Jurisprudence-Eight-Long-Answers.pdf" if args.jurisprudence_only else "LexNook-Semester-III-Complete-Answer-Book.pdf"
output = root / "output" / "pdf" / filename
output.parent.mkdir(parents=True, exist_ok=True)
with output.open("wb") as stream:
    writer.write(stream)
print(f"{output} | {len(writer.pages)} pages | {len(answers)} answers")
