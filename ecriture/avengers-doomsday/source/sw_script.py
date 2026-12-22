import html,re,sys,os
e=html.escape
D=os.path.dirname(os.path.abspath(__file__))
std=open(os.path.join(D,'sw_std_head.html')).read()
out=[std,"""<div class="cover"><h1>AVENGERS : SECRET WARS</h1><p>ma version</p><p style="margin-top:30px">Scénario — premier jet</p><p style="margin-top:20px; font-size:9.5pt">Suite d'Avengers : Doomsday</p></div>"""]
for f in sys.argv[1:]:
    for line in open(os.path.join(D,'sw_e',f+'.txt')):
        l=line.rstrip('\n').strip()
        if not l: continue
        if l.startswith('### '): out.append(f'<div class="act">{e(l[4:])}</div>')
        elif l=='= FIN': out.append('<div class="fin">FIN</div>')
        elif l.startswith('= '): out.append(f'<div class="sc">{e(l[2:])}</div>')
        elif l.startswith('>> '): out.append(f'<div class="tr">{e(l[3:])}</div>')
        elif l.startswith('!! '): out.append(f'<div class="card">{e(l[3:])}</div>')
        elif l.startswith('@'):
            name,txt=l[1:].split(':',1); txt=txt.strip(); par=''
            m=re.match(r'^\(([^)]*)\)\s*(.*)$',txt)
            if m: par,txt=m.group(1),m.group(2)
            p=f'<span class="p">({e(par)})</span>' if par else ''
            out.append(f'<div class="d"><span class="n">{e(name)}</span>{p}{e(txt)}</div>')
        else: out.append(f'<p class="a">{e(l)}</p>')
open(os.path.join(D,'sw_scenario.html'),'w').write('\n'.join(out)+'</body></html>')
