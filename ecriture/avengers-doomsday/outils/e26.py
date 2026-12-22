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
E=[('<div class="d"><span class="n">Reed</span><span class="p">(montre la dernière couche)</span>Une empreinte temporelle étrangère. Une stabilisation dimensionnelle artificielle. Et ça…</div>\n<div class="d"><span class="n">Reed</span>Une signature… magique, faute d\'un meilleur mot. Extrêmement ancienne. Et elle est reliée à ce qui maintient le temps lui-même.</div>\n<div class="d"><span class="n">Reed</span>Ce n\'est pas une simple cachette. Quelqu\'un a littéralement réécrit la manière dont le multivers vous identifie.</div>\n<div class="d"><span class="n">Reed</span>J\'aimerais surtout savoir qui est capable de faire une chose pareille.</div>',
'<div class="d"><span class="n">Reed</span><span class="p">(montre la dernière couche)</span>Et ça… c\'est magique, faute d\'un meilleur mot. Extrêmement ancien. Quelqu\'un a réécrit la manière dont le multivers vous reconnaît. (un temps) J\'aimerais savoir qui.</div>')]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
