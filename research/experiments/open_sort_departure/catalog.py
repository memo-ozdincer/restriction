"""Extract complete gate lists for the prespecified adjacent-width targets."""
from urllib.request import urlopen
import re, json, ast, hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
url='https://bertdobbelaere.github.io/sorting_networks.html'
if __name__=='__main__':
    page=urlopen(url).read()
    rows={}
    for m in re.finditer(rb'<tr id="N(\d+)L(\d+)D(\d+)"><td>(.*?)</p>',page,re.S):
        n,g,d=map(int,m.group(1,2,3))
        shape=m.group(4).split(b'<p class="mono">')[-1]
        layers=[ast.literal_eval(x.decode()) for x in re.findall(rb'\[\(.*?\)\]',shape)]
        assert len(layers)==d and sum(map(len,layers))==g
        rows[(n,d)]=dict(width=n,depth=d,gates=g,network=layers)
    tasks=[dict(core=r,next_gates=rows[(n+1,d)]['gates']) for (n,d),r in rows.items() if 16<=n<=31 and (n+1,d) in rows]
    (here/'frontiers.json').write_text(json.dumps(dict(source=url,page_sha256=hashlib.sha256(page).hexdigest(),pairs=tasks)))
    print([(p['core']['width'],p['core']['depth'],p['next_gates']) for p in tasks])
