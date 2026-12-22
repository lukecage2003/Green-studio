import os,glob
R='/tmp/claude-0/s/561562004641/scratchpad/remix/'; os.chdir(R)
files=['scenario.html']+sorted(glob.glob('e4/*.txt'))
txt={f:open(f).read() for f in files}
cut=txt['scenario.html'].index('<div class="act">TROISIÈME ACTE</div>')
def body(f): return txt[f][:cut] if f=='scenario.html' else txt[f]
def rep(a,b):
    hits=[f for f in files if body(f).count(a)]
    assert len(hits)==1 and body(hits[0]).count(a)==1,(a[:70],hits)
    f=hits[0]
    if f=='scenario.html':
        s=txt[f]; txt[f]=s[:cut].replace(a,b)+s[cut:]
    else: txt[f]=txt[f].replace(a,b)
E=[("@Bob: (tout bas) Ça va. Je connais. C'est calme, ici.\nIl n'y a plus rien à l'endroit où il était.\n",
"@Bob: (tout bas) Ça va. Je connais. C'est calme, ici.\nIl n'y a plus rien à l'endroit où il était. Seulement une goutte d'ombre, minuscule, qui tombe vers la ville comme de l'encre. Personne ne la voit.\n")]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
