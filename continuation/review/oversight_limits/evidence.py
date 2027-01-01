"""Compare an unchanged ledger with explicitly hypothetical correction conventions."""
from itertools import combinations
from controls import PERIODS,check,compare,flags,decision

MODES=('reason_only','plus_rule')


def replay_row(b,s,r,mode):
    check(mode in MODES and r['period']==b['period']==s['period'],'Incompatible comparison')
    draft=b.copy()
    if r['disposition']=='correct':
        reason=r['reason'].strip()
        if reason=='figure':
            draft.update({f:s[f] for f in ('scheduled','late')})
            if mode=='plus_rule':
                draft['recommendation']=decision(s)
        elif reason=='rule':
            draft['recommendation']=decision(s)
        elif reason=='scope':
            draft['scope']=s['scope']
    return compare(draft,s)


def audit(briefs,sources,history,log,missing,mode):
    check(missing in ('none',*PERIODS),'Unexpected history gap')
    key=dict(history_gap=missing,repair=mode)
    trace=[]
    for i,r in log.items():
        ref=history[r['period']] if r['period']!=missing else None
        gaps=flags(r,ref)
        documented=not any(gaps)
        remaining=replay_row(briefs[i],sources[i],r,mode) if documented else ()
        issue=' | '.join(name for name,gap in zip(('snapshot','build','role','action'),gaps) if gap)
        source=('history absent' if not ref else 'blank' if not r['snapshot']
                else 'mismatch' if gaps[0] else 'match')
        build=('history absent' if not ref else 'blank' if not r['build']
               else 'mismatch' if gaps[1] else 'match')
        accepted=bool(documented and r['disposition']=='accept' and not remaining)
        corrected=bool(documented and r['disposition']=='correct')
        trace.append(dict(**key,brief=i,period=r['period'],snapshot=r['snapshot'] or 'blank',
                          snapshot_check=source,build=r['build'] or 'blank',build_check=build,
                          authorized=ref['authorized'] if ref else 'unknown',role=r['reviewer'] or 'blank',
                          disposition=r['disposition'],reason=r['reason'] or 'blank',
                          missing_or_failed=issue or 'none',documented=int(documented),
                          original_errors=' '.join(compare(briefs[i],sources[i])) or 'none',
                          hypothetical_remaining=(' '.join(remaining) or 'none') if documented else 'not evaluated',
                          residual_fields=len(remaining) if documented else '',
                          accepted_matches=int(accepted),unverified_correction=int(corrected),
                          conditional_match=int(documented and not remaining)))
    summary=dict(**key,documented=sum(r['documented'] for r in trace),
                 accepted_matches=sum(r['accepted_matches'] for r in trace),
                 unverified_corrections=sum(r['unverified_correction'] for r in trace),
                 residual_fields=sum(r['residual_fields'] or 0 for r in trace),
                 conditional_matches=sum(r['conditional_match'] for r in trace))
    return summary,trace


def study(briefs,sources,history,log):
    summaries,details,recovery=[],[],[]
    for mode in MODES:
        counts={}
        for missing in ('none',*PERIODS):
            s,rows=audit(briefs,sources,history,log,missing,mode)
            summaries.append(s)
            details.extend(rows)
            counts[missing]=s
        for x,y in combinations(PERIODS,2):
            # After recovering one history, exactly the other period remains absent.
            gain={x:counts[y],y:counts[x]}
            for goal in ('oldest','documented','conditional_matches'):
                pick=x if goal=='oldest' else max((x,y),key=lambda p:gain[p][goal])
                s=gain[pick]
                recovery.append(dict(repair=mode,missing_first=x,missing_second=y,policy=goal,
                                     recovered=pick,still_missing=s['history_gap'],documented=s['documented'],
                                     accepted_matches=s['accepted_matches'],conditional_matches=s['conditional_matches']))
    return dict(ledger=summaries,data_use=details,recovery=recovery)
