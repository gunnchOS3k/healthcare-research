"""A paper workspace. No form data, signing, application or automatic URL actions."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'learning/rounds'))
import print_cases as p
from print_cases import label,box,line,wrap,teal,ochre,muted,B,S,T,ink,light
CHC='https://www.chc1.com/what-we-do/training-the-next-generation/administrative-fellowship/'
LEE='https://jobs.leehealth.org/admin-fellowship.html'
def header(n,title,subtitle):
    label(46,40,'ADMINISTRATIVE FELLOWSHIPS    /    2027',9.5,B,teal)
    label(468,40,'PRIVATE    0'+str(n)+'  /  03',9.5,B,muted)
    line(46,53,566,53,teal,1.4)
    label(46,93,title,31,T)
    label(47,116,subtitle,11,S,muted)
def link(x,y,name,url):
    text=name+'   >'
    label(x,y,text,10,B,teal)
    end=x+p.stringWidth(text,B,10)
    line(x,y+3,end,y+3,teal,.6)
    p.c.linkURL(url,(x,792-y-6,end,792-y+12),relative=0,thickness=0)
def footer(n):
    line(46,738,566,738)
    label(46,757,'Program pages checked 1 January 2027. Recheck current instructions before relying on these notes.',9.25,S,muted)
    p.c.showPage()
def task(y,title,body,space=2):
    label(47,y,title,13,B,ink)
    y=wrap(y+20,body,11.2,15.8,518,maxrows=4,color=muted)
    for j in range(space):line(48,y+13+24*j,564,y+13+24*j)
    return y+13+(space-1)*24
def check(y,name,detail):
    p.c.setStrokeColor(p.HexColor(teal));p.c.setLineWidth(.9)
    p.c.rect(48,792-y-1,9,9,stroke=1,fill=0)
    label(66,y,name,10.6,B,edge=207)
    return wrap(y,detail,10.7,14,354,210,maxrows=3)
def make(out):
    p.D=out
    p.open_pdf('January-fellowships.pdf','Two administrative fellowship decisions • January 2027')
    header(1,'Two programs, one deadline','Compare requirements before collecting materials. No eligibility or application status is assumed.')
    box(46,135,520,57,light)
    label(59,157,'29 JANUARY 2027',11,B,teal)
    label(59,177,'Community Health Center, Inc. lists 11:59 p.m. Eastern. Lee Health gives no cutoff time.',11,S)
    label(47,222,'Community Health Center, Inc.',18,T)
    link(459,222,'Official program',CHC)
    label(47,242,'Middletown, Connecticut   /   July through June   /   NAFCAS',10.6,S,muted)
    check(269,'Resume or CV','Choose one current version that you can substantiate.')
    check(292,'Official transcript','An electronic copy is acceptable. Check the master’s conferral date and the listed or related fields.')
    check(330,'Cover letter','Connect your participation goals with the organization’s work.')
    check(353,'AI essay','One single-spaced page. Practice on the next sheet.')
    check(376,'Personal statement','Up to 500 words. Explain your motivation, interest in Moses/Weitzman, mission fit and fellowship and career goals.')
    check(414,'Three recommendations','Choose people who can describe your abilities and the value of the fellowship to your development.')
    line(47,450,563,450)
    label(47,482,'Lee Health',18,T)
    link(459,482,'Official program',LEE)
    label(47,502,'Florida   /   Starts 2 August 2027   /   NAFCAS   /   Rolling screening',10.6,S,muted)
    check(530,'Resume and transcript','Include the graduate transcript copy and a current resume.')
    check(554,'Statement of purpose','Under 800 words. Explain why this program fits and support your qualifications with specific experience.')
    check(592,'Three recommendations','One professional, one academic and a third from either group or a graduate program director.')
    check(631,'Eligibility check','Confirm healthcare experience and degree timing. One section permits completion by the August start. Another describes recent graduates within 18 months. Resolve before assuming eligibility.')
    box(46,685,520,38,'#F7EBDD')
    wrap(701,'Lee requires a complete packet by the receipt deadline. Verify processing time separately. Leave all personal documents and contact details outside the research files.',10.4,13,493,58,ochre,maxrows=2)
    footer(1)
    header(2,'How would you introduce AI?','Community Health Center, Inc.    /    Private rehearsal for the separate one-page essay')
    box(46,136,520,76,light)
    label(59,156,'PRACTICE SCENARIO    /    FICTIONAL',9.5,B,teal)
    wrap(177,'A reporting assistant summarizes weekly appointment delays. The source lists 10 late cases among 50 visits. The summary reports the right numbers, then recommends ignoring delays at 20%. The local exercise says to flag 20% or higher.',11,14.3,490,59,maxrows=3)
    assert task(243,'1    Decide what happens to this report.','Compute the rate and compare the proposed action with the rule. Who can stop release, restore the original and record a correction?')<343
    assert task(356,'2    State the purpose and the boundaries.','Name one administrative problem, one task the tool may assist with and one decision that remains with a person. What would you leave outside the pilot?')<453
    assert task(468,'3    Design a small first test.','Choose an owner, staff training and a manual comparison. Describe the record-system boundary, who checks applicable requirements and how staff can report a problem.')<568
    assert task(581,'4    Explain when to stop or expand.','Specify a denominator, an error that triggers a pause and a check for unequal burden. Explain how an incorrect output reaches a reviewer and gets corrected.')<681
    link(47,712,'Check the official essay prompt',CHC)
    label(260,712,'Use only your own reasoning and verified experience.',10,S,muted)
    footer(2)
    header(3,'What evidence can you defend?','Lee Health    /    Private rehearsal for a statement of purpose under 800 words')
    box(46,136,520,66,light)
    label(59,157,'START WITH A REAL EXPERIENCE',9.5,B,teal)
    wrap(177,'Choose an event you can verify and describe without identifying anyone. A portfolio simulation can demonstrate your reasoning only if you identify it as practice.',11,15,491,59,maxrows=2)
    assert task(233,'1    Why this setting?','Choose a verified feature of the fellowship. Which capability would it help you develop? What would you need to learn from a mentor?')<335
    assert task(348,'2    What did you personally do?','Name the decision, your role, the alternative you considered and the person who had authority to act. Separate what you observed from what you delivered.')<452
    assert task(463,'3    What could someone else verify?','Identify a record or a witness, the time period and the comparison. If no outcome was measured, state the limit and identify a sensible next measure.')<564
    assert task(578,'4    Defend your tradeoff aloud.','Who benefited and who may have waited longer? What would change your recommendation? Practice a one-minute response without reading from your notes.')<680
    link(47,712,'Check the official instructions',LEE)
    label(260,712,'Do not enter confidential details on this sheet.',10,S,muted)
    footer(3)
    p.c.save()
if __name__=='__main__':make(D/'output/pdf')
