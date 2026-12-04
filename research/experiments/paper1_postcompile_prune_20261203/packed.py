BASIS=tuple(1<<i for i in range(8))
BSET=set(BASIS)
def transpose(rows):
 x=sum(r<<(8*i) for i,r in enumerate(rows))
 t=(x^(x>>7))&0x00AA00AA00AA00AA;x^=t^(t<<7)
 t=(x^(x>>14))&0x0000CCCC0000CCCC;x^=t^(t<<14)
 t=(x^(x>>28))&0x00000000F0F0F0F0;x^=t^(t<<28)
 return [(x>>(8*i))&255 for i in range(8)]
def direction(rows):
 ds=[a^b for a,b in zip(rows,BASIS) if a!=b]
 return len(ds)+(len(set(ds)-set(rows)-BSET)+1)//2
def bound(seq,n):
 wires=sorted({u for a in seq for u in divmod(a,n)})
 rows=list(BASIS);mp={a:i for i,a in enumerate(wires)}
 for a in reversed(seq):
  c,t=divmod(a,n);rows[mp[t]]^=rows[mp[c]]
 return max(direction(rows),direction(transpose(rows)))
if __name__=='__main__':
 import random
 for _ in range(10000):
  rows=[random.getrandbits(8) for i in range(8)]
  want=[sum((rows[j]>>i&1)<<j for j in range(8)) for i in range(8)]
  assert transpose(rows)==want
 print('transpose random audit OK')
