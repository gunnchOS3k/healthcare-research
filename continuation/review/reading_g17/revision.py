from forms import bank,plausible,observe,flat,save,D
from itertools import product

def compare():
    for key in product((1,2,4),range(2),range(2)):
        full=bank(*key)[0][0]
        changed=full[:3]+(1-full[3],)
        for mask in range(16):
            view=observe(changed,mask)
            orig=plausible(key,view)
            was={b for u,b in orig}
            old='outside' if not was else 'hold' if len(was)>1 else 'pass' if True in was else 'fail'
            new='hold' if True in was else 'fail'
            yield dict(**flat(key,view),mask=mask,shown=bin(mask).count('1'),old=old,extended=new,
                       earlier_forms_affected=int(old=='pass'))
if __name__=='__main__':save(D/'revision.csv',compare())
