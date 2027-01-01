"""Read only the archived public metadata projection. No live requests."""
from collections import Counter
import json
from urllib.parse import parse_qs, urlsplit
import sys

from audit_c04 import HERE, SCREEN, require, read, tsv, frozen

REVIEW = {
    '42288698': ('exclude', 'Alphabet images and sign recognition. No decision after detection in abstract.'),
    '41571746': ('exclude', 'Emotion classification. No confirmation endpoint in abstract.'),
    '41915902': ('retain methods', 'Vocal switch game distinguishes intentional and unintended inputs. See Figures 3 and 4.'),
    '40833802': ('exclude', 'Transliteration into Braille. Different task.'),
    '36679717': ('exclude', 'Radio-based alphabet classifier. Abstract reports recognition across domains.'),
    '34866955': ('exclude', 'Corrected smartphone accessibility review. Secondary evidence.'),
    '32698482': ('exclude', 'Contactless sign classification. Recognition accuracy alone.'),
    '33198083': ('context', 'Hand gesture game. No post-selection response split in abstract.'),
    '35776428': ('exclude', 'Scoping review of smartphone support. Secondary evidence.'),
    '24796438': ('context', 'Leisure and communication activities. No error denominator in abstract.'),
    '32100583': ('context', 'Gaze feedback and choice accuracy. No independent approval rate in abstract.'),
    '30646915': ('retain methods', 'Explicit selection, confirmation and return paths in simulated tasks. See Figure 3.'),
}
RELATED = {'35237390': ('10.1155/2022/3978627', 'Retraction in', '38125707'),
           '34866955': ('10.2147/opto.s336361', 'Erratum in', '34916864')}


def fetch_saved():
    return json.loads(SCREEN.read_text()), json.loads((HERE/'expanded.json').read_text())


def inspect(prior, current):
    require(current['endpoint'] == prior['url'].replace('pageSize=12', 'pageSize=100'), 'query changed')
    req = parse_qs(urlsplit(current['endpoint']).query)
    require(req['query'] == [current['request']['queryString']] and
            req['pageSize'] == ['100'] and current['request']['pageSize'] == 100 and
            current['http_status'] == 200, 'request metadata')
    first, rows = prior['records'], current['records']
    pmids = Counter(r['pmid'] for r in rows)
    require(len(first) == 12 and len(rows) == prior['hits'] == current['hits'] == 43, 'coverage')
    require(len(pmids) == len(rows) and all(pmids), 'duplicate PMID')
    require(len({r['doi'].lower() for r in rows}) == 43, 'duplicate DOI')
    for old, new in zip(first, rows):
        require(all(old[k] == new[k] for k in ['pmid','doi','title','links','has_abstract'])
                and old['pubTypeList']['pubType'] == new['types']
                and old['pubYear'] == new['year'], 'prefix mismatch')
    reverse = {r['pmid']: r['doi'] for r in read(HERE/'notice.tsv')}
    output = []
    for pos, row in enumerate(rows, 1):
        p = row['pmid']
        require(row['source'] == 'MED', p)
        if p in reverse:
            doi, event, notice = reverse[p], 'Retraction in', '41640236'
        elif p in RELATED:
            doi, event, notice = RELATED[p]
        else:
            doi, event, notice = row['doi'], 'none returned', 'none'
        links = [{'source':'MED','type':event,'id':notice}] if notice != 'none' else []
        require(row['links'] == links and row['doi'].lower() == doi.lower(), 'notice mismatch '+p)
        require(('Retracted Publication' in row['types']) == (event == 'Retraction in'), 'status '+p)
        if event == 'Retraction in':
            action, reason = 'exclude retracted', 'Forward and reverse notice identifiers agree.'
        else:
            require(row['has_abstract'] and p in REVIEW, 'unknown record')
            action, reason = REVIEW[p]
        output.append([pos, p, 'original' if pos <= 12 else 'additional', event, notice,
                       action, reason, 'https://pubmed.ncbi.nlm.nih.gov/'+p+'/'])
    return tsv('rank pmid page relation notice_pmid decision rationale record', output)


if __name__ == '__main__':
    frozen()
    require(sys.argv[1:] in ([], ['--save']), 'usage: python3 -B expand.py [--save]')
    report = inspect(*fetch_saved())
    path = HERE/'review.tsv'
    if sys.argv[1:]:
        path.write_bytes(report)
    else:
        require(path.read_bytes() == report, 'review changed')
    print('All 43 unique MED records mapped. First 12 verified. Added 31.')
    print(Counter(r['decision'] for r in read(path)))
