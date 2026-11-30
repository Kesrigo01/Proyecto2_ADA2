import itertools
def solve(N,C):
    res=[]
    S=set(C)
    for x in range(N+1):
        for y in range(N+1):
            if (x,y) in S: continue
            d=[abs(x-a)+abs(y-b) for a,b in C]
            res.append(((x,y),max(d),sum(d),max(d)-min(d)))
    if not res: return None
    out={}
    for name,i in (("max",1),("sum",2),("rango",3)):
        m=min(r[i] for r in res); out[name]=(m,sorted(r[0] for r in res if r[i]==m))
    return out
cases={
"M=1 centro N=4":(4,[(2,2)]),
"M=1 esquina N=4":(4,[(0,0)]),
"M=1 N=1":(1,[(0,0)]),
"M=1 N=0":(0,[(0,0)]),
"M=2 N=4":(4,[(0,0),(4,4)]),
"M=2 adyacentes N=4":(4,[(1,1),(1,2)]),
"colineal N=6":(6,[(1,3),(3,3),(5,3)]),
"esquina N=6":(6,[(0,0),(0,1),(1,0)]),
"borde N=6":(6,[(0,2),(0,3),(0,4)]),
"duplicadas N=4":(4,[(2,2),(2,2),(0,0)]),
"N=1 M=3":(1,[(0,0),(0,1),(1,0)]),
"N=1 M=4":(1,[(0,0),(0,1),(1,0),(1,1)]),
"M=4 simetrico N=4":(4,[(0,2),(4,2),(2,0),(2,4)]),
"M par N=6":(6,[(1,3),(5,3)]),
"M impar N=6":(6,[(1,3),(5,3),(3,3)]),
}
for k,(N,C) in cases.items(): print(k,solve(N,C))
