"""Build the learner and facilitator booklets locally, using built-in Type 1 faces."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth
root=Path(__file__).resolve().parent
D=root/'output/pdf'
D.mkdir(parents=True,exist_ok=True)
ink='#153344';muted='#465F69';teal='#006859';ochre='#904C21';rule='#BDCDD0';light='#E8F4F1'
B='Helvetica-Bold';S='Helvetica';T='Times-Roman'
def open_pdf(name,title):
    global c
    c=canvas.Canvas(str(D/name),pagesize=(612,792),invariant=1,pageCompression=1)
    c.setTitle(title)
    c.setAuthor('')
    c.setSubject('Private administrative research practice. No learner outcomes recorded.')
def fill(color):c.setFillColor(HexColor(color))
def label(x,y,t,size=11,font=S,color=ink,edge=568):
    fill(color);c.setFont(font,size)
    assert x+stringWidth(t,font,size)<=edge+.25,(x,y,t)
    c.drawString(x,792-y,t)
def line(x,y,x2,y2,color=rule,weight=.7):
    c.setStrokeColor(HexColor(color));c.setLineWidth(weight);c.line(x,792-y,x2,792-y2)
def box(x,y,w,h,col):
    fill(col);c.rect(x,792-y-h,w,h,fill=1,stroke=0)
def wrap(y,text,sz=11.5,dy=16,width=511,x=48,color=ink,font=S,maxrows=5):
    lines=simpleSplit(text,font,sz,width)
    assert len(lines)<=maxrows,(y,lines)
    for t in lines:
        label(x,y,t,sz,font,color);y+=dy
    return y
def header(no,title,code,kind='PRACTICE',count=4):
    col=ochre if kind=='INSTRUCTOR' else teal
    label(48,41,'HEALTHCARE RESEARCH     /     '+kind,9,B,col)
    label(465,41,'PRIVATE     '+str(no).zfill(2)+'  /  '+str(count).zfill(2),9,B,muted)
    line(48,53,564,53,col,1.4)
    label(48,82,code,10,B,col)
    label(48,121,title,29,T)
def foot(ref):
    line(48,735,564,735)
    label(48,753,ref,8.4,S,muted)
    label(48,767,'Keep work private. Use only the supplied values. No individual assessment or signoff.',8,S,muted)
    c.showPage()
def table(y,widths,rows,step=28,shade=True):
    assert sum(widths)==516
    for k,row in enumerate(rows):
        assert len(widths)==len(row)
        if k==0:box(48,y,516,step,ink)
        elif k%2==0 and shade:box(48,y,516,step,'#F2F6F6')
        left=48
        for j,(w,txt) in enumerate(zip(widths,row)):
            label(left+8,y+step/2+3.5,txt,9.6 if k==0 else 10.6,B if k==0 or not j else S,'#FFFFFF' if k==0 else ink,left+w-5)
            if k and j:line(left,y,left,y+step,'#D9E4E3',.45)
            left+=w
        y+=step;line(48,y,564,y,rule,.45)
    return y
def question(y,n,title,prompt,nlines):
    label(48,y,str(n).zfill(2),10,B,teal)
    label(78,y,title,12.8,B)
    end=wrap(y+19,prompt,11,15,480,78,muted,maxrows=3)
    for i in range(nlines):line(78,end+12+i*23,564,end+12+i*23)
    return end+12+(nlines-1)*23
def defend(title,text):
    box(48,647,516,70,light);box(48,647,3,70,teal)
    label(62,666,title,9.5,B,teal)
    wrap(683,text,10.6,13,488,62,ink,maxrows=3)
def learner():
    open_pdf('Four-decisions.pdf','Four decisions | Independent practice')
    header(1,'Was the wait longer than an hour?','01     /     VISIT LOGS       +       PE-02')
    wrap(151,'The clinic flags waits over 60 minutes. A desk task takes 6 minutes and a review takes 12. Waiting is elapsed time less those two tasks. Each recorded time is the start of a 15-minute block. For example, 180 represents any whole minute from 180 to 194.',maxrows=3)
    table(208,[126,72,81,79,79,79],[['Visit 38, day 2','Arrival','Desk start','Desk end','Review','Exit'],['Recorded','180','240','255','255','270'],['Shortest wait','','','','',''],['Longest wait','','','','','']],31)
    label(48,351,'Review means the start of the review. The desk must finish before review or at its start.',10,S,muted)
    assert question(389,1,'Compute the dashboard value.','Use the recorded times as if they were exact. Would the dashboard flag the visit?',2)<486
    assert question(497,2,'Test the decision.','Fill the blank rows above. Can you find a third timeline with exactly an hour of waiting? Which label should a reviewer assign from the log alone?',3)<640
    defend('DEFEND YOUR ANSWER   /   60 SECONDS','Another visit has desk starts at 45 and 59. Should two entries with the same visit ID, desk code and 15-minute block be merged? Explain which field you would request.')
    foot('Fictional schedule   /   PE-02 and G06   /   Two reviewers, clustered appointments, desk reentry')
    header(2,'Who gets the final unit?','02     /     STOCKROOM       +       SC-01')
    wrap(151,'Start day 59 with four units. No deliveries arrive. Each day serve morning requests using stock above four, then serve afternoon requests from what remains. Under Carry, unmet requests expire at their deadline. Unused stock rolls over.',maxrows=3)
    wrap(212,'Under Return, let morning requests wait for withheld stock until the afternoon closes. Give any unused units to those requests before rolling stock over. Nobody waits overnight.',maxrows=3)
    table(261,[96,52,77,77,76,76,62],[['Rule','Day','AM asks','PM asks','AM lost','PM lost','End'],['Carry','59','10','3','','',''],['Carry','60','12','3','','',''],['Return','59','10','3','','',''],['Return','60','12','3','','','']],30)
    assert question(452,1,'Balance each day.','Fill all eight loss counts and four closing stocks. How many units were served in total under each rule? Track the same unit into tomorrow.',1)<540
    assert question(550,2,'Explain a hidden cost.','How many morning requests can wait for withheld units on day 59 under Return? How many of them still fail after waiting?',1)<635
    defend('DEFEND YOUR ANSWER   /   60 SECONDS','If two plans meet the same overall target, what other measures should a manager ask for? Name one assumption about the morning deadline that only the service owner can confirm.')
    foot('Fictional season 22   /   SC-01 and G01   /   The same requests and receipts apply to both rules.')
    header(3,'Who had a chance to log in?','03     /     ACCESS       +       PH-02')
    wrap(151,'In a published DC neurology study, activation meant at least one login by the date of extraction. The two wards below have the highest and lowest median area incomes. Individual incomes and invitation counts are unknown.',maxrows=3)
    table(209,[80,140,82,90,124],[['Ward','Median income','Patients','Active','Active share'],['3','$142,000','2,831','2,285',''],['8','$51,000','2,660','1,351','']],31)
    assert question(341,1,'Compute the gap.','Fill both shares. Subtract ward 8 from ward 3. Express the result in percentage points.',1)<421
    assert question(432,2,'Try a different denominator.','Suppose every active person had a usable opportunity, including self-service. Give all 2,831 patients in ward 3 an opportunity. For ward 8, try 1,650 and then 1,676. Compute both gaps among people with opportunity. Does the direction survive?',3)<631
    defend('DEFEND YOUR ANSWER   /   60 SECONDS','An administrator says higher-income patients accepted invitations more often. Identify two facts the table cannot establish. Propose one additional measure.')
    foot('Public aggregates   /   Streicher, Journal of Medical Internet Research (2026), Table 4   /   doi.org/10.2196/98695')
    header(4,'Did the correction take effect?','04     /     INTERRUPTED SAVE       +       EX-03')
    wrap(151,'The intended tray is Gold. Access changes after an interruption. You have six actions. Inspect must come first and shows both state and tray. A saved Gold must stay saved. To edit a saved Blue, first use Undo to reopen it as a draft.',maxrows=3)
    wrap(211,'Each command costs one action. Set Gold changes a draft. Review must follow any edit. Save requires a reviewed Gold draft. Finish requires a saved Gold. Record the shortest legal sequence for each start. No retries or hidden feedback.',maxrows=3)
    table(271,[115,341,60],[['Start','Commands in order','Count'],['Draft Gold','',''],['Draft Blue','',''],['Saved Gold','',''],['Saved Blue','','']],35)
    assert question(484,1,'Remove one control.','Which start cannot be safely completed in five actions? What if Undo is available only through a route that has stopped working?',2)<591
    label(48,614,'Next, hide the state and show only the tray. List the two possibilities when you see Gold.',10.6,S,muted)
    defend('DEFEND YOUR ANSWER   /   60 SECONDS','Can an operator safely finish from the tray value alone? Explain what a later correction cannot undo. Identify one feature that could make the state easier to verify.')
    foot('Fictional control exercise   /   EX-03 and G19   /   No microphone, device test or real entry is involved.')
    c.save()
def key():
    open_pdf('Facilitator-key.pdf','Four decisions | Facilitator key')
    header(1,'Evidence before the verdict','DISCUSSION GUIDE     /     CASES 01 AND 02','INSTRUCTOR',2)
    label(48,158,'01    Visit logs',14,B,ochre)
    wrap(181,'The dashboard subtracts 18 from 270 minus 180 and gets 72. The desk start can be 249 to 254. Review can begin at 258 to 269, after desk completion. All three rows below produce the same stored times.',maxrows=3)
    table(232,[114,69,79,76,68,55,55],[['Timeline','Arrival','Desk start','Desk end','Review','Exit','Wait'],['Shortest','194','249','255','258','270','58'],['Original','194','253','259','260','272','60'],['Longest','180','249','255','269','281','83']],26)
    wrap(362,'Mark the flag uncertain. A wait of exactly 60 does not exceed the threshold. The two desk starts at 45 and 59 both map to 45. Keep an encounter ID, a stage instance and an event type so that a valid return is retained.',maxrows=3)
    line(48,423,564,423)
    label(48,453,'02    Stockroom',14,B,ochre)
    table(472,[125,63,75,85,85,83],[['Rule','Day','Start','AM lost','PM lost','End'],['Carry','59','4','10','0','1'],['Carry','60','1','12','2','0'],['Return','59','4','9','0','0'],['Return','60','0','12','3','0']],25)
    wrap(622,'Each rule serves four requests and misses 24 over the two days. On day 59, four morning requests can wait. One succeeds, and three fail later. The unit used to serve that one morning request would otherwise have served an afternoon request on day 60.',maxrows=4)
    wrap(688,'Ask for both desks’ separate totals and the number of delayed refusals. A person authorized to change the morning promise must decide whether waiting is acceptable.',11,15,516,48,muted,maxrows=2)
    foot('Source checks   /   PE-02 day 2 visit 38 and day 19 visit 6   /   SC-01 split-90, season 22, days 59 and 60')
    header(2,'What information is missing?','DISCUSSION GUIDE     /     CASES 03 AND 04','INSTRUCTOR',2)
    label(48,158,'03    Portal access',14,B,ochre)
    wrap(181,'Use all patients first. Keep the active counts fixed when changing the number with an opportunity. The final two rows are hypothetical. The study did not establish either denominator.',maxrows=3)
    table(232,[189,113,113,101],[['Comparison','Ward 3','Ward 8','Gap in points'],['All patients','2,285 / 2,831','1,351 / 2,660','+29.92'],['Opportunity assumed','2,285 / 2,831','1,351 / 1,650','-1.17'],['Opportunity assumed','2,285 / 2,831','1,351 / 1,676','+0.10']],27)
    wrap(364,'The full shares are 80.71% and 50.79%. The areas have different median incomes, but the study cannot assign income to an individual. The counts do not identify delivery or acceptance of an invitation. Measure verified delivery separately from self-service.',maxrows=3)
    line(48,422,564,422)
    label(48,451,'04    Interrupted save',14,B,ochre)
    table(468,[115,341,60],[['Start','Shortest protected sequence','Count'],['Draft Gold','Inspect, Review, Save, Finish','4'],['Draft Blue','Inspect, Set Gold, Review, Save, Finish','5'],['Saved Gold','Inspect, Finish','2'],['Saved Blue','Inspect, Undo, Set Gold, Review, Save, Finish','6']],26)
    wrap(625,'Saved Blue requires six actions and reachable Undo. Without either, hold the correction and flag it for help. Gold alone may be pending or saved. A read-only status check can distinguish the two. Correcting an entry cannot undo earlier exposure.',maxrows=4)
    wrap(690,'Ask for a legal sequence, evidence available at each step and one missing fact. Keep any feedback separate from the first attempt. No score is inferred.',11,15,516,48,muted,maxrows=2)
    foot('Source checks   /   Streicher (2026), Table 4, doi.org/10.2196/98695   /   EX-03 protected six-action exercise')
    c.save()
if __name__=='__main__':
    learner()
    key()
