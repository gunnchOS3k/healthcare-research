from pathlib import Path
import hashlib
D=Path(__file__).resolve().parent
def html():
    for s in (D/'inputs.sha256').read_text().splitlines():
        h,p=s.split()
        if hashlib.sha256((D/p).read_bytes()).hexdigest()!=h:raise ValueError(p)
    orig=(D.parent/'navigation_checks/results/booking.html').read_text()
    orig=orig.replace('href="guide.html"','href="../navigation_checks/results/guide.html"').replace('href="portal.html"','href="../navigation_checks/results/portal.html"')
    orig=orig.replace('OFFLINE WORKSHOP · PRACTICE ONLY','PRIVATE EXERCISE · CORRECTION CHECK').replace('Practice a booking request · Offline navigation workshop','Practice a booking request · Correction check')
    patch="""
const locationField=by('location');
let validated=false;
function checkLocation(){
  if(!validated)return;
  if(locationField.value){
    locationField.removeAttribute('aria-invalid');
    say('');
  }else{
    locationField.setAttribute('aria-invalid','true');
    say('Choose a practice location before opening the schedule.');
  }
}
locationField.addEventListener('change',checkLocation);
for(const slot of slots)slot.addEventListener('change',()=>{
  if(selected())say('Practice location · Review your selected time.');
});
"""
    orig=orig.replace("by('start').onclick=()=>{",patch+"by('start').onclick=()=>{\n validated=true;")
    return orig.replace('function reset(publish){','function reset(publish){\n validated=false;')
if __name__=='__main__':(D/'booking.html').write_text(html())
