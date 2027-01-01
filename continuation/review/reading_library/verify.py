"""Reconcile private reading metadata. Does not retrieve or interpret article text."""
import csv
from pathlib import Path
import re
from datetime import date
from argparse import ArgumentParser

ROOT = Path(__file__).resolve().parent
PRIMARY = ROOT.parent / 'primary'
ORIGINAL = ROOT.parents[2] / 'registry' / 'sources.csv'


def read(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def clean_doi(value):
    return re.sub(r'^https?://(?:dx\.)?doi\.org/|^doi:\s*', '', value.strip().casefold())


def title(value):
    return ' '.join(re.findall(r'\w+', value.casefold()))


def signatures(r):
    pairs = [('title', title(r['title'])), ('pmid',r['pmid']), ('pmcid',r.get('pmcid','')),
             ('doi',clean_doi(r['doi'])), ('doi',clean_doi(r.get('provisional_doi','')))]
    return {pair for pair in pairs if pair[1]}


def check(rows):
    base = read(PRIMARY / 'register.csv')
    old = read(ORIGINAL)
    known = (PRIMARY/'leads.bib').read_text(encoding='utf-8')
    seen = set()
    for r in rows:
        ids = signatures(r) | {('key',r['key'])}
        if ids & seen:
            raise ValueError('Duplicate identifier or title: '+r['key'])
        seen.update(ids)
        if r['online_date']:
            date.fromisoformat(r['online_date'])
        if bool(r['provisional_doi']) == bool(r['doi']):
            raise ValueError('Check DOI status for '+r['key'])
        if r['pmid'] and r['metadata_url'] != f"https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}/":
            raise ValueError('PMID mismatch')
        if any(signatures(previous) & ids for previous in old):
            raise ValueError('Overlap with original register')
        hits = [previous for previous in base if signatures(previous) & ids]
        if r['role']=='lead':
            if len(hits)!=1 or not signatures(hits[0]) == signatures(r):
                raise ValueError('Lead identity mismatch: '+r['key'])
            src = hits[0]
            if (src['candidate'],src['pilot'],src['indexed_year'])!=(r['candidate'],r['pilot'],r['year']):
                raise ValueError('Routing mismatch')
            prior_key = f"lead{src['candidate']}pm{src['pmid']}"
            if prior_key!=r['key'] or ('@article{'+prior_key+',') not in known:
                raise ValueError('Lead key mismatch')
        elif hits:
            raise ValueError('Duplicate comparator')
    return len(base),len(old)


def tex(s):
    return s.replace('&',r'\&').replace('ü',r'{\"u}')


def export(rows):
    lines=['% Private reading index. Check the version, notice status and terms before citation.','']
    for r in rows:
        fields = {'author': tex(r['authors']), 'title': '{'+tex(r['title'])+'}'}
        fields['booktitle' if r['type']=='inproceedings' else 'journal']=tex(r['venue'])
        fields.update(year=r['year'],volume=r['volume'],number=r['issue'],pages=r['pages'].replace('-','--'),
                      eid=r['article_number'],doi=r['doi'],pmid=r['pmid'],pmcid=r['pmcid'],
                      url=('https://doi.org/'+r['doi']) if r['doi'] else r['evidence_url'])
        if r['role']=='watch':
            fields['note']='Discovery record only. Article '+r['article_number']+'. Full text not evaluated.'
        elif r['key']=='leadD02pm41048154':
            fields['note']='Online ahead of print, 6 October 2025. Final issue and pages unconfirmed.'
        elif r['key']=='IserBlocking2008':
            fields['note']='Proceedings record. DOI withheld pending publisher confirmation.'
        lines.append('@'+r['type']+'{'+r['key']+',')
        for k,v in fields.items():
            if v:
                lines.append(f'  {k:<9} = {{{v}}},')
        lines.extend(['}', ''])
    return '\n'.join(lines).encode('ascii')


def outputs():
    rows = read(ROOT/'library.csv')
    check(rows)
    return {name+'.bib': export([r for r in rows if r['role'] in roles])
            for name,roles in [('library',{'lead','comparator'}),('comparators',{'comparator'}),('watch',{'watch'})]}


if __name__=='__main__':
    parser = ArgumentParser()
    parser.add_argument('--new',type=Path,help='Unused output folder for fresh BibTeX copies')
    dest=parser.parse_args().new
    data=outputs()
    if dest:
        dest.mkdir(exist_ok=False)
    for name,b in data.items():
        if dest:
            (dest/name).write_bytes(b)
        elif (ROOT/name).read_bytes()!=b:
            raise ValueError('Unreconciled export: '+name)
    print('Identifiers reconciled. Three BibTeX views checked or created.')
