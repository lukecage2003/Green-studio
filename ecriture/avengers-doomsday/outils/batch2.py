import re,os,subprocess,json,sys
R='/tmp/claude-0/s/561562004641/scratchpad/remix/'; os.chdir(R)
def sc_edit(fn):
    full=open('scenario.html').read(); cut=full.index('<div class="act">TROISIÈME ACTE</div>')
    s=fn(full[:cut]); open('scenario.html','w').write(s+full[cut:])
def rmdiv(s,n,txt):
    pat=re.compile(r'<div class="d"><span class="n">'+re.escape(n)+r'</span>(<span class="p">[^<]*</span>)?'+re.escape(txt)+r'</div>\n?')
    m=list(pat.finditer(s)); assert len(m)==1,(n,txt[:40],len(m)); m=m[0]; return s[:m.start()]+s[m.end():]
def rmp(s,start):
    i=s.index('<p class="a">'+start); j=s.index('</p>',i)+5
    if s[j:j+1]=='\n': j+=1
    return s[:i]+s[j:]
def rmscene(s,head):
    a=s.index(f'<div class="sc">{head}</div>'); b=s.index('<div class="sc">',a+10); return s[:a]+s[b:]
def e4(f,pairs):
    t=open('e4/'+f).read()
    for a,b in pairs:
        assert t.count(a)==1,(f,a[:50]); t=t.replace(a,b)
    open('e4/'+f,'w').write(t)
def e4scene(f,head):
    t=open('e4/'+f).read(); a=t.index(head); b=t.index('\n= ',a+5)+1; open('e4/'+f,'w').write(t[:a]+t[b:])
def e4range(f,start,endline):
    t=open('e4/'+f).read(); a=t.index(start); b=t.index(endline,a)+len(endline)+1; open('e4/'+f,'w').write(t[:a]+t[b:])

def c1(s):
    s=rmdiv(s,'Gambit',"J'aurais dû être dans cet avion.")
    s=rmdiv(s,'Cyclope',"Ils ont refusé tout le monde. Ils voulaient y aller seuls.")
    s=rmdiv(s,'Mystique',"Qui les attend en face ?")
    s=rmdiv(s,'Charles',"Un seul homme a continué de nous parler jusqu'au bout. Peter Parker. Il cherche encore.")
    s=rmdiv(s,'Magneto',"Il sera là.")
    return s
def c2(s):
    s=rmdiv(s,'Peggy',"Et si quelqu'un cherche nos origines ?")
    s=rmdiv(s,'Loki',"Il trouvera des identités civiles ordinaires. Aucun passé héroïque. Aucun Avenger.")
    s=rmdiv(s,'Steve',"Et si la TVA découvre la manipulation ?")
    s=rmdiv(s,'Loki',"Alors il faudra espérer qu'ils ne découvrent jamais qui se cache derrière.")
    return s
def c3(s): return rmscene(s,"EXT. NEW YORK, TERRE-828 — JOUR")
def c4(s):
    s=rmp(s,"Quelque part, un autre Steve a vieilli")
    s=rmdiv(s,'Walker',"C'est écrit sur les boîtes de céréales.")
    s=rmdiv(s,'Sam',"Les boîtes de céréales ne décident pas qui est un Avenger.")
    s=s.replace('<span class="n">Shang-Chi</span>Je viens aussi. Wong m\'a dit de garder un œil sur toi.</div>','<span class="n">Shang-Chi</span>Je viens aussi.</div>')
    s=rmdiv(s,'America',"Wong dit ça à tout le monde.")
    s=rmdiv(s,'Shang-Chi',"Surtout à propos de toi.")
    return s
CUTS=[
("C1",lambda: sc_edit(c1)),
("C2",lambda: sc_edit(c2)),
("C3",lambda: sc_edit(c3)),
("C4",lambda: sc_edit(c4)),
("C5",lambda: (e4range('a3.txt',"@Shuri: La coque, je m'en occupe.","@Namor: (un léger sourire) Ne le répète pas. J'ai une réputation."),
               e4range('a3.txt',"@Walker: Super. Le type qui a refusé","@Steve: Ça me va."))),
("C6",lambda: e4range('a3.txt',"@Charles: Il y a quelque chose que je ne vous ai jamais dit sur Cérébro.","\n") if False else (lambda t: open('e4/a3.txt','w').write(re.sub(r"@Charles: Il y a quelque chose que je ne vous ai jamais dit sur Cérébro\.[^\n]*\n","",t,count=1)))(open('e4/a3.txt').read())),
("C7",lambda: e4range('a4a.txt',"— Yelena surgit derrière Gambit.","Elle lui fait un croche-pied. Il tombe. Il continue à sourire.")),
("C8",lambda: e4scene('a4b.txt',"= EXT. TERRE-616 — TALOKAN — CONTINU")),
("C9",lambda: (e4('a4d.txt',[("— Bucky et Steve, côte à côte, sans bouclier, sans arme. Ils avancent. Doom les regarde venir.\n",""),("\nDoom lève la main. Une onde les plaque au sol tous les deux.\n","\n")]),
               e4('a4d.txt',[("— Bucky se relève. Il avance seul vers Doom","— Bucky avance seul vers Doom"),("@Sam: (à Steve, tout bas) C'est pour ça que son labo était vide.\n","")]))),
]

def rmpre(s,n,pre):
    pat=re.compile(r'<div class="d"><span class="n">'+re.escape(n)+r'</span>(<span class="p">[^<]*</span>)?'+re.escape(pre)+r'[^\n]*</div>\n?')
    m=list(pat.finditer(s)); assert len(m)==1,(n,pre,len(m)); m=m[0]; return s[:m.start()]+s[m.end():]
def c10(s):
    s=rmp(s,"Par la baie vitrée, Johnny et Joaquin")
    for n,x in [('Johnny',"Des ailes en métal"),('Joaquin',"Toi, tu voles"),('Johnny',"Ils sont ignifugés"),('Joaquin',"Pas ton ego"),('Shuri',"Ta phase quantique"),('Ghost',"Merci, je sais"),('Shuri',"Je peux la stabiliser"),('Ghost',"Prends rendez-vous")]: s=rmpre(s,n,x)
    return rmp(s,"Ghost passe la main")
def c11(s):
    s=rmpre(s,'Red Guardian',"Captain America ! Le vrai")
    s=rmpre(s,'Joaquin',"Monsieur… j'ai votre carte")
    return rmp(s,"Il montre Sam. Sam hausse les épaules.")
def c12(s):
    for n,x in [('Peggy',"Tu sais, tu n'es pas obligé"),('Steve',"Je ne fais rien de particulier"),('Peggy',"Bien sûr. Tu es assis"),('Steve',"Je vérifie qu'il va bien"),('Peggy',"Il va très bien, Steve")]: s=rmpre(s,n,x)
    return s
CUTS+=[
("C10",lambda: sc_edit(c10)),
("C11",lambda: sc_edit(c11)),
("C12",lambda: sc_edit(c12)),
("C13",lambda: e4range('a4b.txt',"— Un stade à Atlanta.","@Joaquin: (radio) J'ai une très bonne attitude !")),
("C14",lambda: e4range('a4d.txt',"Reed tend le bras, d'un coup","Reed retire son bras. Lentement.")),
("C15",lambda: e4range('a4b.txt',"@Sam: (radio, au loin) Ok. Steve avait dit","@Thor: Steve dit beaucoup de choses.")),
]
def measure():
    subprocess.run(['python3','-I','gen_full.py'],check=True,stdout=subprocess.DEVNULL)
    subprocess.run(['python3','-I','/tmp/claude-0/s/561562004641/scratchpad/ed/std.py'],check=True)
    subprocess.run(['node','-e',"const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://"+R+"std.html');await p.pdf({path:'"+R+"std.pdf',preferCSSPageSize:true});await b.close();})()"],check=True)
    out=subprocess.run(['python3','-I','/tmp/claude-0/s/561562004641/scratchpad/ed/timing.py'],capture_output=True,text=True).stdout
    return float(out.strip().split('\n')[-1].split()[-1])
base=measure(); print('base',round(base,2)); prev=base; res={}
for name,f in CUTS:
    f(); m=measure(); res[name]=prev-m; print(name, round(prev-m,2)); prev=m
print('total gain',round(base-prev,2),'final film',round(prev,2),'with credits',round(prev+9,2))
json.dump(res,open(R+'batch2_gains.json','w'))
