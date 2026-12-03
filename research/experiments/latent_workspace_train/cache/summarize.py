"""Summarize cached execution by checkpoint, independent source and exact edit pair."""
from collections import defaultdict, Counter
import argparse
import gzip
import json
from pathlib import Path
from statistics import mean,median


def quality(rows,arm):
    selected=[(r,r['scores'][arm]) for r in rows]
    pairs=defaultdict(list); suites=defaultdict(list); offsets=defaultdict(list)
    for r,z in selected:
        hit=z['top']==z['gold']
        pairs[r['id'],r['name'],r['offset'],r['changed']].append(hit)
        suites[r['id'],r['ver']].append(hit)
        offsets[r['offset']].append(hit)
    assert all(len(p)==2 for p in pairs.values())
    assert all(len(p)==9 for p in suites.values())
    return dict(correct=sum(sum(p) for p in offsets.values()),questions=len(selected),
                changed_both=sum(all(p) for k,p in pairs.items() if k[3]),
                changed_pairs=sum(k[3] for k in pairs),all9=sum(all(p) for p in suites.values()),
                versions=len(suites),offsets={k:[sum(v),len(v)] for k,v in offsets.items()})


def summary(source, argmax=None):
    data=json.load(gzip.open(source,'rt'))
    if argmax is not None:
        fixed=json.load(gzip.open(argmax,'rt'))['rows']
        for experiment in data['outputs']:
            changes={tuple(r['key']):r['choices'] for r in fixed[experiment['adapter']]}
            assert len(changes)==len(experiment['rows'])
            for r in experiment['rows']:
                for arm,choice in changes[(r['id'],r['ver'],r['name'],r['offset'])].items():
                    r['scores'][arm]['top']=choice['top']
    allstats={}
    for row in data['outputs']:
        arms=row['rows'][0]['scores']
        profile={arm:quality(row['rows'],arm) for arm in arms}
        grouped=defaultdict(list)
        for z in row['checks']:
            for key,c in z['checks'].items():
                grouped[key].append((z,c))
        audit={}
        for name,vals in grouped.items():
            audit[name]=dict(matches=sum(c['same_top'] for z,c in vals),n=len(vals),
                    max_delta=max(c['max_delta'] for z,c in vals),mean_abs_vocab_delta=mean(c['mean_delta'] for z,c in vals),
                    mismatches=[{k:z[k] for k in ('id','ver','name','offset')} for z,c in vals if not c['same_top']])
        grouped=defaultdict(list)
        for z in row['timings']:
            grouped[z['arm']].append(z)
        latency={}
        for arm,ts in grouped.items():
            latency[arm]=dict(median_pre_ms=median(t['prefill_ms'] for t in ts),
                median_compact_ms=median(t['compact_ms'] for t in ts),
                median_seq_query_ms=median(median(t['per_query_ms']) for t in ts),
                total_ms_median_for_q={k:median(t['prefill_ms']+t['compact_ms']+sum(t['per_query_ms'][:k]) for t in ts)
                                        for k in (1,2,4,6,9)},
                token_layers_at_9=[t['executed_token_layers'] for t in ts],
                dense_scores_per_head_at_9=[t['dense_query_key_positions_per_head'] for t in ts],
                peak_increment_bytes=[t['peak_increment_bytes'] for t in ts])
        sizes={k:sorted({c[k] for c in row['caches']}) for k in ('demo','sep','full','full_bytes','compact_bytes',
                                                         'plain_bytes','slots_only_bytes','program_utf8_bytes','source_token_id_bytes_int32')}
        allstats[row['adapter']]=dict(quality=profile,audit=audit,latency=latency,sizes=sizes)
    return dict(metadata=data['metadata'],weights=data['checkpoints'],stats=allstats)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source')
    p.add_argument('dest')
    p.add_argument('--argmax')
    args=p.parse_args()
    Path(args.dest).write_text(json.dumps(summary(args.source,args.argmax),indent=2)+'\n')
