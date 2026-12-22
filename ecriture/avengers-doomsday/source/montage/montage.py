#!/usr/bin/env python3
"""Montage automatique d'un teaser à partir des plans générés.

  python3 montage.py dd RUSHES SORTIE

RUSHES contient :
  D01.mp4, D02.mp4 ...           les plans animés (n'importe quel format 16:9)
  voix/D02_reed.mp3              une réplique par fichier ; si une réplique est
  voix/D27_steve_1.mp3 _2 ...    coupée en deux (« un temps »), les parties
                                 sont numérotées et posées l'une après l'autre
  musique.mp3                    facultatif ; elle baisse sous les voix
Un plan absent est remplacé par une carte qui le décrit : on peut donc monter
au fur et à mesure.
Sorties : teaser_<film>_cinema.mp4 (2.39:1 dans du 1920x1080) et
          teaser_<film>_tiktok.mp4 (1080x1920, plans de la liste 'short').
"""
import sys, os, re, json, subprocess, tempfile, shutil, html, base64
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit_teasers'))
from kit_data import DD, SW

FPS = 24
FONT = 'data:font/woff2;base64,' + base64.b64encode(open(os.path.join(HERE, '..', 'fonts', 'saira-italic.woff2'), 'rb').read()).decode()
FILMS = {'dd': (DD, 'dd', 'DOOMSDAY', '#4fd48a'), 'sw': (SW, 'sw', 'SECRET WARS', '#f2621f')}
VOICE_RE = re.compile(r'^([DS]\d\d)_([a-zà-ÿ]+)(?:_(\d+))?\.(mp3|wav|m4a)$', re.I)
# Traitement de chaque voix au mixage
VOICE_FX = {
 'doom': 'highpass=f=70,aecho=0.8:0.5:18:0.35,acompressor=threshold=0.1:ratio=3',
 'reed': 'aecho=0.8:0.4:60:0.18',
}

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.stderr.write(r.stderr[-3000:]); raise SystemExit(f'échec : {cmd[0]}')
    return r.stdout

def duration(path):
    return float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]).strip())

def shots(T):
    out, t = [], 0.0
    for mv in T['movements']:
        for s in mv[3]:
            sid, _, dur, cad, action, img, mot, son, txt = s
            out.append(dict(id=sid, start=t, dur=float(dur), cad=cad, action=action, son=son, txt=txt, mv=mv[0]))
            t += dur
    return out

# ---------- cartes (plans manquants, titre) rendues par Chromium ----------
CARD_CSS = """
@font-face{font-family:'SairaV';src:url('%(fonts)s');font-style:italic;font-weight:100 900;font-stretch:50%% 125%%}
*{margin:0;box-sizing:border-box}body{background:#000;width:%(w)dpx;height:%(h)dpx;overflow:hidden;font-family:Helvetica,Arial,sans-serif;color:#cfd6d2}
.c{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;padding:%(pad)dpx;
 background:radial-gradient(ellipse at 50%% 40%%,#16201b 0%%,#070a09 70%%)}
.id{font-family:'SairaV';font-style:italic;font-weight:900;font-size:%(idf)dpx;color:%(acc)s;letter-spacing:.02em}
.cad{font-size:%(sf)dpx;text-transform:uppercase;letter-spacing:.18em;color:#7c8a83;margin:.4em 0 1.1em}
.a{font-size:%(af)dpx;line-height:1.35;max-width:%(mw)dpx;color:#e8eeea}
.s{font-size:%(sf)dpx;line-height:1.4;margin-top:1.2em;color:%(acc)s;max-width:%(mw)dpx}
.tag{position:absolute;right:%(pad)dpx;bottom:%(tb)dpx;font-size:%(tf)dpx;letter-spacing:.2em;color:#56625c;text-transform:uppercase}
"""

def render_pngs(jobs):
    """jobs: list of (html, w, h, path)"""
    js = os.path.join(tempfile.mkdtemp(), 'r.js')
    spec = os.path.join(os.path.dirname(js), 'jobs.json')
    json.dump([dict(html=h, w=w, h=hh, path=p) for h, w, hh, p in jobs], open(spec, 'w'))
    open(js, 'w').write("""const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();
for(const j of jobs){const p=await b.newPage({viewport:{width:j.w,height:j.h}});await p.setContent(j.html);
await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:j.path});await p.close();}
await b.close();})()""")
    run(['node', js, spec])

def card_html(s, w, h, acc, vertical):
    k = dict(fonts=FONT, w=w, h=h, acc=acc,
             pad=90 if vertical else 140, idf=150 if vertical else 120, af=46 if vertical else 40,
             sf=30 if vertical else 26, tf=22 if vertical else 20, mw=w - (180 if vertical else 280), tb=140 if vertical else 60)
    son = re.sub(r'^(VALIDÉ|PROPOSITION) — ', '', s['son'])
    return (f"<html><head><style>{CARD_CSS % k}</style></head><body><div class='c'>"
            f"<div class='id'>{s['id']}</div><div class='cad'>{html.escape(s['cad'])} · {s['dur']:g} s</div>"
            f"<div class='a'>{html.escape(s['action'])}</div><div class='s'>{html.escape(son)}</div>"
            f"<div class='tag'>plan à générer</div></div></body></html>")

def title_html(cls, sub, w, h, size):
    css = open(os.path.join(HERE, '..', 'logo.css')).read().replace("url('fonts/saira-italic.woff2')", "url('" + FONT + "')")
    return (f"<html><head><style>{css}*{{margin:0}}body{{background:#000;width:{w}px;height:{h}px;display:flex;"
            f"align-items:center;justify-content:center}}</style></head><body><div class='logo {cls}' style='--s:{size}px'>"
            f"<div class='av'>AVENGERS</div><div class='sw2'><div class='sub'>{sub}</div><div class='rule'></div></div></div></body></html>")

def text_card_html(txt, w, h, size):
    return (f"<html><head><style>*{{margin:0}}body{{background:#000;width:{w}px;height:{h}px;display:flex;align-items:center;"
            f"justify-content:center;font-family:Helvetica,Arial,sans-serif;color:#f2f2f2;font-size:{size}px;letter-spacing:.35em}}"
            f"</style></head><body>{html.escape(txt)}</body></html>")

# ---------- vidéo ----------
def segment(s, src, png, out, W, H, vertical):
    """Un plan à la bonne durée, image active 1920x804 dans 1920x1080 (cinéma) ou 1080x1920 (vertical)."""
    d = s['dur']
    if vertical:
        fit = f"scale=-2:{H},crop={W}:{H}"
        frame = f"{fit},setsar=1"
    else:
        aw, ah = 1920, 804
        frame = f"scale={aw}:{ah}:force_original_aspect_ratio=increase,crop={aw}:{ah},pad={W}:{H}:0:{(H-ah)//2}:black,setsar=1"
    grade = "eq=saturation=0.85:contrast=1.06,noise=alls=6:allf=t"
    if src:
        vf = f"{frame},{grade},fps={FPS},tpad=stop_mode=clone:stop_duration={d},trim=duration={d},fade=t=in:d=0.12"
        cmd = ['ffmpeg', '-y', '-v', 'error', '-i', src, '-vf', vf, '-an']
    elif s['id'].startswith('T'):
        vf = (f"scale={W*2}:-2,zoompan=z='1+0.04*on/({d}*{FPS})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(d*FPS)}:s={W}x{H}:fps={FPS},"
              f"fade=t=in:st=0:d={min(4,d/2)},fade=t=out:st={d-1.2}:d=1.2")
        cmd = ['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-i', png, '-vf', vf, '-t', str(d)]
    else:
        vf = f"fps={FPS},fade=t=in:d=0.2,fade=t=out:st={max(0,d-0.2)}:d=0.2"
        cmd = ['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-i', png, '-vf', vf, '-t', str(d)]
    run(cmd + ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), out])

def voices_for(rushes, sid):
    vd = os.path.join(rushes, 'voix')
    if not os.path.isdir(vd):
        return []
    fs = []
    for f in sorted(os.listdir(vd)):
        m = VOICE_RE.match(f)
        if m and m.group(1).upper() == sid:
            fs.append((int(m.group(3) or 0), m.group(2).lower(), os.path.join(vd, f)))
    return sorted(fs)

def build(T, cls, sub, acc, rushes, outdir, vertical, tmp):
    W, H = (1080, 1920) if vertical else (1920, 1080)
    allshots = shots(T)
    if vertical:
        keep = T['short']
        allshots = [s for s in allshots if s['id'] in keep]
        t = 0.0
        for s in allshots:
            s['start'] = t; t += s['dur']
    total = sum(s['dur'] for s in allshots)
    # cartes
    jobs, segs, missing = [], [], []
    for s in allshots:
        src = os.path.join(rushes, s['id'] + '.mp4')
        s['src'] = src if os.path.exists(src) else None
        s['png'] = os.path.join(tmp, f"{s['id']}_{'v' if vertical else 'h'}.png")
        if s['id'].startswith('T'):
            jobs.append((title_html(cls, sub, W, H, 150 if vertical else 190), W, H, s['png']))
        elif not s['src']:
            missing.append(s['id'])
            cw, ch = (W, H) if vertical else (1920, 1080)
            jobs.append((card_html(s, cw, ch, acc, vertical), cw, ch, s['png']))
    # carton « PROCHAINEMENT » de la scène bonus : ajouté à la fin
    bonus = [s for s in allshots if s['txt'] == 'PROCHAINEMENT']
    endcard = os.path.join(tmp, f"end_{'v' if vertical else 'h'}.png")
    jobs.append((text_card_html('PROCHAINEMENT', W, H, 64 if vertical else 56), W, H, endcard))
    render_pngs(jobs)
    for i, s in enumerate(allshots):
        out = os.path.join(tmp, f"seg{i:03d}_{'v' if vertical else 'h'}.mp4")
        segment(s, s['src'], s['png'], out, W, H, vertical)
        segs.append(out)
    endd = 2.5
    endseg = os.path.join(tmp, f"end_{'v' if vertical else 'h'}.mp4")
    run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-i', endcard, '-vf', f'fps={FPS},fade=t=in:d=0.6,fade=t=out:st={endd-0.6}:d=0.6',
         '-t', str(endd), '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', endseg])
    segs.append(endseg); total += endd
    lst = os.path.join(tmp, f"list_{'v' if vertical else 'h'}.txt")
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in segs))
    video = os.path.join(tmp, f"video_{'v' if vertical else 'h'}.mp4")
    run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', video])
    # son
    inputs, filt, vlabels = [], [], []
    for s in allshots:
        t = s['start'] + 0.35
        for part, who, f in voices_for(rushes, s['id']):
            n = len(inputs) // 2 + 1; inputs += ['-i', f]
            fx = VOICE_FX.get(who, 'anull')
            filt.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,{fx},adelay={int(t*1000)}|{int(t*1000)}[v{n}]")
            vlabels.append(f"[v{n}]")
            t += duration(f) + 0.8
    music = os.path.join(rushes, 'musique.mp3')
    out = os.path.join(outdir, f"teaser_{cls}_{'tiktok' if vertical else 'cinema'}.mp4")
    if vlabels:
        filt.append(f"{''.join(vlabels)}amix=inputs={len(vlabels)}:normalize=0,apad=whole_dur={total}[vox]")
    if os.path.exists(music):
        n = len(inputs) // 2 + 1; inputs += ['-i', music]
        filt.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.55,afade=t=out:st={total-2}:d=2,apad=whole_dur={total}[mus]")
        if vlabels:
            filt.append("[vox]asplit=2[vox1][key]")
            filt.append("[mus][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[duck]")
            filt.append("[duck][vox1]amix=inputs=2:normalize=0[aout]")
        else:
            filt.append("[mus]anull[aout]")
    elif vlabels:
        filt.append("[vox]anull[aout]")
    if filt:
        run(['ffmpeg', '-y', '-v', 'error', '-i', video] + inputs + ['-filter_complex', ';'.join(filt),
             '-map', '0:v', '-map', '[aout]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(total), out])
    else:
        run(['ffmpeg', '-y', '-v', 'error', '-i', video, '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
             '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-t', str(total), out])
    return out, total, missing

def main():
    film, rushes, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
    T, cls, sub, acc = FILMS[film]
    os.makedirs(outdir, exist_ok=True)
    tmp = tempfile.mkdtemp()
    try:
        for vertical in (False, True):
            out, total, missing = build(T, cls, sub, acc, rushes, outdir, vertical, tmp)
            print(f"{out} · {total:.1f} s · plans manquants : {', '.join(missing) or 'aucun'}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == '__main__':
    main()
