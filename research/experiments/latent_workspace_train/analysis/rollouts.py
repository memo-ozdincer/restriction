"""Recount optimizer support and measure reward scarcity from logged on-policy rolls."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import summarize


def stats(rows):
    mixed_groups = attempts = hits = steps_used = 0
    expected_hits = expected_mixed = 0.0
    log_no_hits = 0.0
    supported_steps = []
    for r in rows:
        computed_hits = computed_mixed = 0
        for case, actions, p in zip(r['cases'], r['actions'], r['p'], strict=True):
            assert len(actions) == 32 and 0.0 <= p <= 1
            observed = sum(token == case['label'] for token in actions)
            computed_hits += observed
            computed_mixed += int(0 < observed < len(actions))
            expected_hits += len(actions) * p
            if p == 1:
                log_no_hits = -math.inf
                miss_prob = 0
            else:
                log_no_hits += len(actions) * math.log1p(-p)
                miss_prob = math.exp(len(actions) * math.log1p(-p))
            expected_mixed += 1 - miss_prob - p ** len(actions)
            attempts += len(actions)
        assert computed_hits == r['hits'] and computed_mixed == r['mixed']
        assert len(r['cases']) == 8
        assert r['norm'] == 0 if r['step'] <= 0 or computed_mixed == 0 else r['norm'] >= 0
        mixed_groups += computed_mixed
        hits += computed_hits
        steps_used += r['step'] > 0 and bool(computed_mixed)
        if computed_mixed and r['step'] > 0:
            supported_steps.append(r['step'])
    result=dict(queries=len(rows)*8,proposals=attempts,hits=hits,expected_hits=expected_hits,
                mixed_groups=mixed_groups,expected_mixed_groups=expected_mixed,
                steps_with_optimizer_signal=steps_used,first_supported_step=next(iter(supported_steps),None))
    if rows and (all(r['step']<=0 for r in rows) or steps_used==0):
        result['log_probability_zero_hits_fixed_model']=log_no_hits if math.isfinite(log_no_hits) else '-Infinity'
    return result


def audit(results,data):
    cases,_=summarize.audit_split(data)
    streams={}
    output={}
    observed_token_ids={}
    sampled_ids=set()
    for arm in ('sealed','full'):
        manifest_file=results / f'manifest-{arm}.json'
        if not manifest_file.exists():
            continue
        manifest=json.loads(manifest_file.read_text())
        for s,file_hash in manifest['data_sha'].items():
            assert hashlib.sha256((data/f'{s}.json').read_bytes()).hexdigest()==file_hash
        records=list(map(json.loads,(results/f'rollouts-{arm}.jsonl').read_text().splitlines()))
        assert [r['step'] for r in records]==list(range(-7,193))
        streams[arm]=(manifest['stream'],[r['cases'] for r in records])
        for r in records:
            for ex in r['cases']:
                truth=cases['train',ex['id']]['states'][ex['version']][ex['var']]+ex['add']
                assert ex['add'] in (0,1)
                assert observed_token_ids.setdefault(truth,ex['label'])==ex['label']
                sampled_ids.add(ex['label'])
        output[arm]=dict(gate=stats(records[:8]),training=stats(records[8:]),
                         by_update_range={f'{start}-{stop}':stats([r for r in records if start<=r['step']<=stop])
                                          for start,stop in [(1,32),(33,96),(97,192)]})
    assert len(observed_token_ids)==len(sampled_ids)
    if len(streams)==2:
        assert streams['full']==streams['sealed']
    return dict(arms=output,shared_stream_verified=len(streams)==2,consistent_digit_tokens=observed_token_ids)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for flag in ('results','data','output'):
        parser.add_argument('--'+flag,type=Path,required=True)
    args=parser.parse_args()
    args.output.write_text(json.dumps(audit(args.results,args.data),indent=2)+'\n')
