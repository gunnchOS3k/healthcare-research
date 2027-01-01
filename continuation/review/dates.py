"""Record notices and distinct date fields for the two year mismatches and the blocked full-text link."""
from xml.etree import ElementTree as ET
from pathlib import Path
import subprocess,json
url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id=24953788,41726443,32284849'
c=ET.fromstring(subprocess.check_output(['curl','-fsSL','--max-time','30',url]))
d={'url':url}
for v in c.findall('PubmedArticle'):
    m=v.find('MedlineCitation');a=m.find('Article')
    d[m.findtext('PMID')]={'title':a.findtext('ArticleTitle'),'volume':a.findtext('Journal/JournalIssue/Volume'),'issue_date':list(a.find('Journal/JournalIssue/PubDate').itertext()),'article_dates':[list(n.itertext()) for n in a.findall('ArticleDate')],'status':v.findtext('PubmedData/PublicationStatus'),'history':[[n.attrib,list(n.itertext())[:3]] for n in v.findall('PubmedData/History/PubMedPubDate')],'notices':[n.attrib for n in m.findall('CommentsCorrectionsList/CommentsCorrections')]}
assert len(d)==4
Path(__file__).with_name('dates.json').write_text(json.dumps(d,indent=2))
for k in list(d)[1:]:print(k,d[k]['volume'],d[k]['issue_date'],d[k]['article_dates'],d[k]['notices'])
