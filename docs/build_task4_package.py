from pathlib import Path
from datetime import datetime, timezone
import json, os, sys, csv
from collections import Counter
from docx import Document
from docx.shared import Mm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

root=Path(__file__).resolve().parents[1]
out=Path(sys.argv[1] if len(sys.argv)>1 else 'task4-package')
out.mkdir(parents=True,exist_ok=True)
base='https://github.com/waheed239407/Melbourne-Community-Centre-Booking-System'
baseline=json.loads((root/'docs/task4-baseline-results.json').read_text())
path=Path(os.environ.get('TASK4_RESULTS',root/'backend/task4-results.json'))
data=json.loads(path.read_text()) if path.exists() else {'results':[],'benchmarks':[]}
run=os.environ.get('GITHUB_RUN_ID','')
commit=os.environ.get('GITHUB_SHA','')
newlink=base+'/actions/runs/'+run if run else ''
rows=baseline+[dict(x,level='API / database extension',evidence=newlink,date=datetime.now(timezone.utc).strftime('%Y-%m-%d UTC')) for x in data['results']]
bench=data['benchmarks']
passed=sum(x['status']=='Pass' for x in rows)
failed=sum(x['status']=='Fail' for x in rows)
members=[('Asiful Islam Seiam','238473','Requirement mapping and test documentation'),('Md Maruf Joeader Tamim','235214','Database integration and performance verification'),('Abdul Rahman Bin Khalid Gindwan','235875','Authentication, permissions and booking integrity'),('Waheed Mohammad Khan','239407','Frontend regression, repository and final integration'),('S M Ashraf Uz Zaman Arnob','238928','Reviewer coordination, screenshots and defect tracking')]
def doc(title,subtitle):
    d=Document()
    sec=d.sections[0]
    sec.page_width=Mm(210);sec.page_height=Mm(297)
    sec.top_margin=sec.bottom_margin=Mm(25.4);sec.left_margin=sec.right_margin=Mm(19.05)
    for name,size,bold in [('Normal',12,False),('Title',18,True),('Heading 1',14,True),('Heading 2',12,True),('Caption',12,False)]:
        s=d.styles[name];s.font.name='Arial';s.font.size=Pt(size);s.font.bold=bold;s.font.color.rgb=RGBColor(0,0,0)
        p=s.paragraph_format;p.line_spacing=1.5;p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY;p.space_after=Pt(5)
    sec.header.paragraphs[0].text='AIH | BISY3008 | MCCBS'
    sec.header.paragraphs[0].runs[0].font.name='Arial'
    sec.header.paragraphs[0].runs[0].font.size=Pt(10)
    p=sec.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    p.add_run('Portfolio Task 4 | Page ')
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');p._p.append(field)
    for r in p.runs:r.font.name='Arial';r.font.size=Pt(10)
    p=d.add_paragraph(title,'Title');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p=d.add_paragraph(subtitle);p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    return d
def p(d,t):return d.add_paragraph(t)
def h(d,t):return d.add_heading(t,1)
def sub(d,t):return d.add_heading(t,2)
def table(d,headers,items,widths=None):
    t=d.add_table(rows=1,cols=len(headers));t.style='Table Grid';t.autofit=False
    if widths:
        for col,w in zip(t.columns,widths):col.width=Mm(w)
    for i,v in enumerate(headers):t.rows[0].cells[i].text=str(v)
    trPr=t.rows[0]._tr.get_or_add_trPr();trPr.append(OxmlElement('w:tblHeader'))
    for item in items:
        cells=t.add_row().cells
        for i,v in enumerate(item):cells[i].text=str(v)
    for n,row in enumerate(t.rows):
        trPr=row._tr.get_or_add_trPr();trPr.append(OxmlElement('w:cantSplit'))
        for i,c in enumerate(row.cells):
            if widths:c.width=Mm(widths[i])
            for para in c.paragraphs:
                para.paragraph_format.space_after=Pt(2)
                para.paragraph_format.line_spacing=1.5
                para.alignment=WD_ALIGN_PARAGRAPH.LEFT
                for r in para.runs:
                    r.font.name='Arial';r.font.size=Pt(12);r.font.color.rgb=RGBColor(0,0,0);r.bold=n==0
    return t
def save(d,name):
    alltext=' '.join(t.text or '' for t in d.element.body.iter(qn('w:t')))
    assert '\u2014' not in alltext and chr(59) not in alltext
    d.save(out/name)

d=doc('Portfolio Task 4: System Testing and Evaluation','Australian Institute of Higher Education | BISY3008 | Session 12')
p(d,'Melbourne Community Centre Booking System (MCCBS)')
p(d,'Group submission | Weeks 6 and 7 | Due 4 December 2026')
table(d,['Student','Student ID'],[(x[0],x[1]) for x in members],[125,46])
h(d,'Executive summary')
p(d,f'Testing examined the booking website, its application programming interface (API) and PostgreSQL database against the documented requirements. The verified 1 December baseline contains 74 passing automated checks. The separate Task 4 evaluation records {len(data["results"])} additional security and integrity cases. Across the recorded functional and regression checks, {passed} passed and {failed} failed. Benchmark runs are reported separately. Results support the core booking and staff workflows, but real email delivery, full accessibility and independent user acceptance remain separate release criteria.')
p(d,'The execution workbook records the expected and observed results for each test, with links to the original test logs. Human acceptance testing is recorded separately from automated browser testing.')
d.add_page_break()
h(d,'Part A. Functional and integration testing')
sub(d,'A1. Test scope and method')
p(d,'The 1 December baseline (MCCBS project team 2026b, 2026c) used Node.js 22, PostgreSQL 18, a freshly applied schema, seeded synthetic accounts and Chromium. The application revision was 6805e6d8d26a4fa79ba81ed2abb76fd5a42699cc. Unit tests checked validation and helper functions. Live API tests checked stored records and permissions. Browser tests checked visible workflows and responsive layouts. The Task 4 extension uses a separate seeded test database and disables real email delivery.')
table(d,['Suite','Recorded checks','Outcome'],[('Unit tests',30,'30 pass'),('Live API and database',29,'29 pass'),('Account verification',6,'6 pass'),('Chromium',9,'9 pass'),('Task 4 extension',len(data['results']),str(sum(x['status']=='Pass' for x in data['results']))+' pass')],[79,42,50])
sub(d,'A2. Test criteria')
p(d,'A test passes when all its checks match the expected result. A failed test remains open until the fault is corrected and the same test passes again. The test data uses sample rooms, resident and staff accounts, future booking dates and deliberately invalid inputs. No real customer records are required.')
sub(d,'A3. Requirements evaluation')
table(d,['Requirement','Evidence and interpretation'],[
('FR-01','Account registration, verification and login passed. Real email transport is separate.'),
('FR-02 to FR-04','Room catalogue, facility search, availability and closure tested.'),
('FR-05 to FR-09','Booking creation, history, owner cancellation, staff decisions and overlap protection tested.'),
('FR-10','Room capacity, inactive status and closure tested.'),
('FR-11','Queued notice and simulated delivery states tested. Real mailbox receipt not verified.'),
('FR-12','Staff CSV download and exclusion of contact details tested.'),
('Additional events','Submission, staff moderation and public display tested.')],[39,132])
p(d,'The matrix covers the twelve functional requirement identifiers from the earlier project records. FR-11 remains partly verified because delivery to a real mailbox has not been tested. The workbook separates requirement coverage from final acceptance.')
d.add_page_break()
h(d,'Part B. Performance and security checks')
sub(d,'B1. Performance evaluation')
p(d,'The baseline peak read test sent 100 concurrent room-search requests. All 100 returned successfully. The 95th-percentile latency was 78 ms, maximum 79 ms and total elapsed time 89 ms. The extension compares sequential and concurrent mixed reads across public search, public events, resident history and staff summary.')
table(d,['Scenario','Successful','p50 ms','p95 ms','Max ms','Outcome'],[('Baseline peak', '100/100','Not logged',78,79,'Pass')]+[(x['name'],str(x['success'])+'/'+str(x['count']),x['p50'],x['p95'],x['max'],x['status']) for x in bench],[46,28,25,25,25,22])
p(d,'The benchmark measures request latency in an isolated CI environment with a small synthetic dataset. It is not a sustained workload of 100 active users, a production capacity guarantee or a browser response-time measurement. The precise client latency threshold was not available in the inspected requirement summary. No formal compliance claim is made.')
p(d,'The normal test sends requests one at a time. The peak test sends up to 100 requests at once. A benchmark passes when every request returns a successful response. The reported times are measurements rather than proof of a client service-level target.')
sub(d,'B2. Security and data integrity')
p(d,'The baseline passed resident access denial, code verification, invalid booking input, CSV data minimisation and overlap checks. The extended cases include invalid tokens, wrong passwords, non-owner cancellation, simultaneous decisions, direct PostgreSQL overlap constraints and stored audit records. The dependency audit reported zero vulnerabilities on the baseline. This does not establish immunity from security threats.')
table(d,['Control','Evidence'],[('Role and ownership','S08 to S10, S23, X01 to X03, X07 and X08'),('Input validation','U07 to U20, S05, X04 to X06'),('Database integrity','S15 to S20, X09 to X11'),('Export privacy','U01, U02, S24, B07'),('Accessibility','B04, B05, B09. Full WCAG 2.2 AA assessment remains open.')],[55,116])
p(d,'PostgreSQL exclusion constraints and transactional checks protect the booking schedule (PostgreSQL Global Development Group 2026). Full accessibility evaluation requires broader manual and assistive-technology checks (W3C 2023).')
d.add_page_break()
h(d,'Part C. User acceptance testing')
sub(d,'C1. Prior manual observation')
p(d,'The 25 November team demonstration documented room search, pending and approved bookings, cancellation, local account verification and event publication. The original screenshots E02, E04 to E14 support those observations. These were team demonstration checks, not an independently documented reviewer session (MCCBS project team 2026a).')
sub(d,'C2. Reviewer evaluation')
p(d,'Reviewer sessions: pending. The test plan assigns realistic tasks to a resident reviewer and a staff reviewer. Each reviewer completes the tasks without step-by-step coaching, records the result and rates ease of use. Any assistance or unexpected result is recorded.')
table(d,['Reviewer task','Acceptance criterion'],[('Find a room by facility','Correct facility and time filter results'),('Submit and cancel booking','Accurate status and released availability'),('Review a staff request','Approval or rejection persists'),('Manage a closure','Blocked slot is no longer available'),('Export a booking report','CSV opens with expected fields'),('Publish community event','Only approved event appears publicly')],[76,95])
sub(d,'C3. Feedback and closure')
p(d,'Reviewer findings: pending. Record the reviewer, date, task, observed result, rating and feedback in the UAT sheet. Link each reported issue to a defect ID, record the agreed action and repeat the affected test. The technical fixes below predate the reviewer sessions.')
d.add_page_break()
h(d,'Defect log and final evaluation')
defects=[
('D01','Facility filtering missing','Database catalogue and filter added','S03 to S05, B06','Retest passed'),
('D02','Room administration incomplete','Capacity, active status and closure controls','S09 to S19, B07 and B08','Retest passed'),
('D03','Export missing','Staff CSV with privacy controls','U01, U02, S23, S24, B07','Retest passed'),
('D04','Closure selector inaccessible to test locator','Explicit accessible name added','B08, 1 Dec','Retest passed'),
('D05','Frontend API connection mismatch','Local same-origin proxy and retry controls','1 Dec CI, local environment check pending','CI passed'),
('D06','Missing local environment file','Copy template and configure private credentials','User terminal showed missing file','Local retest pending'),
('D07','Booking email delivery incomplete','Optional worker and test transport','U03 to U05, queued notices','Live SMTP pending')]
table(d,['ID','Issue and corrective action','Retest / status'],[(a,b+'. '+c,e+'. '+f) for a,b,c,e,f in defects],[18,91,62])
sub(d,'Release recommendation')
p(d,'The tested core functions meet the observed automated acceptance criteria. Final release approval remains conditional on reviewer feedback, real SMTP receipt, Windows installation confirmation and remaining accessibility and workload criteria. Failed or unexecuted cases must remain visible in the workbook until actual retests establish closure.')
p(d,'Team records: the accompanying record contains the available Week 6 topics and the Week 7 meeting form. Attendance, decisions and actual contribution shares are subject to member confirmation.')
d.add_page_break()
h(d,'References and reproducibility')
for ref in [
'MCCBS project team 2026a, Portfolio Task 3 implementation report and screenshot evidence, Australian Institute of Higher Education, 25 November, unpublished assessment documents.',
'MCCBS project team 2026b, Application CI run, GitHub, 1 December 2026, '+base+'/actions/runs/46587583250',
'MCCBS project team 2026c, Chromium regression run, GitHub, 1 December 2026, '+base+'/actions/runs/46587583261',
'MCCBS project team 2026d, Task 4 evaluation scripts and results, GitHub, '+base+'/tree/feature/a3-final-readiness/backend/test',
'PostgreSQL Global Development Group 2026, PostgreSQL 18 documentation: constraints, https://www.postgresql.org/docs/18/ddl-constraints.html',
'W3C 2023, Web Content Accessibility Guidelines (WCAG) 2.2, https://www.w3.org/TR/WCAG22/'
]:p(d,ref)
if newlink:p(d,'Task 4 evaluation workflow: '+newlink)
sub(d,'Reproduction procedure')
p(d,'Use a fresh test database, not the live demonstration database. Apply database/schema.sql and seed with private test credentials. Start the backend and run npm test, npm run smoke and node test/verify.integration.js from backend. For the Task 4 script set TASK4_TEST_DATABASE=true, use development mode and disable SMTP and booking email. Run node test/task4.evaluation.js. The script saves a machine-readable result file. Browser evidence is generated by the repository Chromium workflow.')
p(d,'Source branch: '+base+'/tree/feature/a3-final-readiness')
save(d,'BISY3008_Task4_Testing_Report.docx')

u=doc('Task 4: Reviewer and Team Records','MCCBS | UAT, weekly minutes and contribution confirmation')
h(u,'1. User acceptance testing')
p(u,'Use test accounts and future dates. Give reviewers the task and expected outcome. Record any assistance. Use 1 for very difficult and 5 for very easy.')
for role, tasks in [('Resident reviewer',[('UA01','Find a room using Kitchen and a future time'),('UA02','Submit a booking and cancel an eligible request'),('UA06a','Submit a community event for review')]),('Staff reviewer',[('UA03','Approve or reject a pending booking'),('UA04','Block a room at a future time and verify availability'),('UA05','Export and open a booking CSV'),('UA06b','Approve an event and check the public listing')])]:
    sub(u,role)
    p(u,'Reviewer identifier: __________________  Date: ______________')
    p(u,'Environment / revision: ____________________________________')
    table(u,['Task','Observed result / assistance','Result'],[(i+' '+t,'','') for i,t in tasks],[72,66,33])
    p(u,'Result: Pass, Fail or Not run')
    p(u,'Ease of use (1 to 5): ____   Clarity of feedback (1 to 5): ____')
    p(u,'What worked well: _________________________________________')
    p(u,'Suggested improvement: ____________________________________')
    p(u,'Reviewer confirmation: ______________________________________')
    u.add_page_break()
h(u,'UAT findings and acceptance')
table(u,['Reviewer / task','Feedback / defect ID','Action / retest'],[('','',''),('','',''),('','','')],[47,65,59])
p(u,'Overall decision: Accepted / Accepted with conditions / Not accepted')
p(u,'Conditions and remaining actions: _____________________________')
p(u,'Confirmed by and date: _____________________________________')
u.add_page_break()
h(u,'2. Weekly meeting record')
p(u,'The available Week 6 record lists 22 and 24 November 2026, 8:00 to 10:00 PM, covering responsive interface and events, followed by testing and submission. These topics are reconstructed from the earlier record. Actual attendance, decisions and allocations require confirmation.')
table(u,['Date','Recorded topic','Confirmation'],[('22 Nov 2026','Responsive interface and events','Pending'),('24 Nov 2026','Testing and submission','Pending')],[45,95,31])
sub(u,'Week 7 meeting minutes')
p(u,'Actual date, time and location: _______________________________')
p(u,'Chair and recorder: _________________________________________')
p(u,'Present / apologies: _________________________________________')
p(u,'Discussion and decisions: ____________________________________')
p(u,'___________________________________________________________')
table(u,['Action agreed','Responsible member','Due / status'],[('','',''),('','',''),('','','')],[78,55,38])
sub(u,'Evidence to review')
p(u,'1 December CI results, Task 4 extension, UAT reviewer forms, defects D01 to D07 and final submission requirements.')
u.add_page_break()
h(u,'3. Contribution breakdown')
p(u,'The following workstreams are the proposed allocations from the existing team record. They do not establish individual authorship or actual effort. Each member must confirm the tasks completed, percentage and supporting evidence. Enter an agreed total of 100 percent.')
table(u,['Member and ID','Proposed workstream','Actual share / evidence'],[(name+'\n'+sid,role,'Pending confirmation') for name,sid,role in members],[58,72,41])
p(u,'Group confirmation date: _____________________________________')
p(u,'Member acknowledgements: __________________________________')
save(u,'BISY3008_Task4_UAT_and_Team_Record.docx')

wb=Workbook();ws=wb.active;ws.title='Summary'
summary=[['Metric','Value'],['Baseline checks',74],['Extension checks',len(data['results'])],['Total functional checks',len(rows)],['Passed',passed],['Failed',failed],['Pending human UAT','Not run'],['Baseline application',base+'/actions/runs/46587583250'],['Baseline browser',base+'/actions/runs/46587583261'],['Task 4 run',newlink],['Baseline revision','6805e6d8d26a4fa79ba81ed2abb76fd5a42699cc'],['Task 4 revision',commit]]
for x in summary:ws.append(x)
def sheet(name,headers,values,widths):
    w=wb.create_sheet(name);w.append(headers)
    for v in values:w.append(v)
    for i,width in enumerate(widths,1):w.column_dimensions[get_column_letter(i)].width=width
    return w
sheet('Execution',['ID','Requirement','Level','Type','Scenario','Expected','Actual','Result','Evidence','Date'],[[x[k] for k in ['id','req','level','kind','scenario','expected','actual','status','evidence','date']] for x in rows],[12,22,24,18,47,50,50,14,62,23])
sheet('Benchmarks',['Scenario','Concurrent requests','Requests','Successes','p50 ms','p95 ms','Max ms','Elapsed ms','Req per sec','Result','Evidence'],[['Baseline room search',100,100,100,None,78,79,89,None,'Pass',base+'/actions/runs/46587583250']]+[[x[k] for k in ['name','concurrency','count','success','p50','p95','max','elapsed','rps','status']]+[newlink] for x in bench],[30,20,15,15,15,15,15,15,15,15,62])
sheet('Defects',['ID','Issue','Correction','Retest evidence','Status'],defects,[12,46,58,48,30])
sheet('UAT',['ID','Role','Task','Expected','Actual','Result','Ease 1-5','Reviewer','Date','Feedback / action'],[
['UA01','Resident','Find room by facility','Matching room displayed','','Not run','','','',''],
['UA02','Resident','Submit and cancel booking','Pending and cancelled statuses','','Not run','','','',''],
['UA03','Staff','Decide booking','Decision saved','','Not run','','','',''],
['UA04','Staff','Block room time','Blocked slot excluded','','Not run','','','',''],
['UA05','Staff','Export booking report','CSV with expected fields','','Not run','','','',''],
['UA06','Resident / staff','Event moderation','Approved event only','','Not run','','','','']
],[12,20,34,45,45,15,15,25,18,48])
sheet('Contributions',['Student','ID','Proposed responsibility','Actual contribution %','Evidence','Confirmation'],[[n,i,a,None,'','Pending'] for n,i,a in members],[37,14,65,23,50,25])
ws.column_dimensions['A'].width=40;ws.column_dimensions['B'].width=90
ws['B4']='=COUNTA(Execution!A2:A500)'
ws['B5']='=COUNTIF(Execution!H2:H500,"Pass")'
ws['B6']='=COUNTIF(Execution!H2:H500,"Fail")'
ws['B7']='=COUNTIF(UAT!F2:F100,"Not run")'
ws['A7']='UAT tasks not run'
ws.append(['Automated pass rate','=IFERROR(B5/B4,0)'])
ws['B13'].number_format='0.0%'
ws.append(['UAT tasks passed','=COUNTIF(UAT!F2:F100,"Pass")'])
ws.append(['UAT tasks failed','=COUNTIF(UAT!F2:F100,"Fail")'])
ws.append(['Confirmed contribution total','=SUM(Contributions!D2:D6)'])
ws.append(['Contribution check','=IF(COUNT(Contributions!D2:D6)<5,"Pending",IF(B16=100,"Complete","Check total"))'])
coverage=[]
for i in range(1,13):
    req=f'FR-{i:02d}'
    matches=[x for x in rows if req in x['req'].split(', ')]
    ids=', '.join(x['id'] for x in matches)
    note='Real mailbox delivery not verified' if i==11 else 'Observed automated checks only'
    coverage.append([req,len(matches),sum(x['status']=='Pass' for x in matches),sum(x['status']=='Fail' for x in matches),ids,note])
sheet('Requirement coverage',['Requirement','Tests','Pass','Fail','Test IDs','Acceptance boundary'],coverage,[20,13,13,13,85,50])
uat=wb['UAT']
uat['A7']='UA06a'
uat['B7']='Resident'
uat['C7']='Submit community event'
uat['D7']='Pending event visible to staff'
uat.append(['UA06b','Staff','Approve community event','Approved event appears publicly','','Not run','','','',''])
for sheetname,col,values in [('UAT','F','Pass,Fail,Not run'),('Contributions','F','Pending,Confirmed')]:
    w=wb[sheetname]
    dv=DataValidation(type='list',formula1='"'+values+'"',allow_blank=True)
    dv.error='Select a listed status.'
    dv.showErrorMessage=True
    w.add_data_validation(dv)
    dv.add(f'{col}2:{col}100')
dv=DataValidation(type='whole',operator='between',formula1=1,formula2=5,allow_blank=True)
dv.showErrorMessage=True
uat.add_data_validation(dv)
dv.add('G2:G100')
dv=DataValidation(type='decimal',operator='between',formula1=0,formula2=100,allow_blank=True)
dv.showErrorMessage=True
wb['Contributions'].add_data_validation(dv)
dv.add('D2:D6')
sheet('UAT actions',['Defect ID','Reviewer / task','Feedback','Priority','Agreed action','Owner','Retest date','Retest result','Evidence'],[],[15,28,48,16,48,25,20,20,45])
sheet('Evidence index',['Evidence','Date','URL'],[
['Baseline application and integration','1 Dec 2026 UTC',base+'/actions/runs/46587583250'],
['Baseline browser regression','1 Dec 2026 UTC',base+'/actions/runs/46587583261'],
['Task 4 extension','Execution date',newlink],
['Task 4 tracking issue','Current',base+'/issues/16'],
['Task 4 test source','Current',base+'/blob/feature/a3-final-readiness/backend/test/task4.evaluation.js']
],[40,24,100])
for w in wb:
    w.freeze_panes='B2';w.auto_filter.ref=w.dimensions
    w.sheet_view.showGridLines=False
    for cell in w[1]:
        cell.font=Font(name='Arial',bold=True,color='FFFFFF',size=11);cell.fill=PatternFill('solid',fgColor='333333');cell.alignment=Alignment(wrap_text=True,vertical='center')
    w.row_dimensions[1].height=30
    for row in w.iter_rows(min_row=2):
        for cell in row:
            cell.font=Font(name='Arial',size=11,color='000000');cell.alignment=Alignment(vertical='top',wrap_text=True)
            if cell.row%2==0:cell.fill=PatternFill('solid',fgColor='F2F2F2')
            if isinstance(cell.value,str) and cell.value.startswith('https://'):cell.hyperlink=cell.value
        w.row_dimensions[row[0].row].height=58 if w.title=='Execution' else 48
for name,col in [('Execution','H'),('UAT','F')]:
    w=wb[name]
    for label,fill in [('Pass','E6E6E6'),('Fail','C0C0C0'),('Not run','F2F2F2')]:
        w.conditional_formatting.add(f'{col}2:{col}500',FormulaRule(formula=[f'{col}2="{label}"'],fill=PatternFill('solid',fgColor=fill)))
wb.save(out/'BISY3008_Task4_Test_Execution_Matrix.xlsx')
with (out/'Task4_Execution.csv').open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.DictWriter(f,fieldnames=['id','req','level','kind','scenario','expected','actual','status','evidence','date']);writer.writeheader();writer.writerows(rows)
(out/'Task4_Extended_Results.json').write_text(json.dumps(data,indent=2))
(out/'Submission_Checklist.txt').write_text("BISY3008 Portfolio Task 4\n1. Check the report and execution workbook.\n2. Complete resident and staff reviewer records.\n3. Record feedback, agreed actions and retests.\n4. Confirm weekly minutes and actual contributions.\n5. Update Part C of the report to match confirmed UAT findings.\n6. Submit the report, matrix, completed reviewer and team records and repository link.\nRepository: "+base+'/tree/feature/a3-final-readiness\n')
print('Created report, workbook, reviewer record and machine-readable results.')
