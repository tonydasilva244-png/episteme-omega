"""Décision sur cinq champs, aucun accès au dossier privé."""
import json,sys
def choix(d):
    if type(d)!=list or len(d)!=5:raise ValueError
    s,a,r,b,v=d
    if type(v)!=list or len(v)!=3 or not all(type(u)==int for u in [s,a,r,*v]):raise ValueError
    if s not in (0,1) or a<=0 or r<0 or (b!=None and (type(b)!=int or b<0)):raise ValueError
    l,x,h=v
    diff=2*x-(l+h)
    eligible=b!=None and a>2*r+b
    stable=eligible and abs(abs(diff)-2*a)<=2*(2*r+b)
    y=int(diff>0)
    return dict(S0=s,brut=int(x>0),avant=int(x>l),deux=y,
        condition=y if stable else None,maintien=y if stable else s)
if __name__=='__main__':
    assert sys.flags.isolated and sys.flags.dont_write_bytecode
    json.loads('[]');json.dumps({})
    def guard(ev,args):
        if ev in ('open','import','os.system','subprocess.Popen') or ev.startswith('socket.'):raise PermissionError
    sys.addaudithook(guard)
    for line in sys.stdin:
        try:resp=[choix(v) for v in json.loads(line)]
        except (ValueError,TypeError):resp='rejet'
        print(json.dumps(resp),flush=True)
