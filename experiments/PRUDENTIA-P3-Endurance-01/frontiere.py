"""Serveur local sur tubes uniquement. Un paquet homogène par requête.
Les champs sont systématiquement validés. Isolation logicielle, pas de garantie contre du code hostile.
"""
import json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import protocoles as P
from worker import filtre
def process(req):
    arm,mode,items=req
    if mode=='plan':return [P.projet(data,arm) for data in items]
    return [P.conclure(data,arm,blocks,v,mode) for data,blocks,v in items]
if __name__=='__main__':
    assert sys.flags.isolated and sys.flags.dont_write_bytecode
    json.loads('[]');json.dumps({})
    sys.addaudithook(filtre)
    for line in sys.stdin:
        req=json.loads(line);t=time.perf_counter_ns();c=time.process_time_ns()
        try:x=process(req)
        except (ValueError,TypeError,KeyError,PermissionError,OverflowError,IndexError):x='rejet'
        print(json.dumps([x,time.process_time_ns()-c,time.perf_counter_ns()-t],separators=(',',':'),allow_nan=False),flush=True)
