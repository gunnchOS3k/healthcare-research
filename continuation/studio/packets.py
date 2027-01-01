"""Route exercises to private offline archives without changing the research files."""
from pathlib import Path
import os,zipfile
C=Path(__file__).resolve().parents[1]
tech=set('service_lifecycle oversight_limits workplace_tasks choice_review backup_operations receiver_trial signal_reference'.split())
applied=set('access_outreach navigation_checks care_coordination policy_endpoints procurement retention_training travel_access protected_service'.split())
def bind(allcases,companions=True):
    routed=0
    for x in allcases:
        root=C/x['source'];base=root.name
        if not x.get('packet'):
            options=[C/'learning'/t/(base+'.zip') for t in ['service_packets','core_packets','field_packets']]
            path,=[p for p in options if p.exists()]
            routed+=1
        elif base=="teaching_evidence":
            path=C/"learning/workshops/teaching_evidence.zip"
        elif companions and (base in tech|applied) and x['id']!='BoundaryCount':
            path=C/'learning'/('technical_guides' if base in tech else 'applied_guides')/(base+'.zip')
        else:continue
        assert path.exists(),path
        if x.get('packet'):x['legacy_packet']=x['packet']
        x['packet']=os.path.relpath(path,root)
        with zipfile.ZipFile(path) as z:
            x['steps']=z.read('lesson.md').decode('utf-8-sig')
            assert len(x['steps'])>200
    assert routed==55
    assert all((C/x['source']/x['packet']).is_file() for x in allcases)
