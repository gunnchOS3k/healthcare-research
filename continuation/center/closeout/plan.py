from closeout import D,SRC,read,save,pick,defaultdict,Path,sys
def run(folder):
    scenarios={r['case']:r for r in read(SRC/'pairs.csv')}
    pool=defaultdict(list)
    for r in read(D/'results/options.csv'):
        pool[r['case']].append({k:v if k in ('policy','case') else int(v) for k,v in r.items()})
    groups=defaultdict(lambda:defaultdict(dict))
    for key,items in pool.items():
        r=items[0]
        groups[r['early'],r['relief_hour'],r['duty_min']][r['day1_offset'],r['day2_offset']][r['outage_min']]=items
    out=[]
    for (early,hour,duty),g in sorted(groups.items()):
        for scope in ['all','fixed']:
            for deadline in [96,72]:
                good=[];total=passed=strict=0
                for offsets,z in g.items():
                    if scope=='fixed' and offsets[0]!=offsets[1]:continue
                    total+=1
                    assert set(z)=={0,120}
                    first=[scenarios[z[k][0]['case']] for k in (0,120)]
                    if not all(a['both_ok']=='1' for a in first):continue
                    passed+=1
                    completion=[pick(z[k],deadline) for k in (0,120)]
                    if not all(completion):continue
                    strict+=int(all(a['strict_ok']=='1' for a in first))
                    rank=tuple(max(a[k] for a in completion) for k in ('total_cost','late_wait','wait_final'))+offsets
                    good.append((rank,completion))
                row=dict(early=early,relief_hour=hour,duty_min=duty,scope=scope,deadline=deadline,plans=total,pass48=passed,
                         eligible=len(good),eligible_strict=strict,worst_usd='',worst_late='',worst_wait='',first='',second='',
                         no_outage='',no_outage_usd='',outage='',outage_usd='')
                if good:
                    (cost,late,wait,i,j),(a,b)=min(good)
                    row.update(worst_usd=cost,worst_late=late,worst_wait=wait,first=i,second=j,
                               no_outage=a['policy'],no_outage_usd=a['total_cost'],outage=b['policy'],outage_usd=b['total_cost'])
                out.append(row)
    save(folder,'plans',out)
if __name__=='__main__':run(Path(sys.argv[1]))
