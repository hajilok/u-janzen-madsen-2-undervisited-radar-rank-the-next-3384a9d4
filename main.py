import os,json
t,=os.listdir('/input');c,r=json.load(open('/input/'+t)).values();c,d=[],[]
for r in r:
 j,*i,a,p,e,n,r=r.values();n=len(i:=[a for a in r if a])
 if i and all(i[a]<4*i[a-1]for a in range(1,n)):
  k=1.5 if n<5 else(sum(i[n//2:])/sum(i[:n-n//2]))**(18/(n+4));c+=[k**6][:r[0]]
  if a<25e3>18*i[0]:d+=[[-sum(i)/n*k**(3-2/(1+(p*e*3/a)**2)),j]]
e=sum(c)/len(c);json.dump([a[1]for a in sorted(d)[:2*(e>2)+4*(e>12)+4*(e>180)]],open('/output/'+t[:-2]+'out','w'))