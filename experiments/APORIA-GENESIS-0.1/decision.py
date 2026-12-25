"""Frontière numérique. Une requête autonome ou une trajectoire SCIENTIA ME."""
import sys, time, math, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import observateur as O

OPS=('grille','robuste','achat','alternative','confiance','suspendre')
ARMS=('A','B','C','D','E','Bs','Cs','F')
def tick():return time.perf_counter_ns(),time.process_time_ns()
def elapsed(start):
    w,c=tick()
    return [w-start[0],c-start[1]]
def light(info):
    return {k:info[k] for k in ('label','best','prob')}
def state0(pts):
    ts,ys=map(list,zip(*pts))
    assert len(ts)==40 and ts==sorted(set(ts))
    assert all(type(t)==int and 0<=t<96 and type(y)==float and math.isfinite(y) for t,y in pts)
    return O.estimate(ts,ys,'M',1.55)
def residual(state,idx,pts):
    a,b,c=state[2][idx][1]
    _,u,v=O.BANK[idx]
    return [(y-(a+b*u[t]+c*v[t]))/O.SIG for t,y in pts]

def propose(pts,slots,theta):
    assert theta in (.85,.95)
    assert len(slots)==len(dict(slots))==10 and 1 in dict(slots).values()
    assert all(type(t)==type(c)==int and 96<=t<112 and c in (1,2,3) for t,c in slots)
    times={}
    z=tick()
    info,st=state0(pts)
    times['S0']=elapsed(z)
    z=tick()
    q=info['best']
    idx=min(range(79),key=lambda j:st[2][j][3])
    res=residual(st,idx,pts)
    peak=max(map(abs,res))
    masses=sorted(info['prob'],reverse=True)
    stop=masses[0]>=theta and q<=1.25 and peak<=3
    times['stop']=elapsed(z)
    z=tick()
    binary=max((j for j in range(79) if O.DESC[j][0]=='binaire'),key=st[1].__getitem__)
    periodic=max((j for j in range(79) if O.DESC[j][1]),key=st[1].__getitem__)
    times['cibles']=elapsed(z)
    z=tick()
    _,p,h=O.DESC[binary]
    zone=[v for (t,_),v in zip(pts,residual(st,binary,pts)) if abs((t/p-h/8)%1-.5)<=.11]
    avg=sum(zone)/max(1,len(zone))
    P,H=st[2][idx][4:6]
    share=peak**2/max(1e-30,sum(x*x for x in res))
    out=peak>3 and share>=.35
    form=q>1.55 and abs(avg)>1.5 and sum(r*avg>0 for r in zone)>=2
    grid=q>1.55 and (P>12 or H>7)
    ambiguous=masses[1]>=.15 or info['label']=='insuffisant'
    times['indices']=elapsed(z)
    z=tick()
    options=O.choose('E',st,[t for t,y in pts],slots,1)[2]
    t,_,gain,*_=max(options,key=lambda o:(o[2],-o[0]))
    times['offres']=elapsed(z)
    z=tick()
    flags=[]
    if out:flags.append(6)
    if stop:flags.append(0)
    if form:flags.append(4)
    if grid:flags.append(1)
    if q>1.55 and not flags:flags.append(5)
    if ambiguous and not stop:flags.append(2 if gain>=.012 else 3)
    # L'ordre pilote seulement l'intervention. Toutes les pistes sont conservées.
    primary=flags[0] if flags else None
    if out and (grid or form):status='multiples'
    elif len(flags)>1 or primary==2:status='concurrentes'
    elif primary in (None,3):status='indeterminable'
    else:status='isolee'
    action={6:'robuste',0:'garder',4:'alternative',1:'grille',5:'confiance',
            2:'achat',3:'suspendre',None:'confiance'}[primary]
    fams=[f for f,v in zip(O.FAMILIES,info['prob']) if v>=.15]
    choices=dict(B='grille',C='achat',E=action,Bs='garder' if stop else 'grille',
                 Cs='garder' if stop else 'achat',F='garder' if stop else 'grille' if q>1.55 else 'achat')
    times['route']=elapsed(z)
    return dict(S0=light(info),flags=sorted(flags),status=status,primary=primary,stop=stop,
                candidats=fams,idx=idx,binary=binary,periodic=periodic,t=t,choices=choices,
                indices=dict(P=P,H=H,pic=peak,part=share,secondaire=zone,moyenne=avg,gain=gain,
                             concurrence=ambiguous),offres=options),times

def main():
    assert sys.flags.isolated and __debug__ and len(O.BANK)==79
    json.loads('[]')
    sys.addaudithook(O.guard)
    agent=None
    for line in sys.stdin:
        try:
            a=json.loads(line)
            z=tick()
            if a==['fin']:
                assert agent is None
                print(json.dumps([time.process_time_ns(),elapsed(z)]),flush=True)
                return
            if a[0]=='test':
                assert a==['test']
                checked=[]
                for name in ('open','socket.connect','subprocess.Popen','os.system','exec'):
                    try:sys.audit(name)
                    except PermissionError:checked.append(name)
                answer=checked
            elif a[0]=='diagnostic':
                assert agent is None
                _,pts,slots,theta=a
                answer,tm=propose(pts,slots,theta)
                print(json.dumps([answer,tm],allow_nan=False),flush=True)
                continue
            elif a[0]=='lecture':
                assert agent is None
                _,pts=a
                answer=light(state0(pts)[0])
            else:
                if a[0]=='start':
                    assert agent is None and a[:4]==['start','E','M',1.55]
                    agent=O.Agent()
                else:assert a[0] in ('ask','value','finish')
                answer=agent.receive(a)
                if a[0] in ('start','value'):answer=light(answer)
                if a[0]=='finish':agent=None
            print(json.dumps([answer,elapsed(z)],allow_nan=False),flush=True)
        except Exception as e:
            print(json.dumps(['ERREUR',type(e).__name__]),flush=True)
            return
if __name__=='__main__':main()
