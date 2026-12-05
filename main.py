import math,os,json
t,=os.listdir('/input');d,r=json.load(open('/input/'+t)).values();c,f=[],{}
for d in r:
 a,*d,b,g,e,n,r=d.values();n=len(d:=[math.log(a)for a in r if a])
 if 7.3>d[0] and all(1+d[a-1]>d[a]for a in range(1,n)) and b<25e3:c.append(r:=sum((2*a-n+1)*d[a]for a in range(n))/(n**3+67)if 4<n else.01);f[a]=-sum(d)/n-r*(n*3+96-84/(2*e*g/b+1))
d=sum(sorted(c)[-3:]);json.dump(sorted(f,key=f.get)[:2*(d>.042)+4*(d>.1)+4*(d>.07)],open('/output/'+t[:-2]+'out','w'))