"""Reel 9:16 v6 — trailer Rifatto ep.04 nello stile della serie Calì & Mel (kit.css + stampa risograph):
mondo «schermo» con le finestre a bordo d'inchiostro, mondo «reazione» rosa con Mel in primo piano e la fascia nera,
cartello finale nero. Stesso racconto, voce, sigla intera e audio del reel v5.
uso: python3 reel6.py [start end]"""
import sys, os, json, asyncio, subprocess as sp, numpy as np, cv2
_a = sys.argv[:]; sys.argv = [sys.argv[0]]
import reel5 as B
sys.argv = _a
Q, P = B.Q, B.P
W, H, FPS = 1080, 1920, 24
lerp, ease, cl = Q.lerp, Q.ease, Q.cl
D = '/home/claude/amarelli/ep/r6/'
SEG, VO, START = B.SEG, B.VO, B.START
HOOK, T_BB, T_VOI, T_YT, CALI_T0, TOTAL, N = B.HOOK, B.T_BB, B.T_VOI, B.T_YT, B.CALI_T0, B.TOTAL, B.N
vt, VIZ, SPOT_T0, SPOT_LEN = B.vt, B.VIZ, B.SPOT_T0, B.SPOT_LEN
events = B.events

sys.path.insert(0, '/home/claude/repos/c.labstudio/social/cali-e-mel')
import kit
CSS_EXTRA = '''
#root{background:var(--paper)}
.scr{background:#e9e4da radial-gradient(rgba(22,19,15,.1) 1.6px,transparent 2px) 0 0/32px 32px}
.win{left:50px;top:470px;width:980px}
.win img.c{display:block;width:100%;height:auto}
.kick{left:60px;top:400px;font-size:34px}
.kick b{display:inline-block;padding:12px 20px;border-radius:999px;color:#fff8ea}
.kick b.prima{background:var(--ink)} .kick b.dopo{background:var(--red)} .kick b.bb{background:#256B5E}
.tag{position:absolute;padding:16px 26px 18px;border:6px solid var(--ink);border-radius:18px;font:900 44px/1 "Outfit",sans-serif;letter-spacing:-.02em;background:#fff;box-shadow:8px 8px 0 var(--ink);white-space:nowrap}
.tag.no{background:#ffd9d4;color:#a11b10} .tag.ok{background:#d4f5dc;color:#17632b} .tag.yt{background:#fff0a8}
#cap{position:absolute;left:60px;right:60px;top:150px;font:900 108px/.95 "Outfit",sans-serif;letter-spacing:-.045em}
#cap em{font-style:normal;color:var(--note)}
#yt{position:absolute;right:50px;top:60px;padding:12px 20px 12px 18px;border-radius:999px;background:var(--cobalt);color:#fff;font:700 26px/1 "Space Mono",monospace;z-index:40}
#yt small{display:block;margin-top:6px;font-size:18px;opacity:.85}
#series{position:absolute;left:60px;top:58px;font:900 52px/1 "Outfit",sans-serif;letter-spacing:-.03em;z-index:40}
#series small{display:block;margin-top:6px;font:700 22px/1 "Space Mono",monospace;letter-spacing:.04em}
#sub{position:absolute;left:50px;right:370px;top:1560px;text-align:left;z-index:30}
#q{position:absolute;font:900 170px/1 "Outfit",sans-serif;color:var(--red);-webkit-text-stroke:6px var(--ink);paint-order:stroke fill;z-index:26}
#sub span{display:inline;padding:6px 16px;line-height:1.55;background:var(--ink);color:#fff8ea;font:800 50px/1.55 "Figtree",sans-serif;-webkit-box-decoration-break:clone;box-decoration-break:clone;border-radius:12px}
#conc{position:absolute;left:0;right:0;bottom:34px;text-align:center;font:700 20px/1 "Space Mono",monospace;color:rgba(22,19,15,.65);z-index:40}
#mel{position:absolute;width:300px;height:600px;z-index:20}
#mel img{width:100%;height:100%;object-fit:contain;object-position:bottom}
.react .band{top:1130px;left:70px;right:70px;font-size:74px}
.react .band small{display:block;margin-top:16px;font:700 32px/1.2 "Space Mono",monospace;color:#fff8ea;letter-spacing:.02em}
#face{position:absolute;left:190px;top:260px;width:700px;height:1400px}
#face img{width:100%;height:100%;object-fit:contain;object-position:top}
#sEnd h2 em{color:var(--pink)}
#hug{position:absolute;left:90px;top:860px;width:900px;height:920px}
#hug img{width:100%;height:100%;object-fit:contain;object-position:bottom}
.stamp{position:absolute;left:110px;top:1400px;padding:18px 34px 22px;border:12px solid #1e9650;border-radius:24px;color:#1e9650;background:rgba(255,248,234,.94);
 font:900 104px/1 "Outfit",sans-serif;letter-spacing:-.03em;text-transform:uppercase;transform:rotate(-11deg);z-index:35}
.stamp small{display:block;font:800 44px/1 "Figtree",sans-serif;text-transform:none;letter-spacing:0;margin-top:6px}
'''
BODY = '''
<div id="world" class="clip scr">
  <div id="cap"></div>
  <p class="kick" id="kick"><b></b></p>
  <div class="win" id="win"><div class="bar"><i></i><i></i><i></i><b id="wbar">amarelli.it</b></div><img class="c" id="wimg" src=""></div>
  <div class="tag" id="tag"></div>
  <div id="face"><img id="faceimg" src="assets/mel_v0.png"></div>
  <div class="band" id="band"></div>
  <h2 id="endh"></h2><p class="ep" id="endep"></p>
  <div id="hug"><img src="assets/abbraccio.png"></div>
  <div class="stamp" id="stamp">Approved<small>by Calì 🐾</small></div>
</div>
<div id="mel"><img id="melimg" src="assets/mel_v0.png"></div>
<div id="q">?</div>
<div id="series">Rifatto.<small>EP.04 · AMARELLI</small></div>
<div id="yt">▶ puntata intera su YouTube<small>strumenti e tempo nel video intero</small></div>
<div id="sub"></div>
<div id="conc">concept non ufficiale · non affiliato né commissionato da Amarelli</div>
'''
JS = '''
window.S = (st) => {
  const $ = (id) => document.getElementById(id);
  const w = $('world'); w.className = 'clip ' + st.world; if (st.world === 'end') w.id = 'world', w.style.background = '#16130f'; else w.style.background = '';
  const show = (id, on, op, tr) => { const e = $(id); e.style.display = on ? '' : 'none'; if (on) { e.style.opacity = op ?? 1; e.style.transform = tr || ''; } };
  show('cap', !!st.cap, st.capA); if (st.cap) $('cap').innerHTML = st.cap;
  show('kick', !!st.kick, st.kickA, `scale(${st.kickS ?? 1})`); if (st.kick) { $('kick').firstChild.className = st.kickC; $('kick').firstChild.textContent = st.kick; }
  show('win', !!st.win, 1, `translate(${st.winX||0}px,${st.winY||0}px) rotate(${st.winR||0}deg) scale(${st.winS||1})`); if (st.win) { $('wimg').src = st.win; $('wbar').textContent = st.bar; }
  show('tag', !!st.tag, st.tagA, `rotate(${st.tagR||-3}deg) scale(${st.tagS ?? 1})`); if (st.tag) { $('tag').className = 'tag ' + st.tagC; $('tag').textContent = st.tag; $('tag').style.left = st.tagX + 'px'; $('tag').style.top = st.tagY + 'px'; }
  show('face', !!st.face); if (st.face) $('faceimg').src = st.face;
  show('band', !!st.band, st.bandA, `translateY(${st.bandY||0}px)`); if (st.band) $('band').innerHTML = st.band;
  show('endh', !!st.endh, st.endA); if (st.endh) { $('endh').innerHTML = st.endh; $('endh').style.cssText += ';position:absolute;left:90px;right:90px;top:300px;font:900 104px/.96 Outfit,sans-serif;letter-spacing:-.045em;color:#fff8ea'; }
  show('endep', !!st.endep, st.endA); if (st.endep) { $('endep').innerHTML = st.endep; $('endep').style.cssText += ';position:absolute;left:94px;top:780px;font:700 32px/1.45 "Space Mono",monospace;color:#ffc21a'; }
  show('hug', !!st.hug, st.hugA, `scale(${st.hugS ?? 1})`); show('stamp', !!st.stamp, st.stampA, `rotate(-11deg) scale(${st.stampS ?? 1})`);
  show('mel', !!st.mel, 1); if (st.mel) { $('melimg').src = st.mel; $('mel').style.left = st.melX + 'px'; $('mel').style.top = st.melY + 'px'; $('mel').style.width = st.melW + 'px'; $('mel').style.height = st.melH + 'px'; }
  show('q', !!st.q, st.qA, `rotate(14deg) scale(${st.qS ?? 1})`); if (st.q) { $('q').style.left = st.qX + 'px'; $('q').style.top = st.qY + 'px'; }
  show('yt', !!st.yt, st.ytA); show('series', !!st.series); show('conc', !!st.conc);
  $('sub').innerHTML = st.sub ? '<span>' + st.sub + '</span>' : '';
  const imgs = [...document.images].filter(i => i.offsetParent !== null);
  return Promise.all(imgs.map(i => i.complete ? 1 : new Promise(r => { i.onload = i.onerror = r; })));
};
'''

def build_html():
    html = kit.page(TOTAL, BODY, '', CSS_EXTRA)
    html = html.replace('<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>', '')
    i = html.index('<script>'); j = html.index('</script>', i)
    html = html[:i] + '<script>' + JS + html[j:]
    open(D + 'index.html', 'w').write(html)

def pop(age, d=0.32):
    if age < 0: return 0, 0.75
    q = cl(age / d); s = 1 + 0.18 * np.sin(q * np.pi) * (1 - q) if q < 1 else 1
    return min(1, q * 2), lerp(0.75, 1, ease(q)) * (1 if q >= 1 else s)

def sub_at(t):
    for t0, a, text in VO:
        ln = len(a) / Q.SR if hasattr(Q, 'SR') else len(a) / 48000
        if t0 <= t < t0 + ln + 0.15:
            rows = P.wrap(text, B.SUBF, 640); ch = [rows[k:k + 2] for k in range(0, len(rows), 2)]
            L = sum(len(' '.join(c)) for c in ch); tt = t0
            for c in ch:
                dt = ln * len(' '.join(c)) / max(1, L)
                if tt <= t < tt + dt + 0.12: return ' '.join(c)
                tt += dt
    return ''

TAGS = {k: v for k, v in B.LABS.items()}
sys.path.insert(0, '/home/claude/amarelli/mel'); import rig
_env = np.clip((20 * np.log10(np.array([np.sqrt((vt[f * 2000:(f + 1) * 2000] ** 2).mean() + 1e-12) for f in range(N)]) + 1e-9) + 42) / 30, 0, 1)
_pt = [g[0] + ta for g in SEG if g[4] == 'PRIMA' for (ta, kd, tx, ok) in B.LABS.get(g[3], []) if not ok]
PERP = rig.perp_env(_pt, N)
POSE = rig.pose_track(rig.lipsync(vt[:int(TOTAL * 48000)], 48000, N, tag='reel'), _env, PERP)
os.makedirs(D + 'mf', exist_ok=True)
def MP(f, h):
    m, hd, br, sw, nd = POSE[min(f, N - 1)]
    im = rig.mel_frame(m, hd, br, sw, nd, h=int(h)); p = f'{D}mf/{f % 8}_{int(h)}.png'; cv2.imwrite(p, im); return f'mf/{f % 8}_{int(h)}.png?{f}'
def QM(st, f):
    p = PERP[min(f, N - 1)]
    if p > 0.02 and st.get('mel'): st.update(q=True, qA=min(1, p * 2), qS=0.6 + 0.4 * p, qX=st['melX'] + st['melW'] * 0.72, qY=st['melY'] - 60)
WARR = {}
def win_img(t, f):
    w, cam = B.screen(t)
    if w is None: return None
    p = f'{D}wf/{f % 8}.jpg'; cv2.imwrite(p, cv2.resize(w, (966, 543), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
    return f'wf/{f % 8}.jpg?{f}'

def state(f):
    t = f / FPS; s0, d, kind, ref, pill = [g for g in SEG if g[0] <= t][-1]; r = t - s0
    st = dict(world='scr', series=True, conc=True, yt=t >= 2.0 and t < CALI_T0, ytA=ease(cl((t - 2.0) * 3)), sub=sub_at(t))
    v = VIZ[min(f, N - 1)]
    if ref == 'hook':
        st.update(world='react', series=False, cap='Ho rifatto il sito<br>di <em>Amarelli.</em>', capA=ease(cl(r * 3)))
        h = Q.hero(r * FPS / (len(Q.hero_frames()) - 1)); p = f'{D}wf/{f % 8}.jpg'; cv2.imwrite(p, cv2.resize(h, (966, 543), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
        a, s = pop(r - 0.1, 0.45)
        st.update(win=f'wf/{f % 8}.jpg?{f}', bar='amarelli · lo spettacolo', winS=s, winY=lerp(60, 0, ease(cl(r / 0.5))), winR=-1.5)
        st.update(mel=MP(f, 660), melX=700, melY=1080, melW=330, melH=660)
        return st
    if ref == 'ciao':
        st.update(world='react', face=MP(f, 1400), band='Ciao, sono Mel.<br>Questo è <em>Rifatto.</em>', bandA=ease(cl(r * 4)), bandY=lerp(40, 0, ease(cl(r * 4))), sub='')
        return st
    if ref == 'voi':
        a, s = pop(r - 0.2, 0.4)
        st.update(world='react', face=MP(f, 1400), band='E voi cosa ne pensate?<br>Vale la pena farlo vedere <em>ad Amarelli?</em><small>👍 lasciate un like · 💬 scrivetelo nei commenti</small>', bandA=a, bandY=lerp(40, 0, ease(cl(r * 3))), sub='')
        return st
    if ref == 'yt':
        st.update(world='end', yt=False, series=False, endh='Strumenti e tempo?<br>Nel video intero,<br><em>su YouTube.</em>', endep='Rifatto · ep.04 · Amarelli<br>E voi? Like o commento 👇', endA=ease(cl(r * 3)))
        if t < CALI_T0: st.update(mel=MP(f, 760), melX=620, melY=1040, melW=380, melH=760)
        else:
            k = t - CALI_T0; st.update(hug=True, hugA=ease(cl(k / 0.25)), hugS=lerp(0.86, 1, ease(cl(k / 0.3))) + 0.012 * np.sin(k * 3))
            a, s = pop(k - 0.7, 0.22); st.update(stamp=a > 0, stampA=a, stampS=lerp(1.5, 1, ease(cl((k - 0.7) / 0.18))))
            st['sub'] = ''
        return st
    # mondo schermo: PRIMA / DOPO / brand book
    kc = {'PRIMA': ('PRIMA · il sito di oggi', 'prima'), 'DOPO': ('DOPO · il concept', 'dopo')}.get(pill, ('BRAND BOOK E SPOT', 'bb'))
    a, s = pop(r, 0.3)
    st.update(kick=kc[0], kickC=kc[1], kickA=a, kickS=s)
    if ref in B.TOPIC: st.update(cap=B.TOPIC[ref], capA=ease(cl(r * 3)) if pill == 'PRIMA' else 1)
    wi = win_img(t, f); bar = 'amarelli.it · oggi' if pill == 'PRIMA' else ('amarelli · concept' if pill == 'DOPO' else 'brand book · concept')
    if ref == 'bb' and r >= 4.0: bar = 'lo spot · concept'
    _, cam = B.screen(t); zs = 1 + (cam[0] - 1) * 0.12 if cam else 1
    st.update(win=wi, bar=bar, winS=zs * lerp(0.94, 1, ease(cl(r / 0.35))), winY=lerp(40, 0, ease(cl(r / 0.35))), winR=-1.2 if pill == 'PRIMA' else 1.0)
    labs = TAGS.get(ref, [])
    cur = [l for l in labs if r >= l[0]]
    if cur:
        ta, kd, tx, ok = cur[-1]; a, s = pop(r - ta, 0.3)
        st.update(tag=tx, tagC='ok' if ok else 'no', tagA=a, tagS=s, tagX=80 if ok else 90, tagY=990, tagR=-2.5 if ok else 2.5)
        if kd == 'YOUTUBE': st.update(tagC='yt')
    st.update(mel=MP(f, 620), melX=750, melY=1080, melW=310, melH=620); QM(st, f)
    return st

async def render_async(path, a, b):
    from playwright.async_api import async_playwright
    enc = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', path], stdin=sp.PIPE)
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
        pg = await br.new_page(viewport={'width': W, 'height': H})
        await pg.goto('file://' + D + 'index.html'); await pg.wait_for_timeout(800)
        for f in range(a, b):
            await pg.evaluate('st => S(st)', state(f))
            enc.stdin.write(await pg.screenshot(type='jpeg', quality=90))
        await br.close()
    enc.stdin.close(); enc.wait()

def render(path, a=0, b=None):
    B.SPOT_FR = B.spot_load(); build_html()
    asyncio.run(render_async(path, a, b or N))

if __name__ == '__main__':
    print('reel', round(TOTAL, 1), 's, sigla a', round(HOOK, 2))
    a = int(float(sys.argv[1]) * FPS) if len(sys.argv) > 2 else 0; b = int(float(sys.argv[2]) * FPS) if len(sys.argv) > 2 else None
    render(Q.E + 'out/reel6_v.mp4' if b is None else '/tmp/reel6_test.mp4', a, b)
