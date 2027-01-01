"""Supplemental exercises. Assign only the rules and exogenous inputs."""
from pathlib import Path
D=Path(__file__).resolve().parent
C=D.parents[1]
sources='review/checklist review/workforce review/finance/thresholds review/flow/validation center/capacity review/source_match review/finance/realization review/workflow_timing review/relief_roster review/supply_joint review/overflow review/workforce/linkage review/shift_budget review/signal_gaps review/grant_calendar review/ward_chain center/desk_window review/revisions'.split()
by_name={Path(k).name:k for k in sources}
assert len(by_name)==18
inputs={}
def use(names,base,fields):
    for name in names.split():inputs.setdefault(name,[]).extend(base+'/'+f for f in fields.split())
use('checklist','../projects/HQ-05','weeks.csv audit.csv')
use('workforce linkage','../projects/HW-01','cohorts.csv')
use('workforce','growth/HW-03/inputs','openings.csv')
use('thresholds realization','finance/HF-01','inputs.json')
use('validation','operations/HA-01','visits.csv')
use('capacity ward_chain desk_window','operations','HA-03/requests.csv HA-04/discharges.csv')
use('source_match revisions','informatics/HI-02/inputs','people.csv visits.csv')
use('source_match','informatics/HI-05/inputs','windows.csv session.json')
use('workflow_timing','../projects/DH-01','windows.csv')
use('relief_roster','../projects/HW-02','arrivals.csv rosters.csv')
use('supply_joint','../projects/SC-01','inputs.json')
use('overflow','../projects/OR-01','cases.csv')
use('shift_budget','../projects/EX-01','arrivals.csv assumptions.json')
use('signal_gaps','../projects','WR-01/traces.csv WR-01/masks.csv HI-03/clean.csv HI-03/faults.csv')
use('grant_calendar','../projects/RA-02','proposals.csv limits.json')
assert set(inputs)==set(by_name)
notes={
'checklist':"weeks.csv contains baseline, prompt and revised phases. Use weeks 1–4 only for the baseline time rate. audit.csv contains the separate follow-up weeks 13–16 with invalidity counts. Use only these four rows for follow-up completeness and sampling. Test every possible sample size before applying the labor limit.",
'workforce':"Use openings.csv for Coverage. EH averts positions E and H together. Include the last potential hire. Use cohorts.csv only for the separate identification exercise.",
'linkage':"Each unit by overtime category is a stratum. A respondent without reported exhaustion is a negative. Missing responses can be assigned either way. Use 100 times the pooled difference of fractions. Round only after comparing signs.",
'thresholds':"Use inputs.json for task counts, wages, fees and training and the path grid below. For excess_usd, take the action minimizing worst loss under common conversion. Evaluate that action under separate conversion. Subtract the smallest worst loss under separate conversion. Apply both spending limits before selecting a winner.",
'realization':"Use inputs.json for costs, tasks and discounting. The shift experiment supplies adoption and realized hours directly. Never multiply them by another conversion factor. Sum whole cancellable blocks in each shift and role before annualizing. Compute purchase_usd as the five discounted annual avoided payments less fees and training, then subtract capital once.",
'validation':"Use visits.csv only as a sorting rehearsal. Historical generation uses Python random.Random, drawing −log(1−u) times 60 divided by hourly rate for each interarrival. Break at the boundary and draw intake then duration uniforms only for accepted arrivals. In each fresh block start the product with one count-stream draw. While it exceeds the cutoff create one time from the time stream and multiply by another count-stream draw. Sort times before assigning the service draws. The mixture uses 40 and 140. Keep the four streams running across blocks in the same day.",
'capacity':"Use discharges.csv for eight opening visits. Retain the first indicated number of E rows and all four L rows in requests.csv. The final relief design replaces the earlier office schedule. Initial visits are excluded from new waiting totals but require staff time.",
'desk_window':"Use the relief design with the two-day stopping rule even when a queue remains. Common offsets are minutes after the start of relief on both days. Posts ending at a boundary become valid before admission.",
'ward_chain':"Use discharges.csv for initial visits and requests.csv for new ones. Physical readiness releases a room. The office is outside this question. Keep waiting distinct from the advance in departure. Use the route increment only on the longer route.",
'shift_budget':"Start each day empty. Compare base staffing with adding one resource of one role at its listed price. Process intake in arrival then visit order. Assign the earliest free desk. Queue for bays by intake finish then visit. Empty bays begin ready at zero. A used bay is occupied until its reset finishes. Assign a reset worker in departure order then bay ID. Choose lowest resource ID on ties. Bay readiness equals departure plus worker delay plus the uniform reset duration. Drain the last reset. Visit wait sums both queues. Each resource incurs after-hours cost equal to 1.5 times its shift price times minutes beyond 600 divided by 600. Charge each desk through last intake, each worker and bay through last reset. Use unrounded input times.",
'signal_gaps':"Use traces.csv and masks.csv for motion. Compute the Euclidean length of wx, wy and wz. Only the historical controls use masks.csv. In the main comparison burst covers every contiguous 40-point gap. Use clean.csv and faults.csv for the separate message exercise. Convert rad/s to degrees per second by multiplying by 180 divided by pi. The imposed difference is one degree per second after conversion.",
'source_match':"Start after reception. observations.json contains 102 randomly ordered receiver views with neutral IDs. Null observed means no decoded view. An explicit null field means a recorded unknown. Use Patient/ plus the patient ID and Encounter/ plus the visit ID as keys. Use UTC seconds. Both measurement streams use the same windows.csv. Window indices are decimal strings. Counts are integers, speed a decimal or null. Compare only within the proper keys. The optional probes.csv omits its classification column. Design additional challenges using those descriptions. Wire replay and reconciliation against the prior list are separate instructor checks.",
'revisions':"Create the three source editions from the original visit and person tables. Assume correct decoding for the timing experiment. An inactive person is still identifiable. Classify displayed state by edition, separately from totals. At tick zero an absent edition cannot be shown. Parser checks are separate instructor controls."
}
def supplement(name):
    if name in notes:return notes[name]
    title={'relief_roster':'Rosters','grant_calendar':'Grants','workflow_timing':'Interruptions','supply_joint':'Suppliers','overflow':'Overflow'}[name]
    return (D/'clock_notes.md').read_text().split('## '+title+'\n',1)[1].split('\n## ',1)[0].strip()
