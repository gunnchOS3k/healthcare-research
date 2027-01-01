"""Only keyed status fields listed here suppress numeric interpretation."""
status={
 'DH-03':('recovery_days subsequent_positive_days','No recovery in window'),
 'EX-03':('correction_limit_s','No errors to correct'),
 'HC-02':('blocks_to_zero','Queue does not clear'),
 'HC-05':('mean_delay_seconds','No reports in mean'),
 'HE-05':('locator_s schedule_s preparation_s total_s','Offline'),
 'HF-04':('text_ratio call_ratio marginal_ratio','No positive gain'),
 'HF-05':('visits visits_lost','Infeasible'),
 'SC-05':('waste_g spend_usd A B C D E','No feasible mix'),
 'VC-05':('annual_needed total_needed','No positive cash value'),
 'WR-04':('latency_ms','Latency undefined')
}
def legend(k):
    if k not in status:return {}
    keys,reason=status[k]
    return {x:reason for x in keys.split()}
def sentinel(k,m,t):
    return str(t)=='-1' and m in legend(k)
