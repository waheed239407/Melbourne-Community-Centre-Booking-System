"""Update the A3 Word report while preserving its existing diagrams and screenshots."""
from pathlib import Path
from docx import Document
from docx.shared import Mm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import argparse
import re

parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path)
parser.add_argument("--output", type=Path, default=Path("BISY3008_A3_Final_Project_Report_and_User_Manual_Updated.docx"))
parser.add_argument("--facility-screenshot", type=Path)
parser.add_argument("--room-screenshot", type=Path)
parser.add_argument("--report-screenshot", type=Path)
parser.add_argument("--screenshots-dir", type=Path, help="Extracted Chromium screenshot artifact directory")
parser.add_argument("--team-confirmed", action="store_true", help="Use only after all members confirm the RACI and meeting record")
args = parser.parse_args()
if args.screenshots_dir:
    for option, filename in [("facility_screenshot", "a3-facility-filter.png"), ("room_screenshot", "a3-room-administration.png"), ("report_screenshot", "a3-booking-report.png")]:
        if getattr(args, option) is None:
            matches = sorted(args.screenshots_dir.rglob(filename))
            if matches:
                setattr(args, option, matches[0])
d = Document(args.source)
base = "https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System"

def replace(prefix, text):
    matches = [p for p in d.paragraphs if " ".join(p.text.split()).startswith(prefix)]
    if len(matches) != 1:
        raise ValueError(f"Expected one paragraph for {prefix!r}, found {len(matches)}")
    p = matches[0]
    p.text = text
    return p

replace("MCCBS helps Melbourne residents", "MCCBS enables residents to find community rooms, request bookings, track decisions and cancel eligible reservations. Staff manage room availability, booking decisions and event moderation. The A3 release adds facility filtering, room capacity and status controls, booking CSV reports and optional email delivery. Database and API tests verify the main workflows. Real SMTP delivery and final client acceptance remain outstanding (MCCBS project team 2026a, 2026b).")
replace("The project follows an iterative", "Development follows an iterative Agile approach informed by Scrum (Schwaber and Sutherland 2020). GitHub issues, feature branches, pull requests and automated checks support planning and review (GitHub n.d.). Configuration, account seed and schema problems were corrected. A3 changes are tracked in PR 14 and release issue 15, with the prior demonstration branch preserved.")
replace("Windows 10 or 11", "Windows 10 or 11, Node.js 22 LTS, npm, PostgreSQL 18, pgAdmin and Chrome or Edge. Internet access is required for package installation. Keep ports 5432, 3001 and 5173 available.")
replace("Download the active branch ZIP", "Extract the ZIP from feature/a3-final-readiness.")
replace("Confirm http://localhost:3001/api/health", "Check http://localhost:3001/api/health for database connectivity. Demo logins: community.demo@mccbs.example and staff.demo@mccbs.example, both using the private DEMO_PASSWORD. Never distribute .env.")
replace("Select Create Account", "Select Create Account, verify the six-digit code and sign in. Without SMTP, local development codes appear in the backend terminal. Under Find a space, choose the date, times, group size and optional facility, then select Search rooms.")
p = replace("Select Request booking", "Select Request booking and submit. My bookings shows Pending. Staff approve or reject requests under Staff. Residents can view decisions or cancel eligible bookings. Staff can also change room capacity or status, block a selected time range and export a status-filtered CSV.")
replace("Choose Community events", "Choose Community events and select Post a free event. Enter the event details and submit for staff review. Approved events appear on the public noticeboard.")
replace("The supplied Week 5 and 6 record", "The Week 5 and 6 meeting record lists the following dates and topics. Attendance and decisions require member confirmation.")
replace("All sessions were scheduled", "Sessions were scheduled for 8:00 to 10:00 PM. The separate meeting record contains further detail. Final responsibilities and attendance require team confirmation.")
replace("The live issue register", "The A3 workflow passed 30 unit tests, 29 PostgreSQL API checks, six account verification checks, five Chromium regression tests and the production build. The audit reported no vulnerabilities. In CI, 100 concurrent room searches succeeded with a 93 ms 95th-percentile response time. Real SMTP delivery, full accessibility, client acceptance and Windows installation remain to be confirmed (MCCBS project team 2026b).")

if args.team_confirmed:
    for para in d.paragraphs:
        if para.text.startswith("Proposed responsibilities for team confirmation."):
            para.text = para.text.replace("Proposed responsibilities for team confirmation.", "The team confirmed the following responsibilities.")
        elif para.text.startswith("The Week 5 and 6 meeting record"):
            para.text = "The confirmed Week 5 and 6 meeting record lists the following dates and topics."
        elif para.text.startswith("Sessions were scheduled"):
            para.text = "Sessions were scheduled for 8:00 to 10:00 PM. The separate confirmed meeting record contains further detail."

# Add direct references to the release, test evidence and acceptance issue.
replace("Repository:", "Release: " + base + "/tree/feature/a3-final-readiness")
replace("Issues:", "Release issue: " + base + "/issues/15")
replace("PR:", "Pull request: " + base + "/pull/14")
replace("Task 2 board commit:", "CI results: " + base + "/actions/runs/46466378127")
replace("MCCBS project team 2026b,", "MCCBS project team 2026b, A3 release acceptance evidence, GitHub, viewed 30 November 2026, " + base + "/blob/feature/a3-final-readiness/docs/a3-release-test-evidence.md.")

# Optional new screenshots are supplied from the actual running release.
anchor = next(p for p in d.paragraphs if p.text.strip().startswith("8. Meeting minutes"))
for label, path in [
    ("A3 facility filtering", args.facility_screenshot),
    ("A3 staff room administration", args.room_screenshot),
    ("A3 booking report export", args.report_screenshot),
]:
    if path:
        if not path.is_file():
            raise FileNotFoundError(path)
        image_p = anchor.insert_paragraph_before()
        image_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        image_p.add_run().add_picture(str(path), width=Mm(150))
        caption = anchor.insert_paragraph_before(label)
        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER

# Preserve the document structure while applying the requested academic format.
for section in d.sections:
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.top_margin = section.bottom_margin = Mm(25.4)
    section.left_margin = section.right_margin = Mm(19.05)
for name, size, bold in [("Normal",12,False),("Title",18,True),("Heading 1",14,True),("Heading 2",12,True),("Caption",12,False)]:
    style = d.styles[name]
    style.font.name = "Arial"
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor(0,0,0)
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
for p in d.paragraphs:
    if not p.text.strip():
        continue
    p.paragraph_format.line_spacing = 1.5
    name = p.style.name
    size = 18 if name == "Title" else 14 if name == "Heading 1" else 12
    if name in ("Normal","Heading 1","Heading 2"):
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for run in p.runs:
        run.font.name = "Arial"
        run.font.size = Pt(size)
        run.font.color.rgb = RGBColor(0,0,0)
        if name in ("Title","Heading 1","Heading 2"):
            run.bold = True
for table in d.tables:
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing = 1.5
                for run in p.runs:
                    run.font.name = "Arial"
                    run.font.size = Pt(12)
                    run.font.color.rgb = RGBColor(0,0,0)

# Count all visible main-body paragraphs and table text before the reference list.
main_text = []
for node in d.element.body:
    if node.tag == qn("w:p"):
        text = "".join(t.text or "" for t in node.iter(qn("w:t")))
        if text.strip() == "References":
            break
        main_text.append(text)
    elif node.tag == qn("w:tbl"):
        main_text.extend(t.text or "" for t in node.iter(qn("w:t")))
count = len(re.findall(r"\S+", " ".join(main_text)))
all_text = " ".join(t.text or "" for t in d.element.body.iter(qn("w:t")))
if "\u2014" in all_text or chr(59) in all_text:
    raise ValueError("Remove em dashes and semicolons from the source document.")
if count > 1000:
    raise ValueError(f"Main report has {count} words. The limit is 1000.")
d.save(args.output)
print(f"Saved {args.output} ({count} words before references).")
