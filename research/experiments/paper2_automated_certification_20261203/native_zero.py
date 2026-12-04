from synthesize import *
def one(f):
    r=json.loads(f.read_text());p=EX/r['source'];w=json.loads(p.read_text())['weights'];assert hashfile(p)==r['source_sha']
    B=r['proposal'];t=time.monotonic();z=proof(r['kind'],w,B,native_zero=True);o=dict(source=r['source'],source_sha=r['source_sha'],width=r['width'],mode=r['mode'],empirical_qualified=r['empirical_qualified'],proof=z,scope='native zero leaf initialization, arbitrary internal node state in global box; all other original assumptions',seconds=time.monotonic()-t)
    return f.name,o
def main():
    files=[p for p in sorted((HERE/'results').glob('*.json')) if json.loads(p.read_text())['diagnostics']['stage']=='entry']
    assert len(files)>0
    dst=HERE/'native_zero';dst.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=6) as pool:
        for name,r in pool.map(one,files):
            (dst/name).write_text(json.dumps(r,indent=2)+'\n')
            print(name,r['proof']['proved'],r['proof'].get('failed'),r['proof'].get('class_'),flush=True)
if __name__=='__main__':main()
