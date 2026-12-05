"""Unrestricted and two restricted reverse BFSs on all small labelled graphs."""
from collections import deque
from itertools import combinations,permutations
from math import factorial
import json


def census(n):
    possible = list(combinations(range(n),2))
    count = happy = strict = 0
    goal = tuple(range(n))
    for mask in range(1<<len(possible)):
        edges = [e for i,e in enumerate(possible) if mask>>i & 1]
        d = [[0 if i==j else n+1 for j in goal] for i in goal]
        for a,b in edges: d[a][b]=d[b][a]=1
        for k in goal:
            for i in goal:
                for j in goal: d[i][j]=min(d[i][j],d[i][k]+d[k][j])
        if max(d[0])>n: continue
        count+=1
        def bfs(mode):
            dist = {goal:0}
            stack = deque([goal])
            while stack:
                p = stack.popleft()
                for a,b in edges:
                    u,v = p[a],p[b]
                    if mode==1 and (v==a or u==b): continue
                    if mode==2 and d[a][v]+d[b][u]<=d[a][u]+d[b][v]: continue
                    q = list(p)
                    q[a],q[b] = v,u
                    q = tuple(q)
                    if q not in dist:
                        dist[q]=dist[p]+1
                        stack.append(q)
            return dist
        baseline = bfs(0)
        assert len(baseline)==factorial(n)
        h,s = bfs(1)==baseline,bfs(2)==baseline
        assert h==s==(edges==possible)
        happy+=h
        strict+=s
    print(json.dumps(dict(n=n,connected=count,happy=happy,strict=strict)))


for width in range(1,6):
    census(width)
