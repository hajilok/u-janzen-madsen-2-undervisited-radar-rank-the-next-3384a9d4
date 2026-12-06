import math,os,json
t,=os.listdir('/input');i,r=json.load(open('/input/'+t)).values();l,c,d=[],[],[]
for i in r:
 j,*i,a,g,e,n,r=i.values();n=len(i:=[math.log(a)for a in r if a])
 if i and all(1+i[a-1]>i[a]for a in range(1,n)):
  b=sum((2*a-n+1)*i[a]for a in range(n))/(n**3+67)if 4<n else.01
  if a>=25e3:c+=[b][:r[0]]
  elif 7.3>i[0]:d+=[[-sum(i)/n-b*(n*3+96-84/(2*e*g/a+1)),j]];l+=[b][:r[0]]
i=sum(sorted(l)[-3:])+sum(c)*3/(len(c)or 1);json.dump([a[1]for a in sorted(d)][:(i>.105)*4+(i>.065)*4+(i>.031)*2],open('/output/'+t[:-2]+'out','w'))