import math,os,json
t,=os.listdir('/input')
d=[],[],[]
r,b=json.load(open('/input/'+t)).values()
for s in b:
 a,*s,n,p,c,r,b=s.values()
 s=[math.log(a)for a in b if a]
 r=len(s)
 if r and all(s[a]-s[a-1]<1 for a in range(1,r)):
  p=16-7/(c*p/n+.5)
  c=6*sum((a*2-r+1)*s[a]for a in range(r))/(r*r*r-r+60)
  if b[0]:d[n<25e3].append(c)
  if n<25e3 and(b[0]or s[0]<7.3):d[2].append((-sum(s)/r-(c*(r/2-.5+p)if r>4 else.1*p-.5),a))
s=sorted(d[1])[-3:][0]+3*sorted(d[0])[len(d[0])//2]
json.dump([a[1]for a in sorted(d[2])[:(s>.02)*2+(s>.12)*4+(s>.23)*4]],open('/output/'+t[:-2]+'out','w'))