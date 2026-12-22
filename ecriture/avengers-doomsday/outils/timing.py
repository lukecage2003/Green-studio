import re,html,json,subprocess
d0='/tmp/claude-0/s/561562004641/scratchpad/remix/'
subprocess.run(['pdftotext','-bbox-layout',d0+'std.pdf',d0+'std_bbox.html'],check=True)
d=open(d0+'std_bbox.html').read()
pages=re.split(r'<page ',d)[1:]; items=[]
for pi,pg in enumerate(pages):
    h=float(re.search(r'height="([\d.]+)"',pg).group(1))
    for ln in re.finditer(r'<line xMin="[\d.]+" yMin="([\d.]+)"[^>]*>(.*?)</line>',pg,re.S):
        y=float(ln.group(1)); txt=html.unescape(' '.join(re.findall(r'>([^<]*)</word>',ln.group(2))))
        if re.match(r'^(INT\.|EXT\.|INT/EXT|SÉRIE DE PLANS|PROLOGUE$|PREMIER ACTE$|DEUXIÈME ACTE$|TROISIÈME ACTE$|QUATRIÈME ACTE$|CINQUIÈME ACTE$|SCÈNE POST)',txt):
            items.append((pi+(y-72)/(h-144),txt))
last=pages[-1]; h=float(re.search(r'height="([\d.]+)"',last).group(1))
ys=[float(y) for y in re.findall(r'<line xMin="[\d.]+" yMin="[\d.]+" xMax="[\d.]+" yMax="([\d.]+)"',last)]
items.append((len(pages)-1+(max(ys)-72)/(h-144),'END'))
out=[(items[i][1],items[i][0],items[i+1][0]-items[i][0]) for i in range(len(items)-1)]
json.dump(out,open(d0+'timing.json','w'),ensure_ascii=False)
acts={}
cur=None
for h,st,du in out:
    if not h.startswith(('INT','EXT','SÉRIE')): cur=h
    acts[cur]=acts.get(cur,0)+du
for k,v in acts.items(): print(f'{k:25s} {v:6.2f}')
print('film',sum(acts.values()))
