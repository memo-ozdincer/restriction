import argparse
import collections
import gzip
import json
from pathlib import Path


def summarize(data):
    out = {}
    for live in (True, False):
        rows = [r for r in data['results'] if r['pair']['live'] == live]
        correct = lambda p: p['whole_rank']==1
        native = [r for r in rows if all(map(correct,r['passes'][-1]))]
        groups = {'all':rows,'joint_native':native}
        out[str(live)]={'total_pairs':len(rows),'native_pairs':len(native)}
        for name, panel in groups.items():
            obj={}
            obj['native_top1_per_pass']=[sum(correct(z) for r in panel for z in r['passes'][t]) for t in range(4)]
            obj['native_digit_top1_per_pass']=[sum(z['digit_logits'].index(max(z['digit_logits']))==c['expected']
                for r in panel for z,c in zip(r['passes'][t],r['pair']['cases'])) for t in range(4)]
            for arm in ['identity','edit_only','suffix','last_only','all','norm']:
                self_hits,donor_hits=0,0
                margins=[]
                for r in panel:
                    cases=r['pair']['cases']
                    for i,z in enumerate(r['arms'][arm]):
                        expect=cases[i]['expected']
                        other=cases[1-i]['expected']
                        self_hits+=z['top_id']==r['passes'][-1][i]['correct_id']
                        donor_hits+=z['top_id']==r['passes'][-1][1-i]['correct_id']
                        if live:
                            margins.append(z['digit_logits'][other]-z['digit_logits'][expect])
                key=dict(recipient=self_hits,donor=donor_hits,n=len(panel)*2)
                if margins:
                    key['mean_donor_logit_minus_recipient']=sum(margins)/len(margins)
                obj[arm]=key
            out[str(live)][name]=obj
        if live:
            late=[]
            for r in native:
                if any(correct(p) for p in r['passes'][1]):
                    continue
                outcome=r['arms']['suffix']
                if all(p['top_id']==r['passes'][-1][1-i]['correct_id'] for i,p in enumerate(outcome)):
                    late.append(r['index'])
            out[str(live)]['both_unread_at_two_both_correct_at_four_bidirectional_suffix_transfer']=late
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('raw')
    parser.add_argument('output')
    args=parser.parse_args()
    opener=gzip.open if args.raw.endswith('.gz') else open
    with opener(args.raw,'rt') as f:
        data=json.load(f)
    result=summarize(data)
    Path(args.output).write_text(json.dumps(result,indent=2)+'\n')
