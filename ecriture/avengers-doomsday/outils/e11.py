import re,os
os.chdir('/tmp/claude-0/s/561562004641/scratchpad/remix')
full=open('scenario.html').read(); cut=full.index('<div class="act">TROISIÈME ACTE</div>')
s,tail=full[:cut],full[cut:]
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
def A(x): return f'<p class="a">{x}</p>'
def SC(x): return f'<div class="sc">{x}</div>'
def D(n,x,p=''): return f'<div class="d"><span class="n">{n}</span>'+(f'<span class="p">({p})</span>' if p else '')+f'{x}</div>'
def block(lines):
    out=[]
    for l in lines:
        if l.startswith('= '): out.append(SC(l[2:]))
        elif l.startswith('@'):
            n,x=l[1:].split(': ',1); p=''
            m=re.match(r'\(([^)]*)\) (.*)',x)
            if m: p,x=m.group(1),m.group(2)
            out.append(D(n,x,p))
        else: out.append(A(l))
    return '\n'.join(out)
def cutbetween(a,b,keep_b=True):
    global s
    i=s.index(a); j=s.index(b,i); assert s.count(a)==1
    s=s[:i]+(s[j:] if keep_b else s[j+len(b):])

# 1. Peggy & Sue scene
cutbetween(SC("INT. MAISON DE STEVE — CHAMBRE DE JAMES — NUIT"),SC("EXT. BAXTER BUILDING — TOIT — NUIT"))
# 2. Brooklyn first half
cutbetween(A("Bucky s'arrête devant une boutique de téléphones."),A("Ils s'assoient sur les marches d'un perron. James mange sa glace un peu plus bas, en comptant les taxis."))
# 3. Talokan: Ramonda exchange
i=s.index(SC("INT. TALOKAN — LA SALLE DU VIBRANIUM — SOUS L'OCÉAN"))
a=s.index('<div class="d"><span class="n">Namor</span>Voilà ce que',i); b=s.index(A("Shuri pose la main sur une veine de vibranium. Elle vibre sous ses doigts."),i)
s=s[:a]+s[b:]
# Franklin age
r("leur fils FRANKLIN, quelques mois à peine.","leur fils FRANKLIN, quatre ans, qui ne regarde pas le match : il regarde les étoiles, en plein jour.")
r("Le bébé tend la main vers Bob. Bob n'ose pas. Puis il tend un doigt. Franklin l'attrape.","Franklin, quatre ans, tend la main vers Bob. Bob n'ose pas. Puis il tend un doigt. Franklin l'attrape et ne le lâche plus.")
# Doc Ock scene
r(SC("EXT. NEW YORK, TERRE DE PETER PARKER — NUIT"),block([
"= INT. LABORATOIRE D'OTTO OCTAVIUS — TERRE DE PETER PARKER — NUIT",
"Un hangar sur les quais. Au centre, une sphère de métal suspendue dans des anneaux : le même réacteur qui a failli détruire New York il y a vingt ans. En plus petit. En plus prudent.",
"OTTO OCTAVIUS, soixante-dix ans, lunettes rondes, une tasse de café froid. Dans son dos, quatre bras de métal. Ils ne bougent que quand il le leur demande. Sur sa nuque, une petite puce clignote, sagement.",
"PETER PARKER, la quarantaine, assis sur un établi, le costume ouvert, le masque posé à côté de lui. Il mange un sandwich.",
"@Otto: Une étoile, Peter. Une toute petite étoile entre les deux Terres. Assez de gravité pour les tenir à distance. Le temps qu'on trouve mieux.",
"@Peter: Pour combien de temps ?",
"@Otto: Six mois. Peut-être un an.",
"@Peter: C'est un an de plus que ce que tout le monde nous donne.",
"Un des bras attrape un tournevis avant qu'Otto le demande. Otto le regarde. Le bras repose le tournevis, penaud.",
"@Otto: Pardon. Ils s'impatientent. Moi aussi.",
"Peter suit un calcul du doigt, sur le tableau. Il s'arrête.",
"@Peter: Otto. Ici. Si la sphère dépasse la masse critique…",
"@Otto: Elle avalera les deux Terres au lieu de les séparer. Je sais. (un temps) La dernière fois, c'est toi qui me l'as dit, et je ne t'ai pas écouté. Cette fois, je vérifie trois fois.",
"@Peter: Tu en es à combien ?",
"@Otto: Deux.",
"@Peter: Otto.",
"@Otto: Je fais la troisième pendant que tu finis ton sandwich.",
"Une alarme. Sur l'écran, un point lumineux descend de l'autre Terre vers New York. Un avion noir.",
"Peter pose le sandwich. Il met le masque dans sa poche, pas sur son visage.",
"@Peter: Ils ont envoyé quelqu'un.",
"@Otto: Pour parler ?",
"@Peter: (déjà à la fenêtre) On vient pas parler en avion de guerre.",
"@Otto: Peter.",
"Peter se retourne.",
"@Otto: Si ça ne marche pas… merci. Pour la deuxième chance. Tout le monde n'en a pas.",
"@Peter: Finis ton étoile. Je reviens.",
"Il saute par la fenêtre. Les quatre bras se tournent vers la fenêtre, tous ensemble, comme des chiens qui regardent partir quelqu'un.",
"@Otto: (doucement) Au travail."])+"\n"+SC("EXT. NEW YORK, TERRE DE PETER PARKER — NUIT"))
r(A("La lumière monte du sol.")+"\n"+SC("EXT. ENTRE LES DEUX CIELS — CONTINU"),A("La lumière monte du sol.")+"\n"+block([
"= INT. LABORATOIRE D'OTTO OCTAVIUS — CONTINU",
"Au-dessus de la sphère, une petite lumière s'allume. Une étoile, grosse comme un poing. Stable. Parfaite.",
"Otto la regarde. Ses quatre bras se figent.",
"Elle marchait. Il sourit.",
"Trop tard."])+"\n"+SC("EXT. ENTRE LES DEUX CIELS — CONTINU"))
open('scenario.html','w').write(s+tail)

def ed(f,pairs):
    t=open(f).read()
    for a,b in pairs:
        assert t.count(a)==1,(f,t.count(a),a[:70]); t=t.replace(a,b)
    open(f,'w').write(t)
def cutlines(f,start,stop):
    t=open(f).read(); i=t.index(start); j=t.index(stop,i); assert t.count(start)==1
    open(f,'w').write(t[:i]+t[j:])
# battle cuts (a4a)
cutlines('e4/a4a.txt',"— Gambit charge une carte.","Yelena surgit derrière Gambit.")
cutlines('e4/a4a.txt',"— Diablo se téléporte dans un nuage de fumée bleue.","— Mystique a pris l'apparence d'un pompier.")
cutlines('e4/a4a.txt',"— Red Guardian charge Gambit en hurlant en russe.","— Un bruit énorme.")
ed('e4/a4a.txt',[("Yelena surgit derrière Gambit.","— Yelena surgit derrière Gambit.")])
# roof cuts (a4d)
cutlines('e4/a4d.txt',"— Magneto lève les mains. L'armure de Doom","— Diablo se téléporte, encore et encore")
cutlines('e4/a4d.txt',"— Walker et Red Guardian chargent ensemble","— Bucky se relève. Il avance seul vers Doom")
# list (a4c)
ed('e4/a4c.txt',[
("Shuri lève les yeux au ciel. Forge ne réagit pas. Mais il a l'air content.\n",""),
("Scott, réveillé en sursaut, lève le pouce. Il n'a pas l'air sûr de ce qu'il approuve.\n",""),
("@Walker: Évidemment.\n",""),
# Franklin
("Le tiroir-berceau. Franklin dort. Sue est assise par terre, comme la dernière fois. Mais elle a fait un sac. Un petit sac, avec des affaires de bébé dedans.",
 "Le matelas posé par terre. Franklin dort, un dinosaure en peluche sous le bras. Sue est assise à côté de lui, comme la dernière fois. Mais elle a fait un sac. Un petit sac, avec des affaires d'enfant dedans."),
("@Reed: Il a cinq mois.","@Reed: Il a quatre ans."),
("touche le pied du bébé à travers la couverture.","touche le pied de son fils à travers la couverture."),
("Il voit le bébé. Il comprend.","Il voit l'enfant endormi contre elle. Il comprend."),
])
# council (a3)
ed('e4/a3.txt',[
("@America: Génial. Je suis une clé de contact.\n@Reed: Tu es la seule porte qui ne mène nulle part. C'est exactement ce dont on a besoin.\n",""),
])
print('ok')
