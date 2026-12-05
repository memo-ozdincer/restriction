import json
r=[json.loads(x) for x in open('witness.jsonl')]
assert len(r)==64 and r[0]['intersection']==0
def apply(path):
 rows=[1<<i for i in range(5)]
 for g in path:rows[g%8]^=rows[g//8]
 return rows
def unpack(m):return [(m>>(5*i))&31 for i in range(5)]
assert apply(r[1]['path'])==unpack(r[1]['target']) and len(r[1]['path'])==10
for x in r[2:]:
 a,b=unpack(x['target']),apply(x['path'])
 assert b==unpack(x['completion']) and len(x['path'])==x['distance']<=8
 for v in range(32):
  if (v&x['normal']).bit_count()%2==0:
   assert [(z&v).bit_count()%2 for z in a]==[(z&v).bit_count()%2 for z in b]
assert {(x['transpose'],x['normal']) for x in r[2:]}=={(t,w) for t in range(2) for w in range(1,32)}
print('64 records, all 62 restricted completions independently replayed.')
