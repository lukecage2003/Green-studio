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
E=[("""@Doom: Mon visage, je l'ai laissé dans un laboratoire, à vingt ans. Celui-là, je l'ai pris chez vous. Le seul homme du multivers qui ait claqué des doigts contre la fin de tout.
@Steve: Il en est mort.
@Doom: Je voulais son visage. Pas sa fin.
""","""@Doom: Mon visage, je l'ai laissé dans un laboratoire, à vingt ans. Le sien, je l'ai trouvé chez vous, dans les ruines où il a claqué des doigts. Son armure y était encore. Elle attendait quelqu'un à protéger.
@Doom: Je l'ai posée sur mes brûlures. Elle ne connaissait qu'un visage.
@Steve: Enlève-le.
@Doom: Elle ne lâche pas. (un temps) Je voulais sa force. Pas sa fin.
""")]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
