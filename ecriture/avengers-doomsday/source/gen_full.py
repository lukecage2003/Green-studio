import html,re
e=html.escape
src=open('scenario.html').read()
head=src[:src.index('</style>')]+""".card{ text-align:center; font-weight:bold; font-size:14pt; margin:10px 0; letter-spacing:2px; }
.fin{ text-align:center; font-weight:bold; margin:30px 0; }
</style></head><body>"""
body12=src[src.index('<div class="act">PROLOGUE</div>'):src.index('<div class="act">TROISIÈME ACTE</div>')]
out=[head,"""<div class="cover"><h1>AVENGERS : DOOMSDAY</h1><p>ma version</p><p style="margin-top:30px">Scénario complet — version finale</p><p style="margin-top:20px; font-size:9.5pt">Durée : environ 2 h 48, générique compris</p></div>""",body12]
for f in ['a3','a4a','a4b','a4c','a4d']:
    for line in open(f'e4/{f}.txt'):
        l=line.rstrip('\n').strip()
        if not l: continue
        if l.startswith('### '): out.append(f'<div class="act">{e(l[4:])}</div>')
        elif l=='= FIN': out.append('<div class="fin">FIN</div>')
        elif l.startswith('= '): out.append(f'<div class="sc">{e(l[2:])}</div>')
        elif l.startswith('>> '): out.append(f'<div class="tr">{e(l[3:])}</div>')
        elif l in ('1943 — DÉBUT','2028 — FIN'): out.append(f'<div class="card">{e(l)}</div>')
        elif l.startswith('@'):
            name,txt=l[1:].split(':',1); txt=txt.strip(); par=''
            m=re.match(r'^\(([^)]*)\)\s*(.*)$',txt)
            if m: par,txt=m.group(1),m.group(2)
            p=f'<span class="p">({e(par)})</span>' if par else ''
            out.append(f'<div class="d"><span class="n">{e(name)}</span>{p}{e(txt)}</div>')
        else: out.append(f'<p class="a">{e(l)}</p>')
open('full.html','w').write('\n'.join(out)+'</body></html>')
