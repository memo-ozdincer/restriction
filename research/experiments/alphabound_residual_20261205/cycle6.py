import json
import time
from routing import test

edges=[(0,1),(1,2),(2,3),(3,4),(4,5),(0,5)]
start=time.monotonic()
print(json.dumps(dict(n=6,edges=edges,**test(6,edges),seconds=time.monotonic()-start)))
