from native import *
r=json.load(open(P/'trapped.json'));word=np.array(r['word'][:247]);c=r['carry'];p,w=load(2);W=len(word)
# closest-to-failure order.
indices=list(range(W-1,W-17,-1));words=np.repeat(word[None,:],len(indices)+1,axis=0)
for i,j in enumerate(indices,1):words[i,j]=3-words[i,j]
ev=evaluate(w,words,np.full(len(words),c),[576,1024])
out={'W':W,'indices':indices,'witnesses':[]}
for i in range(len(words)):
    m1,s1,c1=ev[576];m2,s2,c2=ev[1024];d={'changed_position_zero_indexed':None if i==0 else indices[i-1],'old_tag':None if i==0 else int(word[indices[i-1]]),'new_tag':None if i==0 else int(words[i,indices[i-1]]),'margin576':float(m1[i]),'margin1024':float(m2[i]),'final_carry576':float(c1[i,-1]),'finalcarry1024':float(c2[i,-1])};out['witnesses'].append(d); print(d,flush=True)
(P/'edit.json').write_text(json.dumps(out,indent=2)+'\n')
