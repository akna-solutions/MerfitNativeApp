# rig.py ve kumas asamasi icin: bas buyutmesiz govde + eklemler + agirliklar
import json,numpy as np,base3 as B
D=B.D
IDLEX={}
def build(expr=None,ref=False):
    V,F,U,FU=B.build(expr);r=json.load(open(D+'rigs/default.mhskel'));J={k:V[v].mean(0) for k,v in r['joints'].items()};W=json.load(open(D+'rigs/default_weights.mhw'))['weights'];return V,F,J,W
