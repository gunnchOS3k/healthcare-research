"""Target the scope mismatches and zeros after the first screen."""
from search import run,ep
for k,words in {
'A03':'hospital multiobjective optimization','A04':'nurse burnout turnover','A05':'hospital health information technology return investment','B05':'hospital demand forecasting','C02':'tremor wearable sensor','C01':'finger inertial sensor','C04':'gesture assistive interface','C05':'wearable occupational ergonomics','D02':'healthcare access transportation Indiana','E03':'rural telehealth bandwidth','F02':'ambient scribe time savings','F03':'Finland digital health services','G01':'hospital supply chain disruption','G02':'hospital bed turnover simulation','G03':'hospital nurse scheduling overtime','G06':'patient journey process mining','G09':'community benefit needs assessment hospital','G13':'clinical trial coordinator workload','G16':'mental health referral navigation','G19':'ambient scribe usability','G20':'discrete event simulation reproducibility health'}.items():
    q='SRC:MED AND '+' AND '.join('TITLE_ABS:'+w for w in words.split())
    run(k+'b',lambda:ep(q,6))
