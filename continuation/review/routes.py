"""Shared technical review mapping. Not a signoff system."""
routes={
'systems':('A01 A02 A03 E05 F04 G01 G02 G03 G05 G06 G07 G08 G10 G11 G13','Publisher AI restrictions, human control of code, unknown journal-specific limits'),
'informatics':('B01 B02 B03 B04 B05 D03 D04 F01 G16 G18','Research contribution, version and AI history, disclosures and data rights, no public code permission'),
'access':('D01 D02 G09 G15','Decision relevance, population and unit, precise provenance and dissemination, quote and approvals'),
'management':('A04 G14 A06 G12','Real workforce or implementation evidence, prior versions and outlet-specific eligibility'),
'devices':('E01 E02 E03 E04','Independent engineering benchmark, disclosure and template checks, article-specific charges'),
'cambridge':('C01 C02 C03 C05 F03','Target-specific evidence, AI and anonymity review, verified rights and funding'),
'other':('A07 G17 A05 F02 G04 C04 G19 G20','Use the article-specific hold and alternative review in policy_other')
}
def locate(i):
    (group,)=tuple(g for g,(ids,issue) in routes.items() if i in ids.split())
    return 'policy_'+group+'/README.md'
def blocker(i):
    if i in ('C04','G19'):return 'Historical conference route excluded from journal counts. Evaluate journal alternative before drafting.'
    if i in ('A05','F02','G04'):return 'Confirm original input authorship and compliance with SMDM restrictions on prompt-generated work.'
    if i in ('A07','G17'):return 'Separate learning effects from scoring reliability. No assessed learners or independent ratings. Confirm AI scope.'
    if i=='G20':return 'No authorized human replication or access plan. QI01 component only.'
    return next(issue for ids,issue in routes.values() if i in ids.split())
