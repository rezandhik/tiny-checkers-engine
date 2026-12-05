import json,os,urllib.request as z
V=os.environ["MAKEFUN_ENV_URL"]
E=0xF0F0F0F;O=0xF0F0F0F0;I=0xFEFEFEFE;K=0x7F7F7F7F;M=2**32-1
A=lambda x:((x&E&K)<<4|(x&O&K)<<5)&M
B=lambda x:((x&E&I)<<3|(x&O&I)<<4)&M
C=lambda x:(x&E&K)>>4|(x&O&K)>>3
D=lambda x:(x&E&I)>>5|(x&O&I)>>4
S=(A,B,C,D);j=int.bit_count;N=0;L=0;R=18e6;t={};y=[0]*16;H=[0]*1024
def J(g,U,T,k,p,C,o,w):
 e=~(U|T|g)&M;f=0
 for d in ((0,1,2,3) if w else (0,1) if k else (2,3)):
  m=S[d](g)&T
  if m:
   l=S[d](m)&e
   if l:
    f=1;s=l.bit_length()-1;n=C|m
    if not w and l&(15<<28 if k else 15):o.append((p+(s,),n))
    else:J(l,U,T^m,k,p+(s,),n,o,w)
 if not f and len(p)>1:o.append((p,C))
def G(U,T,K,k,c=0):
 e=~(U|T)&M;n=U&~K;x=0
 for i in ((0,1) if k else (2,3)):x|=S[i](S[i](n)&T)&e
 for i in range(4):x|=S[i](S[i](K)&T)&e
 if x:
  o=[];m=n
  while m:
   g=m&-m;m^=g;J(g,U^g,T,k,(g.bit_length()-1,),0,o,0)
  m=K
  while m:
   g=m&-m;m^=g;J(g,U^g,T,k,(g.bit_length()-1,),0,o,1)
  return o
 if c:return []
 o=[]
 def z2(x,d):
  for i in d:
   t=S[i](x)&e
   while t:
    l=t&-t;t^=l;o.append(((S[3-i](l).bit_length()-1,l.bit_length()-1),0))
 z2(n,(0,1) if k else (2,3));z2(K,(0,1,2,3))
 return o
def P(p,C,U,T,K,Y,k):
 a=1<<p[0];b=1<<p[-1];w=K&a
 c=(not w) and b&(15<<28 if k else 15)
 return T^C,(U^a)|b,(Y&~C),(K&~a)|(b if w or c else 0),not k
def W(x,u):
 a=j(x&0xFFFF0000)*4+j(x&0xFF00FF00)*2+j(x&0xF0F0F0F0)
 return a if u else j(x)*7-a
def E_(U,T,K,Y,k):
 u=U&~K;t=T&~Y
 s=(j(u)-j(t))*100+(j(K)-j(Y))*175
 s+=(W(u,k)-W(t,not k))*5
 s+=(((j(u&15)-j(t>>28)) if k else (j(u>>28)-j(t&15)))*8)
 n=j(U|T)
 return s*(100+(12-n)*4)//100 if n<=12 else s
def Q(U,T,K,Y,k,a,b,p):
 s=E_(U,T,K,Y,k)
 if s>=b:return b
 if s>a:a=s
 if p>60:return a
 m=G(U,T,K,k,1)
 if not m:
  return -99999+p if (A(U)|B(U)|C(U)|D(U))&~(U|T)==0 else a
 m.sort(key=lambda v:-j(v[1]))
 for q,c in m:
  U2,T2,K2,Y2,k2=P(q,c,U,T,K,Y,k)
  s=-Q(U2,T2,K2,Y2,k2,-b,-a,p+1)
  if s>a:
   a=s
   if a>=b:return b
 return a
X=Exception
def e(U,T,K,Y,k,d,a,b,p):
 global N
 N+=1
 if N>L:raise X
 q=(U,T,K,Y,k);o=t.get(q)
 if o and o[0]>=d and (o[2]>=b if o[1]==1 else o[2]<=a if o[1]==2 else 1):return o[2]
 if d<=0:return Q(U,T,K,Y,k,a,b,p)
 m=G(U,T,K,k)
 if not m:return -99999+p
 m.sort(key=lambda v:((o is None or o[3] is None or v[0]!=o[3]),v[0]!=y[p],-j(v[1]),-H[v[0][0]<<5|v[0][-1]]))
 w=-99999;z=None;a0=a
 for q2,C in m:
  U2,T2,K2,Y2,k2=P(q2,C,U,T,K,Y,k)
  s=-e(U2,T2,K2,Y2,k2,d-1,-b,-a,p+1)
  if s>w:w=s;z=q2
  if s>a:
   a=s
   if a>=b:break
 if a>=b:y[p]=z;H[z[0]<<5|z[-1]]+=d
 if len(t)>2e5:t.clear()
 if abs(w)<9e4:t[q]=(d,1 if w>=b else 2 if w<=a0 else 0,w,z)
 return w
def Z(p,b):
 try:
  with z.urlopen(V+p,json.dumps(b).encode()) as v:return json.load(v)
 except Exception:return{"status":"error"}
def F(o,l):
 global N,L,R
 p=o.split();B=W=K=0
 for i,c in enumerate(p[0]):
  if c=='b':B|=1<<i
  elif c=='B':B|=1<<i;K|=1<<i
  elif c=='w':W|=1<<i
  elif c=='W':W|=1<<i;K|=1<<i
 k=p[1]=='b';U=B if k else W;T_=W if k else B;K2=K&U;Y2=K&T_
 r=[]
 for v in l:
  q=tuple(4*(int(v[i+1])-1)+(ord(v[i])-97)//2 for i in range(len(v))[::2]);c=0
  for a,b in zip(q,q[1:]):
   if abs(b-a)>5:c|=1<<(a+{9:4,7:3,-7:-4,-9:-5}[b-a]+(a//4&1))
  r.append((q,c))
 if len(r)==1:return l[0]
 L=min(5e4,R//150)
 b=r[0];w=0
 for d in range(1,13):
  N=0
  try:
   a=-99999;g=[]
   for p,c in r:
    U2,T2,K3,Y3,k2=P(p,c,U,T_,K2,Y2,k)
    x=-e(U2,T2,K3,Y3,k2,d-1,-99999,-a,1)
    g.append((x,p,c))
    if x>a:a=x
   g.sort(key=lambda t:-t[0]);b=(g[0][1],g[0][2]);w=g[0][0];r=[(p,c) for _,p,c in g]
  except X:break
  R-=N
 return None if w<=-700 else "".join("abcdefgh"[2*(x%4)+(x//4&1)]+str(x//4+1) for x in b[0])
while True:
 g=Z("/game",{})
 if g.get("status")=="done":break
 if g.get("status")=="error":exit(1)
 while g.get("status")=="your_move":
  v=F(g["position"],g["legal_moves"])
  if v is None:
   g=Z("/resign",{"game":g["game"]});break
  r=Z("/move",{"game":g["game"],"move":v})
  if r.get("status")=="error":
   o=[x for x in g["legal_moves"] if x!=v]
   if not o:exit(1)
   r=Z("/move",{"game":g["game"],"move":o[0]})
   if r.get("status")=="error":exit(1)
  g=r
