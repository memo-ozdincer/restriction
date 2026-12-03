from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent if (HERE.parent/'data.py').exists() else HERE
sys.path.insert(0,str(PARENT))
from data import DEMO, COMMENT as MARKER, NAMES, prompt
CASES_PATH=PARENT/'test.json'

def load_panel():
    worlds=[]
    for c in json.loads(CASES_PATH.read_text()):
        for version in (0,1):
            queries=[]
            for v in range(3):
                for k in (0,1,2):
                    demo,src,mark,question=prompt(c,version,v,k)
                    assert demo==DEMO and mark==MARKER
                    queries.append(dict(var=v,add=k,changed=v in c['changed'],
                                        answer=c['states'][version][v]+k,question=question))
            worlds.append(dict(case=c['id'],render=0,version=version,program=src,
                               names=NAMES,state=c['states'][version],queries=queries))
    return worlds
