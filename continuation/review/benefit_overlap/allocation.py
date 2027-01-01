"""Finite processing slots at fictional sites. Standard library, offline and read-only by default."""
import argparse
import csv
from io import StringIO
from itertools import groupby
from pathlib import Path
from controls import BUDGETS, HERE, check, histories, name, subsets

CAP = 3000
LOSS = 600


def compile_cuts(keys, weights):
    # Integer cut value = distinct weight reached by T plus total capacity outside T.
    return [(weights[t],tuple(s for s in keys if s not in t)) for t in subsets(keys)]


def value(cuts, capacities):
    return min(mass+sum(capacities[k] for k in outside) for mass,outside in cuts)


def leader(scores, costs, nominal=None):
    return min(scores,key=lambda p:(-scores[p], -nominal[p] if nominal else 0, costs[p], name(p)))


def frontier(all_plans, caps, budget, weights, costs, cuts):
    eligible = [p for p in all_plans if costs[p]<=budget]
    # Precompute intercepts of all lines as the same scalar cap varies.
    lines = {p:[(mass,len(outside)) for mass,outside in cuts[p]] for p in eligible}
    for c in caps:
        score = {p:min(a+b*c for a,b in lines[p]) for p in eligible}
        independent = {p:sum(min(c,weights[(s,)]) for s in p) for p in eligible}
        best, naive = leader(score,costs), leader(independent,costs)
        check(score[best]>=score[naive] and independent[naive]>=score[naive],'Benefit identity')
        yield c,best,naive,score[best],score[naive],independent[naive]


def summarize(rows, meta):
    records = []
    for (best, naive), block in groupby(rows,key=lambda r:(r[1],r[2])):
        batch = list(block)
        first, last = batch[0],batch[-1]
        loss = [r[3]-r[4] for r in batch]
        records.append(dict(**meta, cap_low=first[0],cap_high=last[0],
                        winner=name(best), naive=name(naive), winner_at_low=first[3],
                        winner_at_high=last[3], naive_actual_at_low=first[4],naive_actual_at_high=last[4],
                        naive_reported_at_low=first[5],naive_reported_at_high=last[5],
                        levels=len(batch), different=len(batch) if best!=naive else 0,
                        strictly_lower=sum(x>0 for x in loss), largest_loss=max(loss),
                        first_largest_loss_at=first[0]+loss.index(max(loss))))
    return records


def scenario(cuts, capacities):
    return {p:value(terms,capacities) for p,terms in cuts.items()}


def breakdown(cuts, costs, sites, meta):
    c = {s:CAP for s in sites}
    nominal = scenario(cuts,c)
    winner = leader(nominal,costs)
    worst = dict(nominal)
    failures = []
    for s in sorted(sites):
        degraded = scenario(cuts,dict(c,**{s:CAP-LOSS}))
        next_choice = leader(degraded,costs)
        for p in worst:
            worst[p] = min(worst[p],degraded[p])
        failures.append(dict(**meta, site=s, lost_slots=LOSS, original=name(winner),
                             original_after_loss=degraded[winner], new_winner=name(next_choice),
                             best_after_loss=degraded[next_choice], loss_if_committed=degraded[next_choice]-degraded[winner]))
    protected = leader(worst,costs,nominal)
    summary = dict(**meta, slots_per_site=CAP, nominal=name(winner), nominal_value=nominal[winner],
                   nominal_worst=worst[winner], protected=name(protected), protected_nominal=nominal[protected],
                   protected_worst=worst[protected], improvement=worst[protected]-worst[winner])
    return summary,failures,winner


def reversal(cuts,costs,sites,incumbent):
    out = []
    for s in incumbent:
        changed = strict = None
        for loss in range(1,CAP+1):
            caps = {k:CAP-loss if k==s else CAP for k in sites}
            scores = scenario(cuts,caps)
            win = leader(scores,costs)
            if changed is None and win!=incumbent:
                changed = (loss,name(win),scores[incumbent],scores[win])
            if strict is None and scores[win]>scores[incumbent]:
                strict = (loss,name(win),scores[incumbent],scores[win])
        for label,change in [('tie_rule',changed),('strict',strict)]:
            lost,win,old,new = change or ('','','','')
            out.append(dict(incumbent=name(incumbent), site=s, reversal=label, first_loss=lost,
                            remaining=CAP-lost if lost else '', challenger=win, original_value=old, winning_value=new))
    return out


def csv_bytes(rows):
    stream = StringIO()
    w = csv.DictWriter(stream,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    plans, catchments, x = histories()
    ranges, summary, failures, thresholds, observation, primary = [],[],[],[],[],[]
    for (win,cut), frame in plans.items():
        sites = sorted(catchments[win,cut])
        weights = {p:r['added_no_vehicle'] for p,r in frame.items()}
        costs = {p:r['cost_usd'] for p,r in frame.items()}
        terms = {p:compile_cuts(p,weights) for p in frame}
        limit = max(weights[(s,)] for s in sites)
        for budget in BUDGETS:
            keys = dict(window=win,cutoff=cut,budget=budget)
            results = summarize(frontier(frame,range(limit+1),budget,weights,costs,terms),keys)
            ranges.extend(results)
            allowed = {p:t for p,t in terms.items() if costs[p]<=budget}
            protected, outages, leader_plan = breakdown(allowed,costs,sites,keys)
            failures.extend(outages)
            summary.append(dict(**protected, last_cap=limit,levels=limit+1,
                                different=sum(r['different'] for r in results),
                                strictly_lower=sum(r['strictly_lower'] for r in results),
                                largest_loss=max(r['largest_loss'] for r in results)))
            check(sum(r['levels'] for r in results)==limit+1, 'Missing cap')
            expected = leader({p:weights[p] for p in allowed},costs)
            check(results[-1]['winner']==name(expected),'High-cap agreement')
            if (win,cut,budget)==('day',30,90000):
                thresholds.extend(reversal(allowed,costs,sites,leader_plan))
                for p in allowed:
                    caps = {s:CAP for s in sites}
                    optimum = value(terms[p],caps)
                    naive = sum(min(CAP,weights[(s,)]) for s in p)
                    primary.append(dict(plan=name(p),cost=costs[p],unlimited=weights[p],
                                        duplicated=frame[p]['duplicate_no_vehicle'],naive=naive,
                                        distinct=optimum,overstatement=naive-optimum))
                for tract in sorted(x):
                    catch = [s for s in sites if tract in catchments[win,cut][s]]
                    if catch:
                        observation.append(dict(GEO_ID=tract,no_vehicle=x[tract],options=' '.join(catch)))
    return {k+'.csv':csv_bytes(rows) for k,rows in dict(primary=primary,incremental=observation,
                reversals=thresholds,frontier=ranges,settings=summary,interruptions=failures).items()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--new',type=Path,help='Write outputs to a previously nonexistent folder')
    args = parser.parse_args()
    tables = analyze()
    if args.new:
        args.new.mkdir(mode=0o700,exist_ok=False)
    for name,data in tables.items():
        if args.new:
            with (args.new/name).open('xb') as f:
                f.write(data)
        else:
            check(data==(HERE/'tables'/name).read_bytes(), 'Result differs ' + name)
        print('Created' if args.new else 'Matched', name, data.count(b'\n')-1, 'rows')
