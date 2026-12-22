import re,os
os.chdir('/tmp/claude-0/s/561562004641/scratchpad/remix')
alt=['fixe','observe']; n=[0]
pat=re.compile(r"\bregarde (?=(le |la |les |l'|un |une |son |sa |ses |[A-Z]))")
def fix(par):
    k=[0]
    def f(m):
        k[0]+=1
        if k[0]==1: return m.group(0)
        n[0]+=1; return alt[n[0]%2]+' '
    return pat.sub(f,par)
# e4 action lines
for fn in ['a3.txt','a4a.txt','a4b.txt','a4c.txt','a4d.txt']:
    p='e4/'+fn; L=open(p).read().split('\n')
    L=[l if l.startswith(('@','=','#','>')) else fix(l) for l in L]
    open(p,'w').write('\n'.join(L))
s=open('scenario.html').read(); cut=s.index('<div class="act">TROISIÈME ACTE</div>')
a=re.sub(r'<p class="a">(.*?)</p>',lambda m:'<p class="a">'+fix(m.group(1))+'</p>',s[:cut])
open('scenario.html','w').write(a+s[cut:])
print('replaced',n[0])
