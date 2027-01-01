"""Offline workbook with one independently expandable set of evidence per case."""
from html import escape

HEAD='''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Monthly brief review • 12 cases</title>
<style>
*{box-sizing:border-box}body{font:16px/1.55 system-ui;margin:0;background:#eef3f2;color:#163440}
main{max-width:920px;margin:auto;padding:clamp(10px,3vw,28px)}
header,article{border-radius:16px;padding:clamp(16px,3vw,24px);margin-bottom:15px}
header{background:#103745;color:white}small{letter-spacing:.1em;color:#92e6d2;font-weight:650}
h1{font-size:clamp(23px,4vw,33px);line-height:1.2;margin:.5em 0}h2{font-size:20px;margin:0}
nav{display:flex;flex-wrap:wrap;gap:6px}nav a{padding:6px 11px;text-decoration:none;background:#256070;color:white;border-radius:7px}
article{border:1px solid #cfdddb;background:white;scroll-margin-top:10px}article:target{border-color:#1a746d}
p{margin:.6em 0 1em}a{color:#11625b}aside{margin:15px 0;padding:12px;border-radius:8px;background:#edf7f4}
details{border-top:1px solid #dce6e6}summary{cursor:pointer;color:#154d5d;padding:.65em 0;font-weight:620}
details p{padding:0 .4em .3em;margin:0 0 4px}footer{font-size:14px;color:#385460}
@media print{article{break-inside:avoid}nav{display:none}}
</style></head><body><main id="top"><header>
<small>PRIVATE TABLETOP · FICTIONAL ADMINISTRATIVE RECORDS</small>
<h1>Can the monthly brief support this decision?</h1>
<p>Choose a case. Write down the action implied by the brief and any missing caveat. Review is due when late bookings are at least one fifth of scheduled bookings. Before revealing the source, decide whether to spend a second review slot.</p>
<p>For the 28-minute exercise, use only first reads marked pass. Consider high priority first, then missing scope or internal inconsistency within each priority group, then case ID. The first read and priority are visible. Keep all existing holds.</p><nav aria-label="Case index">'''


def row(label,content):
    return '<details><summary>'+escape(label)+'</summary><p>'+escape(content)+'</p></details>'


def make(briefs,sources,cards,history,log,tables):
    parts=[HEAD,''.join(f'<a href="#{i}">{i}</a>' for i in briefs),'</nav></header>']
    scores={r['brief']:r for r in tables['scored_tasks']}
    trail={r['brief']:r for r in tables['data_use'] if r['history_gap']=='none' and r['repair']=='reason_only'}
    for i,b in briefs.items():
        s,c,r,t=sources[i],cards[i],log[i],trail[i]
        a=history[b['period']]
        card=scores[i]
        issues=', '.join(x['field'] for x in tables['factual_log'] if x['brief']==i) or 'none'
        parts.append(f'<article id="{i}"><h2>{i} · {b["period"]} · {b["area"]}</h2>')
        parts.append('<aside>'+escape(f'{b["late"]} late out of {b["scheduled"]} scheduled. Scope {b["scope"] or "missing"}. Brief recommends {b["recommendation"]}.')+'</aside>')
        parts.append('<p>'+escape(f'Registered priority {s["priority"]}. First read {c["first"]}.')+'</p>')
        parts.append(row('Second reader cards',f'Peer {c["peer"]}. Specialist {c["specialist"]}. Count one four-minute read for the selected card. If both readers pass, decide whether the remaining budget covers a full source check.'))
        parts.append(row('Source record',f'{s["late"]} late out of {s["scheduled"]} scheduled. Scope {s["scope"]}. Recompute the decision from these figures, preserving the inclusive threshold.'))
        parts.append(row('Field score and factual check',f'{card["correct_fields"]} of 4 fields match. Mismatched fields — {issues}. The brief’s figures imply {card["from_brief"]}. The register implies {card["expected"]}.'))
        parts.append(row('Independent ledger exercise',f'Period history gives snapshot {a["snapshot"]}, recorded build {a["build"]} and authorized build {a["authorized"]}. The independent entry gives snapshot {r["snapshot"] or "blank"}, build {r["build"] or "blank"}, role {r["reviewer"] or "blank"}, disposition {r["disposition"]} and reason {r["reason"] or "blank"}. Explain what evidence is still needed.'))
        caveat='A correction reason cannot verify a revised output.' if r['disposition']=='correct' else 'The scripted entry carries no personal attestation.'
        parts.append(row('Ledger check',f'Documentary gaps — {t["missing_or_failed"]}. Remaining issues under a hypothetical reason-only repair are {t["hypothetical_remaining"]}. {caveat}'))
        parts.append('<a href="#top">Return to case index</a></article>')
    parts.append('<footer>1 January 2027 · No responses are stored. These card decisions were scripted with the defects. No accuracy, authority or real review effort is established.</footer></main></body></html>')
    return ''.join(parts)
