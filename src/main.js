/* Green Studio : écran de prise (caméra, détourage, décors, prompteur, enregistrement). Sorti de index.html. */
import "@fontsource-variable/inter/index.css"; // police façon Apple, incluse dans l’app (hors ligne)
/* ---------- Journal de diagnostic (sur le téléphone ; partagé seulement à la demande) ---------- */
const APP_VERSION = typeof __APP_VERSION__ !== "undefined" ? __APP_VERSION__ : "dev";
const LOG_KEY = "gs.log";
window.gsLog = (lvl, msg) => logEvent(lvl, msg); // journal accessible au montage
function logEvent(lvl, msg) {
  try {
    const l = JSON.parse(localStorage.getItem(LOG_KEY) || "[]"); l.push({ t: Date.now(), lvl, msg: String(msg).slice(0, 600) });
    localStorage.setItem(LOG_KEY, JSON.stringify(l.slice(-200)));
  } catch {}
}
addEventListener("error", (e) => logEvent("erreur", `${e.message} @ ${(e.filename || "").split("/").pop()}:${e.lineno}`));
addEventListener("unhandledrejection", (e) => logEvent("erreur", "promesse : " + (e.reason?.stack || e.reason?.message || e.reason)));
for (const k of ["error", "warn"]) { const f = console[k].bind(console); console[k] = (...a) => { logEvent(k === "error" ? "erreur" : "alerte", a.map((x) => x?.stack || x?.message || (typeof x === "object" ? JSON.stringify(x) : x)).join(" ")); f(...a); }; }
logEvent("info", `démarrage ${APP_VERSION}`);
function logReport() {
  let l = []; try { l = JSON.parse(localStorage.getItem(LOG_KEY) || "[]"); } catch {}
  const d = window.gsDebug ?? {}; let st = {}; try { st = { moteur: d.engine, modele: d.model, camera: d.cam, lumiere: d.light }; } catch {}
  return [`Green Studio ${APP_VERSION}`, `Appareil : ${navigator.userAgent}`, `Écran : ${screen.width}×${screen.height} @${devicePixelRatio}`,
    `État : ${JSON.stringify(st)}`, "", ...l.map((e) => `${new Date(e.t).toISOString()} [${e.lvl}] ${e.msg}`)].join("\n");
}

// App Android (Capacitor) : tout est déjà dans l'APK, pas de service worker ; enregistrement vers la Galerie et partage natif.
const NATIVE = !!window.Capacitor?.isNativePlatform?.();
const nativeP = NATIVE ? import("/src/native.ts") : null;
// Moteur : natif (caméra + détourage + rendu + enregistrement dans Android) dans l'app, web sinon ou en secours.
let ENGINE = "web"; try { ENGINE = NATIVE ? localStorage.getItem("gs.engine") || "native" : "web"; } catch { ENGINE = NATIVE ? "native" : "web"; }
let nativeFailed = null; try { nativeFailed = sessionStorage.getItem("gs.nativeFailed"); } catch {}
if (nativeFailed && ENGINE === "native") ENGINE = "web"; // le moteur natif a échoué pendant cette session : moteur web jusqu'au prochain lancement
if (NATIVE) document.documentElement.classList.add("app");
let nativeOn = false, nativeCam = null, St = null;
if (!NATIVE && "serviceWorker" in navigator && location.protocol.startsWith("http")) navigator.serviceWorker.register("/sw.js?v=" + encodeURIComponent(APP_VERSION)).catch(() => {});
/** Enregistre une vidéo : Galerie (app Android) ou téléchargement (navigateur). */
async function saveBlob(blob, name) {
  if (!NATIVE) { const u = URL.createObjectURL(blob), a = document.createElement("a"); a.href = u; a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 60000); return; }
  const n = await nativeP; toast("Enregistrement dans la Galerie…", 60000);
  await n.saveToGallery(blob, name, (p) => toast(`Enregistrement dans la Galerie… ${Math.round(p * 100)} %`, 60000));
  toast("✓ Enregistrée dans la Galerie (Movies › Green Studio).", 4000);
}
async function shareBlob(blob, name) { const n = await nativeP; toast("Préparation du partage…", 60000); await n.shareVideo(blob, name); $("toast").hidden = true; }
// Stockage progressif OPTIONNEL : si le module est indisponible (page sans Vite), repli sur l'ancien tableau en mémoire.
const modP = Promise.all([import("/src/core/storage.ts"), import("/src/core/recovery.ts")]).catch((e) => { console.warn("stockage progressif indisponible", e); return null; });
const backendP = modP.then((m) => (m ? m[0].openBackend() : null)).catch(() => null);
// File des prises non encore téléchargées (récupérées après crash ou fermées sans téléchargement) : proposées au démarrage.
let pendingRecs = [];
backendP.then(async (b) => {
  if (!b) return; await (await modP)[1].recoverInterrupted(b);
  const all = await b.listMeta();
  for (const m of all) if (m.status === "failed") b.remove(m.id).catch(() => {}); // libère le quota
  pendingRecs = all.filter((m) => m.status === "recovered" && !m.seen).sort((a, c) => c.startedAt - a.startedAt);
  if (pendingRecs.length) { toast(`${pendingRecs.length} prise(s) interrompue(s) récupérée(s) — aussi dans « Mes prises ».`, 6000); showPending(); }
}).catch(() => {});
let writer = null, chunks = [];
const $ = (id) => document.getElementById(id);
let W = 1080, H = 1920; const TA = 9 / 16;
// MediaPipe hébergé avec l'app (copié par scripts/copy-mediapipe.mjs, version = package.json), CDN en secours.
const MPV = "0.10.21", MP_BASES = [new URL(`/mediapipe/${MPV}`, location.href).href, `https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@${MPV}`];
const MODELS = {
  // Fichier livré avec l'app d'abord (hors ligne), sinon téléchargement.
  fast: { id: "fast", urls: [new URL("/models/selfie_segmenter.tflite", location.href).href, "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite"], multi: false },
  hq: { id: "hq", urls: [new URL("/models/selfie_multiclass_256x256.tflite", location.href).href, "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite"], multi: true },
};
let quality = "auto"; try { quality = localStorage.getItem("gs.q") || "auto"; } catch {}

const video = $("cam"), canvas = $("out");
const gl = canvas.getContext("webgl2", { alpha: false, antialias: false, powerPreference: "high-performance" });
const showErr = (m) => { $("err").hidden = !m; $("err").textContent = m || ""; if (m && $("start").hidden) toast(m); };
let toastT; function toast(m, ms = 5000) { const t = $("toast"); t.textContent = m; t.hidden = false; clearTimeout(toastT); toastT = setTimeout(() => (t.hidden = true), ms); }
const setAi = (s, t) => { const c = $("ai"); c.className = "chip " + s; c.textContent = t; };
if (!gl) showErr("WebGL2 indisponible sur cet appareil.");

/* ---------- Compositeur WebGL2 ---------- */
const VS = `#version 300 es
in vec2 p; out vec2 v;
void main(){ v = vec2(p.x*.5+.5, .5-p.y*.5); gl_Position = vec4(p,0.,1.); }`;
const FS = `#version 300 es
precision highp float; in vec2 v; out vec4 o;
uniform sampler2D uCam,uBg,uMask,uBg2,uGF; uniform float uUseGF; uniform float uBlurBg; /* décor « Flou » : vrai fond flouté */ uniform vec4 uHarm; /* harmonisation : teinte (rgb), luminosité (a) */
uniform vec2 uBS2,uBO2; uniform float uMix;
uniform vec4 uKey; uniform vec2 uKeyS; /* vrai fond vert : (U, V de la couleur du fond, tolérance, actif) ; (douceur, anti-reflet) */
uniform vec2 uMO,uMS;
uniform vec2 uSL; uniform float uSkin; // retouche du sujet : (courbe de lumière, chaleur), lissage de peau // zone de l'image caméra analysée par l'IA (décalage, taille) : le masque ne couvre que cette zone // fondu enchaîné entre l'ancien et le nouveau décor
uniform vec2 uCS,uCO,uBS,uBO,uEdge; uniform float uMir,uBr,uCt,uSa;
uniform vec2 uPx,uSub; uniform vec3 uFx; // uFx = (anti-halo, lumière du décor, ombre)
vec3 grade(vec3 c){ c+=uBr; c=(c-.5)*uCt+.5; float l=dot(c,vec3(.2126,.7152,.0722)); return clamp(mix(vec3(l),c,uSa),0.,1.); }
float M(vec2 c){ return texture(uMask,(c-uMO)/uMS).r; }
// bords de l'image caméra adoucis (si elle ne couvre pas tout le cadre) au lieu d'une coupure nette
float inside(vec2 c){ vec2 e = smoothstep(vec2(0.),vec2(.012),c)*smoothstep(vec2(0.),vec2(.012),1.-c); return e.x*e.y; }
float refined(vec2 cu){
  float m0 = M(cu);
  // Loin des contours (masque plein ou vide sur tout le voisinage), le filtrage ne change rien : 5 lectures au lieu de 33.
  // C'est le cas de la grande majorité des pixels : gros gain de GPU, de chaleur et de batterie.
  if (m0 < .01 || m0 > .99) {
    vec2 r = uPx*14.;
    float s4 = M(cu+vec2(r.x,0.)) + M(cu-vec2(r.x,0.)) + M(cu+vec2(0.,r.y)) + M(cu-vec2(0.,r.y));
    if (m0 < .01 ? s4 < .04 : s4 > 3.96) return m0;
  }
  vec3 c0 = texture(uCam,cu).rgb;
  float sw = 1., sm = m0;
  for (int i=0;i<8;i++){
    float an = 0.7853982*float(i);
    vec2 d = vec2(cos(an),sin(an));
    for (int k=0;k<2;k++){
      vec2 o = d*uPx*(k==0?6.:14.);
      vec3 df = texture(uCam,cu+o).rgb-c0;
      float w = exp(-dot(df,df)*30.);
      sw += w; sm += w*M(cu+o);
    }
  }
  return sm/sw;
}
vec2 camUV(vec2 sv){ return vec2(mix(sv.x,1.-sv.x,uMir), sv.y)*uCS+uCO; }
vec3 camBlur(vec2 s0){ vec3 acc=vec3(0.); for(int i=0;i<12;i++){ float an=.5236*float(i)+.26; vec2 d=vec2(cos(an),sin(an)*.5625);
  acc+=texture(uCam,camUV(s0+d*.03)).rgb+texture(uCam,camUV(s0+d*.065)).rgb; } return acc/24.; }
float mq(vec2 sv){ vec2 c=camUV(sv); return smoothstep(uEdge.x,uEdge.y,M(c))*inside(c); }
const vec2 R[6] = vec2[6](vec2(1.,0.),vec2(.5,.866),vec2(-.5,.866),vec2(-1.,0.),vec2(-.5,-.866),vec2(.5,-.866));
vec2 rgbUV(vec3 c){ return vec2(c.r*-.169+c.g*-.331+c.b*.5+.5, c.r*.5+c.g*-.419+c.b*-.081+.5); }
/* Incrustation façon OBS : distance de chrominance au fond (moyennée sur 3×3), seuil « tolérance », bord adouci (puissance 1,5). */
float keyDist(vec2 cu){ float d=0.; for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++) d+=distance(rgbUV(texture(uCam,cu+vec2(float(i),float(j))*uPx*1.5).rgb),uKey.xy); return d/9.; }
void main(){
  vec2 s0 = v-uSub; vec2 cu = camUV(s0);
  vec3 cam = texture(uCam,cu).rgb;
  vec3 bg; if (uBlurBg > .5) bg = grade(camBlur(v-uSub)*.92); else bg = grade(texture(uBg,v*uBS+uBO).rgb);
  if (uMix < .999) bg = mix(grade(texture(uBg2,v*uBS2+uBO2).rgb), bg, uMix);
  // contours fins (filtre guidé) : alpha = a·I + b, avec I la luminosité de l'image en pleine résolution → mèches, cheveux
  float base = refined(cu);
  if (uUseGF > .5){ vec2 ab = texture(uGF,cu).rg; float I = dot(texture(uCam,cu).rgb, vec3(.299,.587,.114)); base = clamp(ab.x*I+ab.y, 0., 1.); }
  float a = smoothstep(uEdge.x,uEdge.y,base);
  if (uKey.w > .5) {
    // garde-fou : l'IA délimite largement la personne (masque élargi) ; dedans, c'est la couleur qui décide (cheveux au pixel près)
    vec2 r = uPx*28.; float g = max(max(M(cu), max(M(cu+vec2(r.x,0.)), M(cu-vec2(r.x,0.)))), max(M(cu+vec2(0.,r.y)), M(cu-vec2(0.,r.y))));
    float d = keyDist(cu), bm = d - uKey.z;
    a = pow(clamp(bm/uKeyS.x,0.,1.),1.5) * smoothstep(.02,.3,g);
    float sp = pow(clamp(bm/uKeyS.y,0.,1.),1.5), l = dot(cam,vec3(.2126,.7152,.0722)); cam = mix(vec3(l), cam, sp); // reflet vert retiré
  }
  a*=inside(cu);
  vec2 asp = vec2(1., 1.7778); // pixels ~carrés à l'écran 9:16
  if (uFx.z>.001 && a<.999){ // ombre portée douce, décalée vers le bas/droite
    float sh = mq(s0-vec2(.012,.008)*asp)*.25;
    for(int i=0;i<6;i++) sh += mq(s0-vec2(.012,.008)*asp+R[i]*.02*asp)*.125;
    bg *= 1.-uFx.z*.65*sh;
  }
  if (a>.02 && (uFx.x>.001 || uFx.y>.001)){
    float ab = mq(s0)*.25; for(int i=0;i<6;i++) ab += mq(s0+R[i]*.018*asp)*.125; // alpha flouté : <1 près du bord
    float inner = a*(1.-ab);
    if (uFx.y>.001){ // light wrap : le décor « enveloppe » légèrement le bord
      vec3 bl = vec3(0.); for(int i=0;i<6;i++) bl += grade(texture(uBg,(v+R[i]*.03*asp)*uBS+uBO).rgb)/6.;
      cam += (bl-cam)*clamp(uFx.y*inner*2.2,0.,.6);
    }
    float band = clamp(4.*a*(1.-a)+2.*inner,0.,1.);
    if (uFx.x>.001 && band>.02){
      // Anti-halo : couleur du sujet (F, juste à l'intérieur) et du VRAI fond derrière la personne (B, juste à l'extérieur).
      // 1) un pixel de bord qui a la couleur du fond (fenêtre lumineuse, mur blanc…) est retiré : alpha estimé sur l'axe F→B ;
      // 2) les pixels gardés sont « dé-mélangés » : on retire la part de couleur du fond réel (plus de liseré clair).
      vec3 F=vec3(0.),B=vec3(0.); float Wf=0.,Wb=0.;
      for(int i=0;i<6;i++){
        vec2 sv=s0+R[i]*.016*asp; float m=mq(sv); vec3 c=texture(uCam,camUV(sv)).rgb;
        float wf=smoothstep(.8,.97,m), wb=1.-smoothstep(.03,.25,m); F+=wf*c; Wf+=wf; B+=wb*c; Wb+=wb;
        vec2 so=s0+R[i]*.034*asp; float wo=1.-smoothstep(.03,.25,mq(so)); B+=wo*texture(uCam,camUV(so)).rgb; Wb+=wo;
      }
      float k=clamp(uFx.x*band,0.,.9);
      if (Wf>.3){
        F/=Wf;
        if (Wb>.3){
          B/=Wb; vec3 d=F-B; float den=dot(d,d);
          if (den>.004){ float ac=clamp(dot(cam-B,d)/den,0.,1.); a=mix(a,min(a,ac),clamp(k*1.2,0.,.95)); }
          if (a>.06) cam=mix(cam,clamp((cam-(1.-a)*B)/a,0.,1.),k);
        } else cam=mix(cam,F,k);
      }
    }
  }
  if (a>.02){ // retouche du sujet seulement (le décor n'est pas touché)
    if (uSkin>.001){ // lissage de peau : moyenne des voisins de couleur proche (les contours, yeux, lunettes restent nets)
      vec3 sm=cam; float sw=1.;
      for(int i=0;i<8;i++){ float an=.7853982*float(i)+.39; vec3 c=texture(uCam,cu+vec2(cos(an),sin(an))*uPx*4.5).rgb; vec3 df=c-cam; float w=exp(-dot(df,df)*140.); sm+=w*c; sw+=w; }
      cam=mix(cam,sm/sw,uSkin);
    }
    cam = 1.-pow(1.-clamp(cam,0.,1.),vec3(uSL.x)); // éclaircit les ombres et les tons moyens sans brûler les hautes lumières
    cam *= vec3(1.+uSL.y*.07,1.,1.-uSL.y*.07);
    cam = clamp(cam*uHarm.rgb*uHarm.a, 0., 1.);
  }
  o = vec4(mix(bg,cam,a),1.);
}`;
function sh(t, s) { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; }
const prog = gl.createProgram();
gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS));
gl.linkProgram(prog); gl.useProgram(prog);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,1,-1,-1,1,1,1]), gl.STATIC_DRAW);
const loc = gl.getAttribLocation(prog, "p"); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
const U = {}; for (const n of ["uKey","uKeyS","uBlurBg","uHarm","uGF","uUseGF","uSL","uSkin","uMO","uMS","uCam","uBg","uMask","uBg2","uBS2","uBO2","uMix","uCS","uCO","uBS","uBO","uEdge","uMir","uBr","uCt","uSa","uPx","uSub","uFx"]) U[n] = gl.getUniformLocation(prog, n);
gl.uniform1i(U.uCam, 0); gl.uniform1i(U.uBg, 1); gl.uniform1i(U.uMask, 2); gl.uniform1i(U.uBg2, 3); gl.uniform1i(U.uGF, 4); gl.uniform1f(U.uUseGF, 0); gl.uniform1f(U.uMix, 1); gl.uniform2f(U.uMO, 0, 0); gl.uniform2f(U.uMS, 1, 1);
function tex(unit) { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t);
  for (const [k, val] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR],[gl.TEXTURE_MAG_FILTER, gl.LINEAR],[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, val);
  return t; }
const tCam = tex(0), tBg = tex(1), tMask = tex(2);
gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
gl.activeTexture(gl.TEXTURE2); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, 1, 1, 0, gl.RED, gl.UNSIGNED_BYTE, new Uint8Array([255]));

/* ---------- Contours fins : filtre guidé (He et al.) sur le GPU ----------
   Le masque de l'IA est grossier (256×256). On l'affine en le « guidant » par l'image caméra : dans chaque petite zone,
   alpha ≈ a·luminosité + b ; a et b sont estimés sur le masque puis appliqués à l'image en pleine résolution, ce qui
   reconstitue les mèches et les contours fins. 6 passes rapides à ≤ 960 px. Repli automatique si le GPU ne le permet pas. */
const GF_VS = `#version 300 es
in vec2 p; out vec2 v; void main(){ v = p*.5+.5; gl_Position = vec4(p,0.,1.); }`;
const GF_PREP = `#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D uCam,uMask; uniform vec2 uMO,uMS;
void main(){ float I = dot(texture(uCam,v).rgb, vec3(.299,.587,.114)); float p = texture(uMask,(v-uMO)/uMS).r; o = vec4(I,p,I*p,I*I); }`;
const GF_BLUR = `#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D uT; uniform vec2 uD;
void main(){ vec4 s=vec4(0.); for(int i=-6;i<=6;i++) s+=texture(uT,v+uD*float(i)); o=s/13.; }`;
const GF_COEF = `#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D uT; uniform float uEps;
void main(){ vec4 m=texture(uT,v); float va=m.w-m.x*m.x, cv=m.z-m.x*m.y; float a=cv/(va+uEps); o=vec4(a, m.y-a*m.x, 0., 1.); }`;
const GF = (() => {
  try {
    if (!gl || !gl.getExtension("EXT_color_buffer_float")) return null;
    const mk = (fs) => { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, GF_VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.bindAttribLocation(p, 0, "p"); gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); return p; };
    const g = { prep: mk(GF_PREP), blur: mk(GF_BLUR), coef: mk(GF_COEF), fb: gl.createFramebuffer(), t: [], w: 0, h: 0, u: {} };
    for (const [pn, names] of [["prep", ["uCam", "uMask", "uMO", "uMS"]], ["blur", ["uT", "uD"]], ["coef", ["uT", "uEps"]]]) for (const n of names) g.u[pn + n] = gl.getUniformLocation(g[pn], n);
    gl.useProgram(g.prep); gl.uniform1i(g.u.prepuCam, 0); gl.uniform1i(g.u.prepuMask, 2);
    gl.useProgram(g.blur); gl.uniform1i(g.u.bluruT, 5); gl.useProgram(g.coef); gl.uniform1i(g.u.coefuT, 5); gl.uniform1f(g.u.coefuEps, 0.004);
    gl.useProgram(prog); return g;
  } catch (e) { console.warn("Contours fins indisponibles", e); gl.useProgram(prog); return null; }
})();
function gfRun() {
  const vw = video.videoWidth, vh = video.videoHeight, k = Math.min(1, 960 / Math.max(vw, vh)), w = Math.round(vw * k), h = Math.round(vh * k);
  if (GF.w !== w || GF.h !== h) {
    GF.t.forEach((t) => gl.deleteTexture(t)); GF.t = [0, 1, 2].map(() => { const t = tex(5); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null); return t; });
    GF.w = w; GF.h = h;
  }
  const [A, B, C] = GF.t;
  gl.bindFramebuffer(gl.FRAMEBUFFER, GF.fb); gl.viewport(0, 0, w, h);
  const pass = (p, out, input, setup) => { gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, out, 0); gl.useProgram(p);
    if (input) { gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, input); } setup?.(); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
  pass(GF.prep, A, null, () => { gl.uniform2f(GF.u.prepuMO, sentRect[0], sentRect[1]); gl.uniform2f(GF.u.prepuMS, sentRect[2], sentRect[3]); });
  pass(GF.blur, B, A, () => gl.uniform2f(GF.u.bluruD, 1 / w, 0)); pass(GF.blur, A, B, () => gl.uniform2f(GF.u.bluruD, 0, 1 / h)); // moyennes
  pass(GF.coef, B, A);                                                                                                         // a, b
  pass(GF.blur, C, B, () => gl.uniform2f(GF.u.bluruD, 1 / w, 0)); pass(GF.blur, B, C, () => gl.uniform2f(GF.u.bluruD, 0, 1 / h)); // a, b moyens
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.useProgram(prog);
  gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, B);
}

const S = { sx: 0, sy: 0, mirror: true, cz: 1, zoom: 1, px: 0, py: 0, br: 0, ct: 1, sa: 1, lo: .35, hi: .65, stab: .6, dsp: .6, wrap: .3, shd: .25, invert: false, lgt: 0, skin: .25, warm: 0, harm: .5, par: .6, autoLight: true, fine: true, key: "auto", ktol: .5 };
let maskW = 0, maskH = 0;
/* Décors : chaque image est envoyée UNE fois au GPU puis gardée (texture en cache) ; changer de décor = changer de texture,
   sans décodage ni envoi : instantané. Les décors vidéo ont leur texture mise à jour à chaque image. */
const texCache = new Map(); let bgCur = null, bgPrev = null, mixT0 = -1e9; const MIX_MS = 220;
function texFor(id, s) {
  let e = texCache.get(id); if (e) return e;
  const t = tex(3), w = s.videoWidth ?? s.width, h = s.videoHeight ?? s.height;
  if (w && h) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, s);
  if (w && h && !(s instanceof HTMLVideoElement)) { gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); } // image fixe : nette en vue d'ensemble
  e = { id, t, w: w || 1, h: h || 1, src: s, video: s instanceof HTMLVideoElement, mean: bgMean(s) }; texCache.set(id, e); return e;
}
/** Couleur moyenne d'un décor (image ou image courante d'une vidéo), pour assortir la lumière du visage. */
const meanCv = document.createElement("canvas"); meanCv.width = meanCv.height = 4;
function bgMean(src) {
  try { const g = meanCv.getContext("2d", { willReadFrequently: true }); g.drawImage(src, 0, 0, 4, 4); const d = g.getImageData(0, 0, 4, 4).data; let r = 0, gg = 0, b = 0;
    for (let i = 0; i < d.length; i += 4) { r += d[i]; gg += d[i + 1]; b += d[i + 2]; } return [r / 4080, gg / 4080, b / 4080]; } catch { return [.5, .5, .5]; }
}
/** Teinte (rgb) et luminosité (a) appliquées au sujet : vers la couleur et la clarté moyennes du décor (même règle qu'en natif). */
function harmony() {
  const k = S.harm, m = bgCur?.mean; if (!k || !m) return [1, 1, 1, 1];
  const l = Math.max(.02, .2126 * m[0] + .7152 * m[1] + .0722 * m[2]), t = m.map((c) => Math.max(.85, Math.min(1.15, 1 + (c / l - 1) * .35 * k)));
  const sl = subjLum ?? .4; t.push(Math.max(.85, Math.min(1.2, 1 + (Math.pow(l / Math.max(.05, sl), .3) - 1) * .6 * k)));
  return t;
}
let meanT = 0;
function showBg(e) { if (bgCur === e) return; bgPrev = bgCur; bgCur = e; mixT0 = performance.now(); }
function defaultBg() {
  const c = document.createElement("canvas"); c.width = 720; c.height = 1280; const g = c.getContext("2d");
  const gr = g.createLinearGradient(0, 0, 0, 1280); gr.addColorStop(0, "#0f2a1d"); gr.addColorStop(1, "#1c6b46");
  g.fillStyle = gr; g.fillRect(0, 0, 720, 1280); return c;
}
bgCur = texFor("init", defaultBg());
/* ---------- Plateau 3D : le décor réagit à la position de la tête (comme une caméra qui vous suit) ----------
   Tête à droite → le décor glisse à gauche ; tête plus proche → le décor grossit un peu. Mouvement amorti, sans tremblement. */
const PAR = { tx: 0, ty: 0, tz: 0, x: 0, y: 0, z: 0, s0: 0, last: 0, t: 0, test: false };
function headSeen(h, forced = false) {
  if (!h || (PAR.test && !forced)) return; const now = performance.now();
  const x = S.mirror ? 1 - h.x : h.x; // position à l'écran (aperçu en miroir)
  PAR.h = { x, y: h.y, s: h.s };
  PAR.s0 = PAR.s0 ? PAR.s0 + (h.s - PAR.s0) * 0.004 : h.s; // taille de tête « au repos » (s'adapte en ~10 s)
  const dz = Math.max(-0.35, Math.min(0.35, (h.s - PAR.s0) / Math.max(0.05, PAR.s0)));
  PAR.tx = Math.max(-1, Math.min(1, (x - 0.5) * 3)); PAR.ty = Math.max(-1, Math.min(1, (h.y - 0.22) * 2)); PAR.tz = dz; PAR.last = now;
}
function parallax() { // appelé à chaque image : amorti critique vers la cible, retour au centre si plus de tête
  const now = performance.now(), dt = Math.min(0.2, PAR.t ? (now - PAR.t) / 1000 : 0.033); PAR.t = now;
  if (performance.now() - PAR.last > 1500) { PAR.tx *= Math.exp(-dt); PAR.ty *= Math.exp(-dt); PAR.tz *= Math.exp(-dt); }
  const k = 1 - Math.exp(-dt / 0.25); PAR.x += (PAR.tx - PAR.x) * k; PAR.y += (PAR.ty - PAR.y) * k; PAR.z += (PAR.tz - PAR.z) * k;
  const a = S.par; if (!a || bgCur?.id === "blur") return { zoom: 1, dx: 0, dy: 0 };
  // marge de zoom (1 + 0,16·a) pour pouvoir glisser sans montrer de bord ; glissement ≤ 6 % de l'écran à fond
  return { zoom: 1 + 0.16 * a + 0.07 * a * PAR.z, dx: PAR.x * 0.06 * a, dy: PAR.y * 0.03 * a };
}
/** Applique le glissement (fraction d'écran) aux coordonnées du décor, sans jamais sortir de l'image. */
function slide(b, dx, dy) {
  b[2] = Math.max(0, Math.min(1 - b[0], b[2] + dx * b[0])); b[3] = Math.max(0, Math.min(1 - b[1], b[3] + dy * b[1])); return b;
}
window.gsPar = PAR; PAR.seen = (h) => { PAR.test = true; headSeen(h, true); }; // diagnostic et tests
function cover(sw, sh_, zoom, px, py) {
  const a = sw / sh_; let sx = 1, sy = 1;
  if (a > TA) sx = TA / a; else sy = a / TA;
  sx /= zoom; sy /= zoom;
  return [sx, sy, (1 - sx) / 2 * (1 + px), (1 - sy) / 2 * (1 + py)];
}
/** frame : true = image courante de la caméra ; VideoFrame = image exacte analysée par l'IA (masque synchronisé) ; false = rien de neuf. */
let renderCount = 0; // diagnostic : images composées depuis le démarrage
function render(frame) {
  if (video.videoWidth === 0) return; renderCount++;
  if (frame) { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tCam); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, frame === true ? video : frame); }
  for (const e of [bgCur, bgPrev]) if (e?.video && e.src.readyState >= 2 && (e === bgCur || !e.src.paused)) {
    gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, e.t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, e.src); e.w = e.src.videoWidth; e.h = e.src.videoHeight;
  }
  const useGF = !!(GF && S.fine && (segWorker || segmenter));
  if (useGF) gfRun();
  gl.uniform1f(U.uUseGF, useGF ? 1 : 0);
  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, bgCur.t);
  let m = Math.min(1, (performance.now() - mixT0) / MIX_MS); m = m * m * (3 - 2 * m);
  if (m < 1 && bgPrev) { const p = cover(bgPrev.w, bgPrev.h, S.zoom * (S.par ? 1 + 0.16 * S.par : 1), S.px, S.py); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, bgPrev.t); gl.uniform2f(U.uBS2, p[0], p[1]); gl.uniform2f(U.uBO2, p[2], p[3]); }
  gl.uniform1f(U.uMix, bgPrev ? m : 1);
  const pr = parallax(), c = cover(video.videoWidth, video.videoHeight, S.cz, 0, 0), b = slide(cover(bgCur.w, bgCur.h, S.zoom * pr.zoom, S.px, S.py), pr.dx, pr.dy); PAR.b = b;
  gl.viewport(0, 0, W, H); gl.uniform2f(U.uPx, 1 / video.videoWidth, 1 / video.videoHeight);
  gl.uniform2f(U.uCS, c[0], c[1]); gl.uniform2f(U.uCO, c[2], c[3]);
  gl.uniform2f(U.uBS, b[0], b[1]); gl.uniform2f(U.uBO, b[2], b[3]);
  gl.uniform2f(U.uSub, S.sx, S.sy); const ko = keyOn(); gl.uniform4f(U.uKey, S.key === "on" ? KT.ru : KT.u, S.key === "on" ? KT.rv : KT.v, 0.06 + 0.1 * S.ktol, ko ? 1 : 0); gl.uniform2f(U.uKeyS, 0.08, 0.1); gl.uniform3f(U.uFx, ko ? 0 : S.dsp, S.wrap, S.shd); { const lo2 = Math.max(S.lo, Math.min(0.75, maskFloorV + 0.15)), hi2 = Math.min(0.95, Math.max(S.hi, lo2 + 0.22)); gl.uniform2f(U.uEdge, lo2, Math.max(hi2, lo2 + .01)); }
  gl.uniform1f(U.uMir, S.mirror ? 1 : 0); gl.uniform1f(U.uBr, S.br); gl.uniform1f(U.uCt, S.ct); gl.uniform1f(U.uSa, S.sa);
  gl.uniform2f(U.uSL, lightG, S.warm); gl.uniform1f(U.uSkin, S.skin);
  if (bgCur.video && performance.now() - meanT > 1000) { meanT = performance.now(); bgCur.mean = bgMean(bgCur.src); } // décor vidéo : couleur suivie
  gl.uniform4fv(U.uHarm, harmony()); gl.uniform1f(U.uBlurBg, bgCur?.id === "blur" ? 1 : 0);
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
}

/* ---------- Segmentation (MediaPipe) ---------- */
let segmenter = null, segWorker = null, backend = "GPU", lastTs = 0, prev = null, cur = null, out = null, inferMs = 0;
function uploadMask(data, w, h) {
  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, tMask);
  if (w !== maskW || h !== maskH) { gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, w, h, 0, gl.RED, gl.UNSIGNED_BYTE, data); maskW = w; maskH = h; }
  else gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, w, h, gl.RED, gl.UNSIGNED_BYTE, data);
}
/* Détourage dans un worker : l'inférence ne bloque plus le rendu ni l'interface. Le rendu suit la caméra (30 i/s),
   l'IA traite la dernière image disponible à son propre rythme (une seule image en vol, les autres sont sautées). */
/* Zone analysée : seule la partie de la caméra visible à l'écran (+ marge) est envoyée à l'IA. Avec une caméra 4:3 recadrée en 9:16,
   les 256×256 points du masque se concentrent sur ce que l'on voit : contours ~1,8× plus fins. */
let sentRect = [0, 0, 1, 1];
function visibleRect() {
  const vw = video.videoWidth, vh = video.videoHeight, c = cover(vw, vh, S.cz, 0, 0);
  let x0 = 1, y0 = 1, x1 = 0, y1 = 0;
  for (const [vx, vy] of [[0, 0], [1, 0], [0, 1], [1, 1]]) {
    const sx0 = vx - S.sx, sy0 = vy - S.sy, mx = S.mirror ? 1 - sx0 : sx0, u = mx * c[0] + c[2], w = sy0 * c[1] + c[3];
    x0 = Math.min(x0, u); x1 = Math.max(x1, u); y0 = Math.min(y0, w); y1 = Math.max(y1, w);
  }
  const mx = (x1 - x0) * 0.06, my = (y1 - y0) * 0.06; x0 = Math.max(0, x0 - mx); y0 = Math.max(0, y0 - my); x1 = Math.min(1, x1 + mx); y1 = Math.min(1, y1 + my);
  if (x1 - x0 > 0.92 && y1 - y0 > 0.92) return null; // presque tout est visible : image entière
  const ev = (v) => Math.max(0, Math.round(v / 2) * 2); // coordonnées paires (formats vidéo 4:2:0)
  const px = ev(x0 * vw), py = ev(y0 * vh), pw = Math.min(vw - px, ev((x1 - x0) * vw)), ph = Math.min(vh - py, ev((y1 - y0) * vh));
  return pw >= 64 && ph >= 64 ? { px, py, pw, ph, r: [px / vw, py / vh, pw / vw, ph / vh] } : null;
}
let busy = false, busySince = 0, wOpts = "", held = null, sync = true, curModel = "fast", slowSince = 0, fastSince = 0;
let pendingModel = null;
// Préparer un modèle sollicite le GPU (compilation) : jamais pendant un enregistrement (l'image gèlerait).
// Le changement demandé pendant une prise est appliqué dès qu'elle se termine.
let deferredModel = null, recStarting = false;
function setModel(id) {
  if (!segWorker || id === curModel || id === pendingModel) return;
  if (rec || recStarting) { deferredModel = id; return; }
  deferredModel = null; pendingModel = id;
  const pr = makeWorker(MODELS[id]); const wk = (pendingWk = lastMade);
  pr.then((r) => { if (pendingModel === id && !wk.cancelled) useWorker(r, id); else r.w.terminate(); })
    .catch(() => { if (wk.cancelled) return; pendingModel = null; if (id === "hq" && quality === "hq") toast("Mode Précis indisponible sur cet appareil : mode Rapide."); });
}
const aiChip = () => setAi("ok", curModel === "hq" ? "Précis" : "Rapide");
/* Gestion des performances : masque synchronisé tant que l'IA suit (≥ 30 i/s) ; en Auto, passe en Rapide si le Précis est lent
   pendant 2 s, et revient en Précis si le Rapide a beaucoup de marge pendant 8 s. */
function adapt() {
  const now = performance.now();
  sync = sync ? inferMs < 33 : inferMs < 26; // synchro seulement si l'IA tient ≥ 30 i/s (sinon la vidéo enregistrée ralentirait)
  if (quality !== "auto" || now < warmUntil) return;
  if (curModel === "hq" && inferMs > 38) { if (!slowSince) slowSince = now; else if (now - slowSince > 2000) { setModel("fast"); slowSince = 0; demoted = true; } } else slowSince = 0;
  // (pendant une prise, setModel reporte le changement : le rendu, lui, n'attend jamais l'IA)
}
let demoted = false; // en Auto, un appareil trop lent pour le Précis reste en Rapide pour la session
/* Chaque modèle tourne dans son propre worker. Pour changer de modèle, on prépare (et préchauffe) un NOUVEAU worker pendant que
   l'ancien continue de détourer, puis on bascule d'un coup : pas de gel de l'image, pas de masque vide pendant le changement. */
function makeWorker(model) {
  return new Promise((res, rej) => {
    const w = new Worker("/seg.worker.js"); lastMade = w; const to = setTimeout(() => { w.terminate(); rej(new Error("délai dépassé")); }, 60000);
    w.onmessage = (e) => {
      const d = e.data;
      if (d.type === "ready") { clearTimeout(to); res({ w, backend: d.backend }); }
      else if (d.type === "error") { clearTimeout(to); w.terminate(); rej(new Error(d.message)); }
      else if (d.type === "suspect" && w === segWorker) recoverSeg();
      else if (d.type === "mask" && w === segWorker) {
        busy = false; const f = held; held = null;
        if (d.q) { maskQ = d.q; if (d.q.floor != null) maskFloorV += (d.q.floor - maskFloorV) * 0.15; }
        headSeen(d.head);
        if (d.lum) { keySeen(d.lum.key ?? null); if (d.lum.sides) bgSides = d.lum.sides; }
        if (d.lum) { subjLum = subjLum == null ? d.lum.subj : subjLum * 0.7 + d.lum.subj * 0.3; if (d.lum.bg != null) bgLum = bgLum == null ? d.lum.bg : bgLum * 0.7 + d.lum.bg * 0.3; }
        if (d.data) { uploadMask(d.data, d.w, d.h); gl.uniform2f(U.uMO, sentRect[0], sentRect[1]); gl.uniform2f(U.uMS, sentRect[2], sentRect[3]); inferMs += (d.ms - inferMs) * .15; cnt.ai++; }
        if (f) { if (!suspended && d.data) { render(f); cnt.r++; } f.close(); } // image et masque de la MÊME prise de vue : aucun décalage
        adapt();
      }
    };
    w.onerror = (e) => { clearTimeout(to); w.terminate(); rej(new Error(e.message || "worker")); };
    w.postMessage({ type: "init", bases: MP_BASES, model });
  });
}
let bgSides = null; // luminosité du vrai fond par côté (assistant fond vert)
let maskFloorV = 0; // plancher du masque (voile des pièces sombres), lissé
let warmUntil = 0, lastMade = null, pendingWk = null, recoveries = 0, maskQ = null, recovering = false;
/** Masque anormal signalé par le worker : on relance le détourage avec l'autre modèle (sans attendre la fin d'une prise :
   une image cassée est pire qu'un court à-coup). */
function recoverSeg() {
  if (pendingModel || recoveries > 3) return; recoveries++;
  const id = curModel === "hq" ? "fast" : "fast"; if (curModel === "hq") demoted = true;
  pendingModel = id; recovering = true; const pr = makeWorker(MODELS[id]); const wk = (pendingWk = lastMade);
  pr.then((r) => { recovering = false; if (!wk.cancelled) useWorker(r, id); else r.w.terminate(); }).catch(() => { recovering = false; pendingModel = null; });
  toast("Détourage relancé automatiquement.", 3000);
}
function useWorker(r, id) {
  const old = segWorker; segWorker = r.w; backend = r.backend; curModel = id; pendingModel = null;
  busy = false; held?.close(); held = null; wOpts = ""; inferMs = 0; slowSince = 0; warmUntil = performance.now() + 2500; // mesures ignorées le temps de se stabiliser
  old?.terminate(); if (running) aiChip();
}
async function initWorker() {
  useWorker(await makeWorker(MODELS.fast), "fast"); // petit modèle d'abord : prêt vite ; le Précis se prépare ensuite à côté
  if (quality !== "fast" && !demoted) setModel("hq");
}
async function initSeg() {
  if (typeof Worker !== "undefined" && typeof OffscreenCanvas !== "undefined") {
    try { await initWorker(); return; } catch (e) { console.warn("Détourage en worker indisponible, repli sur le thread principal", e); }
  }
  let lastErr;
  for (const base of MP_BASES) {
    try {
      const { FilesetResolver, ImageSegmenter } = await import(/* @vite-ignore */ base + "/vision_bundle.mjs");
      const fileset = await FilesetResolver.forVisionTasks(base + "/wasm");
      for (const url of MODELS.fast.urls) {
        const make = (delegate) => ImageSegmenter.createFromOptions(fileset, { baseOptions: { modelAssetPath: url, delegate }, runningMode: "VIDEO", outputConfidenceMasks: true, outputCategoryMask: false });
        try { try { segmenter = await make("GPU"); backend = "GPU"; } catch { segmenter = await make("CPU"); backend = "CPU"; } break; } catch (e) { lastErr = e; }
      }
      if (!segmenter) throw lastErr;
      return;
    } catch (e) { lastErr = e; }
  }
  throw lastErr;
}
/* Stabilité temporelle (repli thread principal ; même algorithme que seg.worker.js). */
function stabilizeMask(cur, prev, out, stab) {
  const base = 0.45 - 0.4 * stab, dead = (3 + 9 * stab) | 0;
  for (let i = 0, n = cur.length; i < n; i++) {
    const d = cur[i] - prev[i], a = d < 0 ? -d : d;
    if (a <= dead) { out[i] = prev[i]; continue; }
    const r = a / 255, k = Math.min(1, base + 6 * r * r); // petit écart = bruit (très lissé), grand écart = mouvement réel (immédiat)
    out[i] = Math.round(prev[i] + d * k);
  }
}
function onMask(f, w, h) {
  const n = w * h;
  if (!cur || cur.length !== n) { cur = new Uint8Array(n); prev = new Uint8Array(n); out = new Uint8Array(n); }
  for (let i = 0; i < n; i++) { const x = S.invert ? 1 - f[i] : f[i]; cur[i] = x <= 0 ? 0 : x >= 1 ? 255 : (x * 255) | 0; }
  stabilizeMask(cur, prev, out, S.stab);
  prev.set(out); uploadMask(out, w, h);
}
function infer() {
  if (video.readyState < 2) return;
  if (segWorker) {
    const o = S.stab + "|" + S.invert; if (o !== wOpts) { wOpts = o; segWorker.postMessage({ type: "opts", stab: S.stab, invert: S.invert }); }
    // Image précédente encore en traitement : on saute celle-ci. Jamais de file d'attente côté worker (sinon le retard
    // s'accumule et les changements de modèle restent bloqués derrière) ; on ne renvoie qu'en cas de blocage réel.
    if (busy && performance.now() - busySince < 10000) return;
    busy = true; busySince = performance.now();
    try {
      const frame = new VideoFrame(video, { timestamp: Math.round(busySince * 1000) }), vr = visibleRect();
      let c; try { c = vr ? new VideoFrame(frame, { visibleRect: { x: vr.px, y: vr.py, width: vr.pw, height: vr.ph } }) : frame.clone(); sentRect = vr ? vr.r : [0, 0, 1, 1]; }
      catch { c = frame.clone(); sentRect = [0, 0, 1, 1]; }
      if (sync) held = frame; else frame.close(); // synchro : on garde l'image, elle sera affichée avec SON masque
      segWorker.postMessage({ type: "frame", frame: c, ts: busySince }, [c]);
    }
    catch { createImageBitmap(video).then((frame) => segWorker.postMessage({ type: "frame", frame, ts: busySince }, [frame])).catch(() => (busy = false)); }
    return;
  }
  if (!segmenter || busy) return;
  busy = true; const t0 = performance.now(); lastTs = Math.max(lastTs + 1, Math.round(t0));
  try {
    segmenter.segmentForVideo(video, lastTs, (r) => { const m = r.confidenceMasks?.[0]; if (m) onMask(m.getAsFloat32Array(), m.width, m.height); r.close(); });
    inferMs += (performance.now() - t0 - inferMs) * .15; cnt.ai++;
  } catch (e) { console.error(e); } finally { busy = false; }
}

/* ---------- Caméra ---------- */
let facing = "user", stream = null;
/* Caméra : on essaie plusieurs formats et on garde le meilleur portrait (≥ 1080 de large, ≥ 24 i/s même dans la pénombre).
   Selon les téléphones, Chrome interprète largeur/hauteur dans le sens du capteur ou de l'écran : on teste les deux.
   Le format retenu est mémorisé : les lancements suivants ouvrent directement la bonne caméra. */
const CAM_TRIES = [
  { width: { ideal: 1080 }, height: { ideal: 1920 }, frameRate: { ideal: 30, min: 24 } },
  { width: { ideal: 1920 }, height: { ideal: 1080 }, frameRate: { ideal: 30, min: 24 } },
  { width: { ideal: 1440 }, height: { ideal: 2560 }, frameRate: { ideal: 30, min: 24 } },
  { width: { ideal: 1080 }, height: { ideal: 1920 }, frameRate: { ideal: 30 } },
  { width: { ideal: 1920 }, height: { ideal: 1080 }, frameRate: { ideal: 30 } },
  {},
];
let camInfo = "";
async function openCam(f, c) {
  const s = await navigator.mediaDevices.getUserMedia({ audio: false, video: { facingMode: { ideal: f }, ...c } });
  const st = s.getVideoTracks()[0].getSettings(); return { s, w: st.width || 0, h: st.height || 0, fps: st.frameRate || 0 };
}
const camScore = (r) => (r.h > r.w ? 2 : 1) * Math.min(r.w, r.h, 1080) * (r.fps >= 24 || !r.fps ? 1 : 0.6);
async function startCam(f) {
  stream?.getTracks().forEach((t) => t.stop());
  let best = null, lastErr, saved = null;
  try { saved = JSON.parse(localStorage.getItem("gs.cam." + f) || "null"); } catch {}
  const order = saved != null ? [saved, ...CAM_TRIES.keys()].filter((v, i, a) => a.indexOf(v) === i) : [...CAM_TRIES.keys()];
  for (const i of order) {
    let r; try { r = await openCam(f, CAM_TRIES[i]); r.i = i; }
    catch (e) { lastErr = e; if (["NotAllowedError", "SecurityError", "NotFoundError"].includes(e.name)) break; continue; }
    if (!best || camScore(r) > camScore(best)) { best?.s.getTracks().forEach((t) => t.stop()); best = r; } else r.s.getTracks().forEach((t) => t.stop());
    if (best.h > best.w && Math.min(best.w, best.h) >= 1080 && (best.fps >= 24 || !best.fps)) break; // idéal atteint
  }
  if (!best) throw lastErr;
  try { localStorage.setItem("gs.cam." + f, JSON.stringify(best.i)); } catch {}
  stream = best.s; camInfo = `${best.w}×${best.h}${best.fps ? " · " + Math.round(best.fps) + " i/s" : ""}`;
  facing = f; video.srcObject = stream; await video.play(); setupLens(); setupExposure(); subjLum = null;
  stream.getVideoTracks()[0].addEventListener("ended", () => { if (rec && rec.state !== "inactive") stopRec(); showErr("Caméra interrompue. Rechargez la page."); });
  S.mirror = f === "user"; $("bMirror").setAttribute("aria-pressed", String(S.mirror));
}

/* Cadrage façon objectifs iPhone. Caméra plus large que le 9:16 (souvent 4:3 paysage) :
   « 0,6 » = tout le champ de la caméra, sans grossissement, calé en BAS du cadre (le corps va jusqu'au bord, le décor remplit le haut :
   ce qui dépasse au-dessus de la tête est du fond, donc invisible) ; « 1× » = plein cadre (recadré, donc zoomé). */
let lens = "mid"; try { lens = localStorage.getItem("gs.lens") || "mid"; } catch {}
const camAspect = () => (nativeOn && nativeCam ? nativeCam.w / nativeCam.h : video.videoWidth && video.videoHeight ? video.videoWidth / video.videoHeight : TA);
/** Zoom de chaque « objectif » : large = tout le champ (+3 % de marge pour cacher les bords adoucis), moyen = entre les deux, 1× = plein cadre. */
function lensZoom(m) { const a = camAspect(), w = (TA / a) * 1.03; return m === "wide" ? w : m === "mid" ? Math.sqrt(w) : 1; }
function applyLens(m) {
  const a = camAspect(); if (a <= TA * 1.15) m = "fill";
  const cz = lensZoom(m), sy = a > TA ? 1 / cz : a / TA / cz; // hauteur relative de l'image caméra dans le cadre
  setCz(cz); S.sx = 0; S.sy = sy > 1 ? 1 - (0.985 - (1 - sy) / 2) / sy : 0; // > 1 : calée en bas du cadre
  document.querySelectorAll("[data-lens]").forEach((b) => b.classList.toggle("on", b.dataset.lens === (a <= TA * 1.15 ? "fill" : m)));
}
function setupLens() {
  const a = camAspect(), wideOk = a > TA * 1.15;
  $("lens").hidden = !wideOk;
  if (wideOk) for (const m of ["wide", "mid"]) $("lens").querySelector(`[data-lens="${m}"]`).textContent = lensZoom(m).toFixed(1).replace(".", ",");
  applyLens(lens);
}
document.querySelectorAll("[data-lens]").forEach((b) => (b.onclick = () => { buzz(); lens = b.dataset.lens; try { localStorage.setItem("gs.lens", lens); } catch {} applyLens(lens); }));

/* Lumière du sujet. Auto : on corrige le CONTRE-JOUR (fond réel bien plus clair que le visage → le capteur sous-expose le visage)
   et les scènes vraiment sombres — jamais vers une luminosité fixe, qui délaverait les peaux foncées : le teint reste le vôtre.
   Si la caméra le permet, on agit sur l'exposition du capteur (image plus propre) ; le fond surexposé n'importe pas, il est
   remplacé par le décor. Une courbe numérique complète en douceur. Curseur Lumière : réglage personnel (±). */
let subjLum = null, bgLum = null, lightG = 1, expo = null;
function lightTarget() {
  if (subjLum == null) return null;
  let t = subjLum; const r = bgLum != null ? bgLum / Math.max(0.02, subjLum) : 1;
  if (r > 1.4) t = subjLum * Math.min(1.8, Math.sqrt(r / 1.4)); // contre-jour : compensation proportionnelle, plafonnée
  if (subjLum < 0.2) t = Math.max(t, Math.min(0.26, subjLum * 1.8)); // pièce très sombre
  return Math.min(0.8, t * Math.pow(1.35, S.lgt * 2));
}
setInterval(() => {
  let gt = Math.exp(S.lgt * 0.7);
  if (S.autoLight && subjLum != null) { const t = lightTarget(), l = Math.min(0.95, Math.max(0.03, subjLum)); gt = Math.log(1 - t) / Math.log(1 - l); }
  gt = Math.min(2.2, Math.max(0.8, gt)); lightG += (gt - lightG) * 0.15;
}, 100);
function setupExposure() {
  expo = null; const tr = stream?.getVideoTracks()[0], c = tr?.getCapabilities?.();
  if (c?.exposureCompensation && c.exposureCompensation.max > c.exposureCompensation.min) expo = { tr, min: c.exposureCompensation.min, max: c.exposureCompensation.max, step: c.exposureCompensation.step || 1 / 3, v: 0 };
}
setInterval(() => {
  if (!expo || !S.autoLight || subjLum == null) return;
  const err = lightTarget() - subjLum; if (Math.abs(err) < 0.05) return;
  const v = Math.min(expo.max, Math.max(expo.min, expo.v + Math.sign(err) * expo.step * (Math.abs(err) > 0.15 ? 2 : 1)));
  if (v === expo.v) return; expo.v = v; expo.tr.applyConstraints({ advanced: [{ exposureCompensation: v }] }).catch(() => (expo = null));
}, 700);

/* ---------- Boucle ---------- */
const cnt = { cam: 0, ai: 0, r: 0 }, rate = { cam: 0, ai: 0, r: 0 };
let running = false;
let suspended = false; // vrai pendant le montage : on ne calcule plus l'image caméra (batterie)
function camLoop() {
  if (!suspended) {
    cnt.cam++; infer();
    if (!(segWorker && sync)) { render(true); cnt.r++; }
    else if (busy && performance.now() - busySince > 45) { held?.close(); held = null; render(true); cnt.r++; } // l'IA tarde : on n'attend pas, l'image ne gèle jamais
  }
  if (running) video.requestVideoFrameCallback(camLoop);
}
setInterval(() => { for (const k in cnt) { rate[k] = cnt[k] * 2; cnt[k] = 0; }
  if (running) $("perf").textContent = `Cam ${rate.cam} · IA ${rate.ai} · Rendu ${rate.r} fps · ${inferMs.toFixed(0)} ms${segWorker && sync ? " · synchro" : ""} · caméra ${camInfo}`; }, 500);

// L'IA se prépare dès l'ouverture de la page (pendant que vous lisez l'écran d'accueil) : prête quand la caméra s'allume.
let segP = null;
const startWebSeg = () => (segP ??= (async () => { try { await initSeg(); return true; } catch (e) { console.error(e); segmenter = null; return false; } })());
if (ENGINE === "web") startWebSeg();
$("go").onclick = async () => {
  $("go").disabled = true; showErr(null); setAi("", "Préparation…");
  if (ENGINE === "native") {
    try { await startNative("user"); return; }
    catch (e) {
      console.warn("Moteur natif indisponible", e); logEvent("erreur", "moteur natif : " + (e?.message ?? e)); stopNativeUi();
      if (e?.code === "NotAllowedError" || /refusé/.test(e?.message ?? "")) { showErr("Accès caméra refusé. Autorisez la caméra dans les réglages Android de l’app."); $("go").disabled = false; setAi("err", "Erreur"); return; }
      toast("Moteur natif indisponible : moteur web utilisé.", 5000); ENGINE = "web"; startWebSeg();
    }
  }
  try {
    if (!navigator.mediaDevices?.getUserMedia) throw new Error("Caméra indisponible dans ce contexte (HTTPS requis).");
    if (!("requestVideoFrameCallback" in video)) throw new Error("Chrome récent requis.");
    await Promise.all([startCam("user"), initMic()]);
    // La caméra s'affiche tout de suite ; le détourage s'active dès que l'IA est prête (souvent déjà le cas).
    $("start").hidden = true; $("bar").hidden = false; $("rec").hidden = false; $("strip").hidden = false; keepAwake();
    running = true; video.requestVideoFrameCallback(camLoop);
    startWebSeg().then((ok) => {
      if (ok && segWorker) aiChip(); else if (ok) setAi("ok", "IA : " + backend);
      else { setAi("err", "Détourage indisponible"); toast("Détourage indisponible (modèle non chargé, internet requis au premier lancement) : caméra seule.", 9000); }
    });
    import("/src/ui/quick-edit.ts").catch(() => {}); import("/src/ui/library.ts").catch(() => {}); // préchargés : « Monter » et « Mes prises » s'ouvrent sans attente
  } catch (e) {
    setAi("err", "Erreur");
    const n = e?.name;
    showErr(!isSecureContext ? "Page non sécurisée (" + location.protocol + "). Chrome bloque la caméra : ouvrez la page en https:// ou http://localhost." : n === "NotAllowedError" ? "Accès caméra refusé. Autorisez la caméra pour ce site (icône à gauche de l’adresse), ou ouvrez la page hors d’un aperçu intégré." : n === "NotReadableError" ? "Caméra utilisée par une autre application : fermez-la puis réessayez."
      : n === "NotFoundError" ? "Aucune caméra détectée."
      : "Erreur : " + (e?.message ?? e) + " — si le modèle ne se charge pas, ce contexte bloque probablement les requêtes réseau.");
    $("go").disabled = false;
  }
};

/* ---------- Moteur natif ---------- */
const nativeParams = () => ({ mirror: S.mirror, autoLight: S.autoLight, cz: S.cz, sx: S.sx, sy: S.sy, zoom: S.zoom, px: S.px, py: S.py, br: S.br, ct: S.ct, sa: S.sa,
  lo: S.lo, hi: S.hi, dsp: S.dsp, wrap: S.wrap, shd: S.shd, skin: S.skin, warm: S.warm, lgt: S.lgt, harm: S.harm, par: S.par, fine: S.fine, blurBg: bgCur?.id === "blur", key: S.key, ktol: S.ktol });
let lastParams = "", lastSusp = false, nativeFacing = "user", nativeStats = null;
function sendViewport() {
  if (!nativeOn) return; const r = $("out").getBoundingClientRect();
  St.setViewport({ x: r.left, y: r.top, w: r.width, h: r.height, dpr: devicePixelRatio }).catch(() => {});
}
function nativeTick() { // réglages poussés vers le moteur dès qu'ils changent ; moteur en pause pendant le montage / la bibliothèque
  if (!nativeOn) return;
  const j = JSON.stringify(nativeParams()); if (j !== lastParams) { lastParams = j; St.setParams(JSON.parse(j)).catch(() => {}); }
  if (suspended !== lastSusp) { lastSusp = suspended; if (suspended) St.stop().catch(() => {}); else St.start({ facing: nativeFacing }).then(sendViewport).catch(() => {}); }
  requestAnimationFrame(nativeTick);
}
const bgData = new Map(), bgVid = new Map();
async function sendBgNative(e) { // image : envoyée une fois en JPEG ; vidéo : fichier copié une fois puis lu par Android (animé)
  if (!nativeOn || !e) return;
  const it = lib.find((x) => x.id === e.id);
  if (e.video && it?.blob) {
    try {
      let path = bgVid.get(e.id);
      if (!path) { path = await (await nativeP).cacheDecor(it.blob, e.id + ".mp4"); bgVid.set(e.id, path); }
      if (bgCur === e) return St.setBackgroundVideo({ path });
    } catch (err) { console.warn("décor vidéo natif", err); }
  }
  let d = bgData.get(e.id);
  if (!d) {
    const src = e.src, w = src.videoWidth || src.width, h = src.videoHeight || src.height; if (!w || !h) return;
    const big = String(e.id).startsWith("pres-"), k = Math.min(1, (big ? 4096 : 1920) / Math.max(w, h)), c = document.createElement("canvas"); c.width = Math.round(w * k); c.height = Math.round(h * k); // planche : pleine définition (on zoome dedans)
    c.getContext("2d").drawImage(src, 0, 0, c.width, c.height); d = c.toDataURL("image/jpeg", big ? 0.95 : 0.92); if (!(src instanceof HTMLVideoElement)) bgData.set(e.id, d);
  }
  St.setBackground({ data: d }).catch(() => {});
}
async function startNative(facing) {
  St = (await nativeP).Studio;
  if (!(await St.isAvailable()).available) throw new Error("surface native absente");
  document.documentElement.classList.add("native"); nativeOn = true;
  const cam = await St.start({ facing }); nativeFacing = facing; nativeCam = { w: cam.width, h: cam.height };
  S.mirror = facing === "user"; $("bMirror").setAttribute("aria-pressed", String(S.mirror));
  camInfo = `${cam.width}×${cam.height}`;
  if (!startNative.wired) {
    startNative.wired = true;
    St.addListener("stats", (s) => { if (s.key && S.key === "auto" && !keyToast) { keyToast = true; toast("Fond vert détecté : incrustation studio activée", 3000); logEvent("info", "fond vert détecté (natif)"); }
      nativeStats = s; inferMs = s.inferMs; camInfo = `${s.width}×${s.height}`;
      if (running) $("perf").textContent = `Natif · ${s.fps} i/s · IA ${Math.round(s.inferMs)} ms · caméra ${s.width}×${s.height}${s.expo != null ? " · expo " + s.expo : ""}`; });
    St.addListener("level", (l) => { coachRms(l.rms); vad?.update(l.rms, performance.now()); $("meter").firstElementChild.style.width = Math.min(100, l.rms * 300) + "%"; });
    addEventListener("resize", () => setTimeout(sendViewport, 50));
    St.addListener("mics", async (ev) => { // micro externe branché : utilisé tout de suite ; débranché : retour au micro du téléphone
      try {
        const before = $("micSel").value, { mics } = await St.listMics(); $("micSel").replaceChildren(...mics.map((m) => new Option(m.label, m.id)));
        const pick = ev.kind === "added" ? mics.find((m) => m.id === ev.mics[0].id) : mics.find((m) => m.id === before) ?? mics[0];
        if (!pick) return; $("micSel").value = pick.id; await St.setMic({ id: pick.id }); if (ev.kind === "added") rememberMic(pick.id);
        $("micChip").lastChild.textContent = pick.label;
        toast(ev.kind === "added" ? `Micro branché : ${pick.label} — utilisé.` : "Micro débranché : micro du téléphone utilisé.", 4000);
      } catch {}
    });
    St.addListener("error", (e) => { // erreur grave du moteur natif : on repasse sur le moteur web, sans perdre la prise en cours
      logEvent("erreur", "moteur natif : " + (e?.message ?? "erreur"));
      try { sessionStorage.setItem("gs.nativeFailed", e?.message || "erreur"); } catch {}
      if (rec) { toast("Moteur natif en erreur : arrêtez la prise, l’app basculera sur le moteur web.", 8000); return; }
      toast("Moteur natif en erreur : bascule sur le moteur web…", 3000); setTimeout(() => location.reload(), 1200);
    });
  }
  // micros vus par Android
  try {
    const { mics } = await St.listMics(); $("micSel").replaceChildren(...mics.map((m) => new Option(m.label, m.id)));
    const pick = mics.find((m) => m.id === micId) ?? mics[0];
    if (pick) { $("micSel").value = pick.id; await St.setMic({ id: pick.id }); $("micChip").innerHTML = MIC_SVG + "<span></span>"; $("micChip").lastChild.textContent = pick.label; $("micChip").hidden = false; }
    hasMic = mics.length > 0;
  } catch {}
  St.setAudio({ noiseSuppression: $("ns").checked }).catch(() => {});
  $("micSel").onchange = (e) => { rememberMic(e.target.value); St.setMic({ id: e.target.value }); $("micChip").lastChild.textContent = e.target.selectedOptions[0]?.textContent ?? ""; };
  $("start").hidden = true; $("bar").hidden = false; $("rec").hidden = false; $("strip").hidden = false; keepAwake();
  running = true; lastParams = ""; lastSusp = false;
  setupLens(); sendViewport(); setTimeout(sendViewport, 300); sendBgNative(bgCur); nativeTick();
  setAi("ok", "Natif"); logEvent("info", `moteur natif démarré · caméra ${cam.width}×${cam.height}`);
  import("/src/ui/quick-edit.ts").catch(() => {}); import("/src/ui/library.ts").catch(() => {});
}
function stopNativeUi() { nativeOn = false; document.documentElement.classList.remove("native"); }
const keepAwake = () => navigator.wakeLock?.request("screen").catch(() => {});
/* Arrière-plan pendant une prise (web) : l'image du canevas se figerait dans la vidéo. On met l'enregistreur en pause et on
   reprend au retour ; le temps passé en arrière-plan est retiré du chrono (t0r décalé). La prise native continue côté Android. */
let recPausedAt = 0;
const recResumeClock = () => { if (recPausedAt) { t0r += performance.now() - recPausedAt; recPausedAt = 0; } };
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "visible") {
    if (running) keepAwake();
    if (rec && !rec.native && rec.state === "paused") { recResumeClock(); try { rec.resume(); } catch {} toast("Prise reprise.", 2500); }
  } else if (rec && !rec.native && rec.state === "recording") {
    try { rec.requestData?.(); rec.pause(); recPausedAt = performance.now(); } catch { toast("L’application est passée en arrière-plan : la vidéo enregistrée s’est figée pendant ce temps.", 8000); }
  }
});
/* ---------- Commandes ---------- */
$("bClose").onclick = () => ($("panel").hidden = true);
$("bMirror").onclick = () => { S.mirror = !S.mirror; $("bMirror").setAttribute("aria-pressed", String(S.mirror)); };
$("bFlip").onclick = async () => {
  if (nativeOn) { const f = nativeFacing === "user" ? "environment" : "user"; try { const c = await St.start({ facing: f }); nativeFacing = f; nativeCam = { w: c.width, h: c.height }; S.mirror = f === "user"; $("bMirror").setAttribute("aria-pressed", String(S.mirror)); setupLens(); } catch (e) { showErr("Changement de caméra impossible : " + (e?.message ?? e)); } return; } try { await startCam(facing === "user" ? "environment" : "user"); } catch (e) { showErr("Changement de caméra impossible : " + (e?.message ?? e)); } };
for (const [id, key] of [["zoom","zoom"],["px","px"],["py","py"],["br","br"],["ct","ct"],["sa","sa"],["lo","lo"],["hi","hi"],["stab","stab"],["dsp","dsp"],["wrap","wrap"],["shd","shd"],["lgt","lgt"],["skin","skin"],["warm","warm"],["harm","harm"],["par","par"]])
  $(id).oninput = (e) => (S[key] = parseFloat(e.target.value));
$("inv").onchange = (e) => (S.invert = e.target.checked);
/* ---------- Panneaux ---------- */
const panels = ["panel", "pScript", "pAudio"];
const openP = (id) => panels.forEach((p) => ($(p).hidden = p !== id));
$("bDecor").onclick = () => openP("panel"); $("bScript").onclick = () => openP("pScript"); $("bAudio").onclick = () => openP("pAudio");
document.querySelectorAll("[data-close]").forEach((b) => (b.onclick = () => (b.closest(".panel").hidden = true)));
$("res").onchange = (e) => { if (rec) { e.target.value = String(H); toast("Changez la qualité avant d’enregistrer."); return; } H = +e.target.value; W = Math.round(H * TA); canvas.width = W; canvas.height = H; };

/* ---------- Audio ---------- */
let actx, micSrc, gainN, analyser, dest, micStream, hasMic = false;
/* Micro : choix mémorisé ; un micro branché (USB, Bluetooth, cravate) est pris automatiquement, retour au micro du téléphone
   s'il est débranché. Le changement se fait sans couper l'enregistrement (le flux enregistré part du nœud de gain, pas du micro). */
let micId = ""; try { micId = localStorage.getItem("gs.mic") || ""; } catch {}
const MIC_SVG = '<svg class="i" viewBox="0 0 24 24" style="width:16px;height:16px"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/></svg>';
let knownMics = new Set();
const listMics = async () => (await navigator.mediaDevices.enumerateDevices()).filter((d) => d.kind === "audioinput");
const shortMic = (l) => (!l || /^(default|défaut|built-in|internal)/i.test(l) ? "Micro du téléphone" : l).replace(/\s*\([0-9a-f]{4}:[0-9a-f]{4}\)/i, "").slice(0, 28);
// Appels en file : plusieurs « devicechange » d'affilée (micro Bluetooth) ne laissent pas un flux micro ouvert pour rien.
let micChain = Promise.resolve();
function initMic(id = micId) { const p = micChain.then(() => initMicNow(id)); micChain = p.catch(() => {}); return p; }
async function initMicNow(id) {
  try {
    micStream?.getTracks().forEach((t) => t.stop());
    const get = (dev) => navigator.mediaDevices.getUserMedia({ video: false, audio: { deviceId: dev ? { exact: dev } : undefined, noiseSuppression: $("ns").checked, echoCancellation: false, autoGainControl: false, channelCount: 1 } });
    try { micStream = await get(id); } catch (e) { if (!id) throw e; micStream = await get(""); } // micro mémorisé absent : micro par défaut
    actx ??= new AudioContext(); await actx.resume();
    if (!gainN) { gainN = actx.createGain(); analyser = actx.createAnalyser(); analyser.fftSize = 1024; dest = actx.createMediaStreamDestination(); gainN.connect(analyser); gainN.connect(dest); }
    micSrc?.disconnect(); micSrc = actx.createMediaStreamSource(micStream); micSrc.connect(gainN);
    gainN.gain.value = +$("gain").value; hasMic = true;
    const tr = micStream.getAudioTracks()[0], cur = tr.getSettings().deviceId, devs = await listMics();
    knownMics = new Set(devs.map((d) => d.deviceId));
    $("micSel").replaceChildren(...devs.map((d, i) => new Option(d.label || "Micro " + (i + 1), d.deviceId)));
    if (cur) $("micSel").value = cur;
    $("micChip").innerHTML = `<svg class="i" viewBox="0 0 24 24" style="width:16px;height:16px"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/></svg><span></span>`; $("micChip").lastChild.textContent = shortMic(tr.label); $("micChip").hidden = false;
    tr.addEventListener("ended", () => { if (micStream?.getAudioTracks()[0] !== tr) return; hasMic = false; toast("Micro interrompu : micro du téléphone utilisé."); initMic(""); });
  } catch { hasMic = false; $("micSel").replaceChildren(new Option("Micro indisponible", "")); $("micChip").innerHTML = `<svg class="i" viewBox="0 0 24 24" style="width:16px;height:16px"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/></svg><span>Aucun micro</span>`; $("micChip").hidden = false; }
}
const rememberMic = (id) => { micId = id; try { localStorage.setItem("gs.mic", id); } catch {} };
$("micSel").onchange = (e) => { rememberMic(e.target.value); initMic(e.target.value).then(() => toast("Micro : " + shortMic(micStream?.getAudioTracks()[0]?.label), 2000)); };
navigator.mediaDevices?.addEventListener?.("devicechange", async () => {
  if (!micStream) return;
  const devs = await listMics(), curId = micStream.getAudioTracks()[0]?.getSettings().deviceId;
  const added = devs.find((d) => !knownMics.has(d.deviceId) && !["default", "communications", ""].includes(d.deviceId));
  if (added) { rememberMic(added.deviceId); await initMic(added.deviceId); toast("Micro branché : " + shortMic(added.label) + " — utilisé.", 4000); }
  else if (curId && !devs.some((d) => d.deviceId === curId)) { await initMic(""); toast("Micro débranché : micro du téléphone utilisé.", 4000); }
  else { knownMics = new Set(devs.map((d) => d.deviceId)); }
});
$("micChip").onclick = () => openP("pAudio");
$("ns").onchange = () => (nativeOn ? St.setAudio({ noiseSuppression: $("ns").checked }).catch(() => {}) : initMic($("micSel").value));
$("gain").oninput = (e) => gainN && (gainN.gain.value = +e.target.value);
$("mon").onchange = (e) => { if (!gainN) return; if (e.target.checked) gainN.connect(actx.destination); else gainN.disconnect(actx.destination); };
const abuf = new Float32Array(1024);
setInterval(() => { if (!analyser) return; analyser.getFloatTimeDomainData(abuf); let pk = 0, ss = 0; for (const v of abuf) { pk = Math.max(pk, Math.abs(v)); ss += v * v; }
  coachRms(Math.sqrt(ss / abuf.length)); vad?.update(Math.sqrt(ss / abuf.length), performance.now()); /* détection de parole pour le prompteur */ $("meter").firstElementChild.style.width = Math.min(100, pk * 100) + "%"; $("meter").classList.toggle("clip", pk > .97); }, 60);

/* ---------- Enregistrement ---------- */
let rec = null, t0r = 0, recTimer = 0, recMime = "";
/* Planche de comic présentée en direct (src/ui/presenter.ts) : chargée à la demande. La planche devient le décor ;
   le présentateur pilote le cadrage du décor (zoom, décalages) — le même que dans les réglages, donc gravé dans la prise. */
let pres = null;
const presStage = window.gsPresStage = {
  saved: null,
  async show(blob) {
    for (let k = lib.length - 1; k >= 0; k--) if (String(lib[k].id).startsWith('pres-')) lib.splice(k, 1); // une seule planche à la fois
    const id = 'pres-' + Date.now(); lib.push({ id, kind: 'img', blob, thumb: await makeThumb(blob, false) }); renderStrip(); await setBg(lib.length - 1);
    for (let k = 0; k < 200 && !(bgCur && bgCur.w && lib[bi]?.id === id); k++) await new Promise((r) => setTimeout(r, 50));
    return { w: bgCur?.w || 1, h: bgCur?.h || 1 };
  },
  get: () => ({ zoom: S.zoom, px: S.px, py: S.py }),
  set: (v) => { S.zoom = v.zoom; S.px = v.px; S.py = v.py; },
  cover: (z, px, py) => cover(bgCur?.w || 1080, bgCur?.h || 1920, z, px, py),
  begin() { this.saved = { zoom: S.zoom, px: S.px, py: S.py, par: S.par, id: lib[bi]?.id }; S.par = 0; },
  end() {
    const sv = this.saved; this.saved = null; if (!sv) return;
    S.zoom = sv.zoom; S.px = sv.px; S.py = sv.py; S.par = sv.par;
    for (let k = lib.length - 1; k >= 0; k--) if (String(lib[k].id).startsWith('pres-')) lib.splice(k, 1);
    renderStrip(); const i = lib.findIndex((x) => x.id === sv.id); setBg(i >= 0 ? i : 0);
  },
};
$("bPage").onclick = () => { if (pres?.open) { pres.close(); return; } $("pageFile").click(); };
$("pageFile").onchange = async (e) => {
  const files = [...e.target.files]; e.target.value = ""; if (!files.length) return;
  try { const { Presenter } = await import("/src/ui/presenter.ts");
    pres ??= new Presenter(document.querySelector(".frame"), presStage);
    const n = await pres.load(files, (m) => toast(m, 60000)); toast(`📖 ${files.length} planche(s) en décor · ${n.join(" + ")} case(s) repérée(s). Touchez une case pour zoomer, ‹ › pour avancer, ✎ pour corriger.`, 5000);
  } catch (err) { toast("Planche illisible : " + (err?.message ?? err), 5000); }
};
const MIMES = ["video/mp4;codecs=avc1.42E01E,mp4a.40.2", "video/mp4", "video/webm;codecs=vp9,opus", "video/webm;codecs=vp8,opus", "video/webm"];
let cdTimer = 0;
try { $("cdOn").checked = localStorage.getItem("gs.cd") !== "0"; } catch {}
$("cdOn").onchange = (e) => { try { localStorage.setItem("gs.cd", e.target.checked ? "1" : "0"); } catch {} };
/** Compte à rebours 3-2-1 (toucher à nouveau pour annuler), puis enregistrement + prompteur depuis le début. */
function countdown() {
  return new Promise((res) => {
    let n = 3; const el = $("cd"); el.hidden = false; $("rec").classList.add("on");
    const show = () => { buzz(12); el.textContent = n; el.classList.remove("pop"); void el.offsetWidth; el.classList.add("pop"); };
    show(); cdTimer = setInterval(() => { if (--n > 0) return show(); clearInterval(cdTimer); cdTimer = 0; el.hidden = true; res(true); }, 1000);
    countdown.cancel = () => { clearInterval(cdTimer); cdTimer = 0; el.hidden = true; $("rec").classList.remove("on"); res(false); };
  });
}
$("rec").onclick = async () => {
  buzz(18);
  if (rec) return stopRec();
  if (cdTimer) return countdown.cancel();
  if (recStarting) return; // l'enregistreur se prépare : un 2ᵉ appui lancerait une 2ᵉ prise jamais arrêtée
  if ($("cdOn").checked && !(await countdown())) return;
  await startRec(); if (!rec) $("rec").classList.remove("on");
  if (rec && $("cdOn").checked && $("tpShow").checked) { tpRestart(); if (!tpOn) tpToggle(); }
};
/** Au début d'une prise : une préparation de modèle en cours est annulée (elle chargerait le GPU), puis relancée à la fin. */
function pauseModelPrep() {
  if (!pendingModel || recovering) return; // une relance de secours n'est jamais suspendue
  if (pendingWk) { pendingWk.cancelled = true; pendingWk.terminate(); }
  deferredModel = pendingModel; pendingModel = null; pendingWk = null;
}
async function startRec() {
  recStarting = true; pauseModelPrep(); // dès le début du démarrage (l'enregistreur met un instant à se préparer)
  try { await startRecInner(); }
  finally { recStarting = false; if (!rec && deferredModel) setModel(deferredModel); } // prise non lancée : on reprend la préparation
}
let nativeRecT = 0;
async function startRecNative() {
  recMime = "video/mp4"; writer = null; chunks = [];
  const be = await backendP; navigator.storage?.persist?.().catch(() => {});
  if (be) { try { const RW = (await modP)[0].RecordingWriter; writer = new RW(be, "rec-" + Date.now(), "video/mp4"); await writer.start(); }
    catch (e) { writer = null; if (/insuffisant/.test(e.message)) { toast("Espace insuffisant : supprimez d’anciennes prises.", 6000); return library(); } } }
  try { await St.startRecording({ width: W, height: H, bitrate: H > 1920 ? 20e6 : H > 1280 ? 14e6 : 8e6 }); }
  catch (e) { return toast(e?.message ?? "Enregistrement impossible", 6000); }
  rec = { state: "recording", native: true, stop() { this.state = "inactive"; finishNative(); } }; logEvent("info", `prise native ${W}×${H}`);
  t0r = performance.now(); nativeRecT = t0r; pres?.recStart();
  recPeak = 0; $("rec").classList.add("on"); $("recChip").hidden = false;
  recTimer = setInterval(() => { const s = ((performance.now() - t0r) / 1000) | 0; $("recChip").textContent = `${String((s / 60) | 0).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`; }, 250);
}
/** Fin d'une prise native : le MP4 écrit par Android est copié (par morceaux) dans « Mes prises », puis la suite habituelle. */
async function finishNative() {
  window.gsRecEnd = performance.now();
  const dur = performance.now() - t0r; toast("Finalisation de la prise…", 30000);
  try {
    const r = await St.stopRecording(), resp = await fetch(window.Capacitor.convertFileSrc(r.path));
    if (writer) {
      const rd = resp.body.getReader(); let buf = [], size = 0;
      for (;;) { const { done, value } = await rd.read(); if (value) { buf.push(value); size += value.length; }
        if ((done && size) || size >= 4e6) { writer.write(new Blob(buf), dur); buf = []; size = 0; } if (done) break; }
    } else chunks = [await resp.blob()];
    St.discard({ path: r.path }).catch(() => {});
    $("toast").hidden = true; t0r = performance.now() - dur; finishRec();
  } catch (e) { rec = null; logEvent("erreur", "prise native : " + (e?.message ?? e)); toast("Prise non enregistrée : " + (e?.message ?? e), 8000); }
}
async function startRecInner() {
  if (nativeOn) return startRecNative();
  if (typeof MediaRecorder === "undefined") return toast("MediaRecorder indisponible sur ce navigateur.");
  recMime = MIMES.find((m) => MediaRecorder.isTypeSupported(m));
  if (!recMime) return toast("Aucun format d’enregistrement pris en charge.");
  const est = await navigator.storage?.estimate?.();
  if (est && est.quota - est.usage < 300e6) toast("Espace de stockage faible : libérez de la place.");
  const vs = canvas.captureStream(30);
  if (hasMic) dest.stream.getAudioTracks().forEach((t) => vs.addTrack(t)); else toast("Micro indisponible : enregistrement sans son.");
  let r;
  try { r = new MediaRecorder(vs, { mimeType: recMime, videoBitsPerSecond: H > 1920 ? 20e6 : H > 1280 ? 14e6 : 8e6, audioBitsPerSecond: 192000 }); } catch (e) { return toast("Enregistreur impossible : " + e.message); }
  writer = null; chunks = [];
  const be = await backendP;
  navigator.storage?.persist?.().catch(() => {}); // demande au navigateur de ne jamais effacer les prises pour faire de la place
  if (be) { try { const RW = (await modP)[0].RecordingWriter; writer = new RW(be, "rec-" + Date.now(), recMime.split(";")[0]); await writer.start(); }
    catch (e) { writer = null; if (/insuffisant/.test(e.message)) { toast("Espace insuffisant : supprimez d’anciennes prises.", 6000); return library(); } toast("Sauvegarde progressive indisponible : enregistrement en mémoire.", 6000); } }
  else toast("Mode mémoire (sauvegarde progressive indisponible).", 4000);
  if (writer) writer.onWarning = (c, d) => toast(c === "low_space" ? "Espace faible : arrêtez bientôt." : c === "backlog" ? "Disque lent : écriture en retard." : "Erreur d’écriture : " + d, 6000);
  rec = r;
  r.ondataavailable = (e) => (writer ? writer.write(e.data, performance.now() - t0r) : e.data.size && chunks.push(e.data));
  r.onerror = (e) => toast("Erreur d’enregistrement : " + (e.error?.message ?? "inconnue"));
  r.onstop = () => { vs.getVideoTracks().forEach((t) => t.stop()); finishRec(); }; // la capture du canevas ne reste pas ouverte (pistes audio partagées : gardées)
  await actx?.resume();
  r.start(1000); t0r = performance.now(); pres?.recStart();
  recPeak = 0; $("rec").classList.add("on"); $("recChip").hidden = false;
  recTimer = setInterval(() => { const s = ((performance.now() - t0r) / 1000) | 0; $("recChip").textContent = `${String((s / 60) | 0).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`; }, 250);
}
function stopRec() { if (pres) { const pd = pres.recStop((performance.now() - t0r) / 1000); try { pd ? localStorage.setItem("gs.pres.pending", JSON.stringify(pd)) : localStorage.removeItem("gs.pres.pending"); } catch {} }
  recResumeClock(); window.gsRecEnd = performance.now(); clearInterval(recTimer); if (rec.state !== "inactive") rec.stop(); $("rec").classList.remove("on"); $("recChip").hidden = true; }
async function finishRec() {
  const type = recMime.split(";")[0], ext = type === "video/mp4" ? "mp4" : "webm";
  rec = null; let blob;
  if (deferredModel) setModel(deferredModel); // changement de modèle reporté pendant la prise
  let id = null;
  try {
    if (writer) { const meta = await writer.finish(performance.now() - t0r); id = meta.id; blob = await (await backendP).file(meta.id); } // adossé au disque
    else { blob = new Blob(chunks, { type }); chunks = []; }
  } catch (e) {
    logEvent("erreur", "fin de prise : " + (e?.message ?? e));
    toast("La prise n’a pas pu être finalisée" + (id || writer ? " : elle reste récupérable dans « Mes prises »." : "."), 8000);
    if (writer) library(); return;
  }
  if (id) refreshLibThumb(blob, id);
  openPreview(blob, id, `${W}×${H} · ${type} · ${(blob.size / 1e6).toFixed(1)} Mo — téléchargez avant de fermer.`);
}
let pvId = null, pvSaved = false, pvBlob = null;
function openPreview(blob, id, info) {
  const url = URL.createObjectURL(blob), ext = blob.type === "video/mp4" ? "mp4" : "webm";
  pvId = id; pvBlob = blob; pvSaved = false; $("pvVid").src = url; const a = $("dl"); a.href = url; a.download = `green-studio-${Date.now()}.${ext}`;
  $("pvInfo").textContent = info; $("pv").hidden = false;
  if (recPeak > 0 && recPeak < 0.012 && performance.now() - (window.gsRecEnd ?? 0) < 60000) { // prise qui vient d'être filmée, voix à peine audible
    const t = $("toast"); t.classList.remove("ok"); toast("⚠ Son très faible : votre voix est presque inaudible. Vérifiez le micro choisi (barre du haut) et parlez plus près.", 8000);
    logEvent("warn", "prise au son très faible, crête " + recPeak.toFixed(4)); }
  import("/src/ui/quick-edit.ts").then((m) => m.prewarmASR?.()).catch(() => {}); // modèle de transcription chargé pendant que l'on regarde la prise
}
async function showPending() {
  const m = pendingRecs.shift(); if (!m || !$("pv").hidden) return;
  try { const b = await backendP; const f = await b.file(m.id); if (!f.size) { b.remove(m.id).catch(() => {}); return showPending(); }
    b.putMeta({ ...m, seen: true }).catch(() => {});
    openPreview(f, m.id, `Prise du ${new Date(m.startedAt).toLocaleString()} · ${(f.size / 1e6).toFixed(1)} Mo${m.status === "recovered" ? " (récupérée après interruption)" : ""}${pendingRecs.length ? ` · encore ${pendingRecs.length}` : ""}`);
  } catch { showPending(); }
}
$("dl").addEventListener("click", (e) => {
  pvSaved = true; if (!NATIVE) return;
  e.preventDefault(); saveBlob(pvBlob, $("dl").download).catch((err) => { pvSaved = false; toast("Échec de l’enregistrement : " + (err?.message ?? err), 6000); });
});
if (NATIVE) { $("dl").textContent = "Enregistrer dans la Galerie"; $("pvShare").hidden = false; }
$("pvShare").onclick = () => pvBlob && shareBlob(pvBlob, $("dl").download).then(() => (pvSaved = true)).catch((err) => toast("Partage impossible : " + (err?.message ?? err), 6000));
$("pvClose").onclick = async () => {
  const v = $("pvVid"); $("pv").hidden = true; v.pause(); URL.revokeObjectURL(v.src); v.removeAttribute("src"); v.load();
  if (pvId) {
    // Les prises restent dans « Mes prises » (suppression explicite, ou nettoyage des prises téléchargées en un geste).
    const b = await backendP, id = pvId;
    if (pvSaved && b) { const m = (await b.listMeta()).find((x) => x.id === id); if (m) b.putMeta({ ...m, downloaded: true }).catch(() => {}); }
    else if (!pvSaved) toast("Prise gardée dans « Mes prises ».", 3000);
    libRefresh?.();
  }
  pvId = null; pvBlob = null; showPending();
};
/* ---------- Montage (Quick Edit) ---------- */
async function edit(file, key, fromLib = false, autoClean = false, express = false) {
  $("pvVid").pause(); suspended = true;
  try { const { openEditor } = await import("/src/ui/quick-edit.ts"); await openEditor({ file, key, toast, autoClean, express, ...(NATIVE ? { save: saveBlob, share: shareBlob } : {}), onClose: () => (suspended = fromLib || !!libRefresh) }); }
  catch (e) { suspended = false; toast("Montage indisponible : " + (e?.message ?? e), 6000); }
}
// La prise reste dans le stockage tant que l'aperçu est ouvert : le montage lit le fichier sur disque, sans copie.
$("pvEdit").onclick = () => pvBlob && edit(pvBlob, pvId ?? `mem-${pvBlob.size}`);
// Un geste : transcription + suppression de tous les défauts détectés (bégaiements, « euh », répétitions, silences, bords muets)
$("pvClean").onclick = () => pvBlob && edit(pvBlob, pvId ?? `mem-${pvBlob.size}`, false, true);
// Express : un geste après la prise → transcription, nettoyage, modèle d'émission, export, Galerie
$("pvExpress").onclick = () => pvBlob && edit(pvBlob, pvId ?? `mem-${pvBlob.size}`, false, true, true);
$("openEdit").onclick = () => $("editFile").click();
/* Miniature de la dernière prise sur le bouton « Mes prises » (comme l'appareil photo du téléphone). */
function setLibThumb(d) { const b = $("bLib"); if (!d) { b.classList.remove("has"); b.style.backgroundImage = ""; return; } b.style.backgroundImage = `url(${d})`; b.classList.add("has"); }
async function refreshLibThumb(blob, id) {
  try {
    if (blob && id) { const { thumb } = await import("/src/ui/library.ts"); const d = await thumb(blob); try { localStorage.setItem("gs.th." + id, d); } catch {} return setLibThumb(d); }
    const b = await backendP; if (!b) return;
    const last = (await b.listMeta()).filter((m) => m.status !== "failed" && m.status !== "recording").sort((x, y) => y.startedAt - x.startedAt)[0];
    let d = null; try { d = last && localStorage.getItem("gs.th." + last.id); } catch {}
    if (last && !d) { const { thumb } = await import("/src/ui/library.ts"); d = await thumb(await b.file(last.id)).catch(() => null); try { d && localStorage.setItem("gs.th." + last.id, d); } catch {} }
    setLibThumb(d);
  } catch { /* miniature facultative */ }
}
refreshLibThumb();
import("/src/ui/editstore.ts").then((m) => m.editPurgeMem()).catch(() => {}); // montages de prises « en mémoire » : inutilisables après un rechargement
/** Petite vibration de confirmation (déclencheur, objectifs, décors). */
const buzz = (ms = 8) => { try { navigator.vibrate?.(ms); } catch {} };
/* ---------- Mes prises ---------- */
let libRefresh = null;
async function library() {
  const b = await backendP; if (!b) return toast("Stockage indisponible sur ce navigateur.");
  suspended = true;
  const { openLibrary } = await import("/src/ui/library.ts");
  const lib = await openLibrary({ backend: b, toast, save: saveBlob,
    onPlay: (m, f) => openPreview(f, m.id, `Prise du ${new Date(m.startedAt).toLocaleString()} · ${(f.size / 1e6).toFixed(1)} Mo`),
    onEdit: (m, f) => edit(f, m.id, true),
    onAssemble: async (files, ids) => {
      try { const { concatVideos } = await import("/src/core/media.ts"); toast("Assemblage des prises…", 60000);
        const r = await concatVideos(files, { onProgress: (p) => toast(`Assemblage des prises : ${Math.round(p * 100)} %`, 60000) });
        toast(`${files.length} prises assemblées.`, 2500); logEvent("info", `assemblage ${files.length} prises, ${(r.blob.size / 1e6).toFixed(1)} Mo`);
        edit(r.blob, "asm-" + ids.join("+"), true);
      } catch (e) { toast("Assemblage impossible : " + (e?.message ?? e), 6000); logEvent("error", "assemblage : " + (e?.message ?? e)); } },
    onClose: () => { suspended = false; libRefresh = null; refreshLibThumb(); } });
  libRefresh = lib.refresh;
}
$("openLib").onclick = $("bLib").onclick = library;
$("editFile").onchange = (e) => { const f = e.target.files?.[0]; e.target.value = ""; if (f) edit(f, `file-${f.name}-${f.size}-${f.lastModified}`); };

/* ---------- Téléprompteur ---------- */
// Trois modes : vitesse fixe ; « suit ma voix » (hors ligne : avance quand vous parlez, s'arrête quand vous vous taisez) ;
// « suit mes mots » (reconnaissance vocale de Chrome : se cale sur le mot prononcé, même après un saut ou une reprise).
const tp = $("tp"); let tpOn = false, tpLast = 0, tpY = 0, tpTok = null, tpPos = 0, tpTarget = null, tpTxt = null, PM = null, vad = null, recog = null;
const escH = (x) => x.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c]);
import("/src/core/prompter.ts").then((m) => { PM = m; vad = new m.VoiceDetector(); tpTxt = null; tpApply(); }).catch(() => {});
const tpMode = () => $("tpMode").value;
const HINTS = { voice: "Le texte avance quand vous parlez (à la vitesse choisie) et s’arrête quand vous vous taisez. Hors ligne.",
  words: NATIVE ? "Le texte se cale sur vos mots, même si vous sautez ou reprenez une phrase. Reconnaissance vocale d’Android sur le téléphone, sans internet. Repli automatique sur « Suit ma voix » si le micro est occupé." : "Le texte se cale sur vos mots, même si vous sautez ou reprenez une phrase. Utilise la reconnaissance vocale de Chrome (le son est analysé par Google). Repli automatique sur « Suit ma voix » si indisponible.",
  fixed: "Défilement continu à la vitesse choisie." };
function tpApply() {
  const txt = $("tpIn").value || "Ajoutez votre script dans le panneau Script.";
  if (txt !== tpTxt) {
    tpTxt = txt;
    if (PM) { tpTok = PM.tokenize(txt); const wi = new Map(tpTok.wordIdx.map((p, k) => [p, k]));
      tp.innerHTML = tpTok.parts.map((p, i) => (wi.has(i) ? `<span data-w="${wi.get(i)}">${escH(p)}</span>` : escH(p))).join(""); tpPos = 0; }
    else tp.textContent = txt;
  }
  tp.style.fontSize = $("tpSize").value + "px"; tp.style.top = $("tpPos").value + "%"; tp.hidden = !$("tpShow").checked;
  $("tpHint").textContent = HINTS[tpMode()];
  try { localStorage.setItem("gs.script", $("tpIn").value); localStorage.setItem("gs.tpMode", tpMode()); } catch {}
}
let readUpTo = 0;
function markRead() { // estompe les mots déjà dits (mode « mots »)
  const sp = tp.querySelectorAll("span[data-w]"), to = tpMode() === "words" ? tpPos : 0;
  for (let i = Math.min(readUpTo, to); i < Math.max(readUpTo, to); i++) sp[i]?.classList.toggle("rd", i < to);
  readUpTo = to;
}
function aimAt(pos) { const sp = tp.querySelector(`span[data-w="${Math.min(pos, (tpTok?.norm.length ?? 1) - 1)}"]`); if (sp) tpTarget = Math.max(0, sp.offsetTop - tp.clientHeight * 0.3); }
// Moteur natif : reconnaissance vocale d'Android SUR L'APPAREIL (hors ligne)
let nativeWords = false;
let retakeT = 0;
function heardWords(text) { // mots entendus → position dans le script (même alignement que dans le navigateur)
  // « je reprends » / « coupez » pendant l'enregistrement : confirmé tout de suite (le montage retirera la tentative)
  if (!$("recChip").hidden && /\b(je reprends?|on reprend|je recommence|on recommence|coupez)\s*$/i.test(text.trim()) && performance.now() - retakeT > 4000) {
    retakeT = performance.now(); buzz(30); const t = $("toast"); t.classList.add("ok"); toast("↺ Reprise notée : la tentative sera retirée au montage", 2500); setTimeout(() => t.classList.remove("ok"), 2600); logEvent("info", "reprise vocale");
  }
  if (!PM || !tpTok) return; const heard = text.split(/\s+/).map(PM.normWord).filter(Boolean);
  const p = PM.align(tpTok.norm, heard, tpPos); if (p != null && p !== tpPos) { tpPos = p; markRead(); aimAt(p); }
}
async function startNativeWords() {
  if (!startNativeWords.wired) { startNativeWords.wired = true;
    St.addListener("words", (w) => heardWords(w.text));
    St.addListener("wordsError", (e) => { nativeWords = false; $("tpMode").value = "voice"; tpApply(); logEvent("alerte", "suivi des mots : code " + e.code);
      toast("Suivi des mots indisponible (micro occupé ou langue absente) : le prompteur suit votre voix.", 5000); }); }
  try { const r = await St.startWords({ lang: "fr-FR" }); nativeWords = true; logEvent("info", "suivi des mots " + (r.onDevice ? "sur l'appareil" : "en ligne")); }
  catch (e) { $("tpMode").value = "voice"; tpApply(); toast("Suivi des mots indisponible : le prompteur suit votre voix.", 4000); }
}
function startRecog() {
  if (nativeOn) return startNativeWords();
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR || !PM) { toast("Suivi des mots indisponible ici : le prompteur suit votre voix.", 4000); $("tpMode").value = "voice"; tpApply(); return; }
  stopRecog(); const r = new SR(); recog = r; r.lang = "fr-FR"; r.continuous = true; r.interimResults = true; r.maxAlternatives = 1;
  r.onresult = (e) => {
    const res = e.results[e.results.length - 1], heard = res[0].transcript.split(/\s+/).map(PM.normWord).filter(Boolean);
    const p = PM.align(tpTok.norm, heard, tpPos); if (p != null && p !== tpPos) { tpPos = p; markRead(); aimAt(p); }
  };
  r.onerror = (e) => {
    if (["not-allowed", "service-not-allowed", "audio-capture", "network", "language-not-supported"].includes(e.error)) {
      stopRecog(); $("tpMode").value = "voice"; tpApply(); toast("Suivi des mots indisponible (" + e.error + ") : le prompteur suit votre voix.", 5000); }
  };
  r.onend = () => { if (recog === r && tpOn && tpMode() === "words") try { r.start(); } catch {} }; // Chrome s'arrête après un silence : on relance
  try { r.start(); } catch {}
}
function stopRecog() { const r = recog; recog = null; try { r?.abort(); } catch {} if (nativeWords) { nativeWords = false; St?.stopWords().catch(() => {}); } }
function tpToggle() {
  tpOn = !tpOn; if (tpOn) { tpY = tp.scrollTop; tpTarget = null; } $("tpPlay").textContent = tpOn ? "⏸ Pause" : "▶ Lancer";
  if (tpOn && tpMode() === "words") startRecog(); else stopRecog();
}
function tpStep(ts) {
  const dt = Math.min(300, ts - tpLast), mode = tpMode(), max = tp.scrollHeight - tp.clientHeight;
  tp.classList.toggle("talk", !!(tpOn && mode !== "fixed" && vad?.speaking));
  if (tpOn) {
    if (mode === "words") { if (tpTarget != null) tpY += (tpTarget - tpY) * Math.min(1, dt / 220); } // glisse en douceur vers le mot dit
    else if (mode === "fixed" || vad?.speaking) tpY += +$("tpSpd").value * dt / 1000;
    tpY = Math.max(0, Math.min(tpY, max)); tp.scrollTop = tpY;
    if (mode === "fixed" && tpY >= max - 1) tpToggle();
  }
  tpLast = ts; requestAnimationFrame(tpStep);
}
requestAnimationFrame(tpStep);
$("tpIn").oninput = () => { $("tpShow").checked = !!$("tpIn").value.trim(); tpApply(); };
$("tpShow").onchange = tpApply; $("tpSize").oninput = tpApply; $("tpPos").oninput = tpApply;
$("tpMode").onchange = () => { tpApply(); markRead(); if (tpOn) { if (tpMode() === "words") startRecog(); else stopRecog(); } };
$("tpPlay").onclick = () => { $("tpShow").checked = true; tpApply(); tpToggle(); }; tp.onclick = tpToggle;
const tpRestart = () => { tpY = 0; tp.scrollTop = 0; tpPos = 0; tpTarget = null; markRead(); };
$("tpTop").onclick = tpRestart;
try { $("tpIn").value = localStorage.getItem("gs.script") || ""; const m = localStorage.getItem("gs.tpMode"); if (m) $("tpMode").value = m; } catch {}

/* ---------- Profils ---------- */
const SK = ["zoom", "px", "py", "br", "ct", "sa", "lo", "hi", "stab", "dsp", "wrap", "shd", "lgt", "skin", "warm", "harm", "par"];
const DEF = {
  "Comics News": { zoom: 1.1, ct: 1.05, sa: 1.1, spd: 40, size: 26, pos: 12 },
  "Comic Analysis": { lo: .38, hi: .68, spd: 30, size: 24, pos: 10 },
  "Hot Takes": { zoom: 1.2, ct: 1.15, sa: 1.25, lo: .33, hi: .62, spd: 55, size: 28, pos: 14 },
  "Podcast": { br: -.05, ct: 1.05, sa: .9, gain: 1.1, ns: true, spd: 25, size: 24, pos: 8 },
};
const BASE = { zoom: 1, px: 0, py: 0, br: 0, ct: 1, sa: 1, lo: .35, hi: .65, stab: .6, dsp: .6, wrap: .3, shd: .25, lgt: 0, skin: .25, warm: 0, harm: .5, par: .6, spd: 40, size: 26, pos: 12, gain: 1, ns: false };
let presets = null; try { presets = JSON.parse(localStorage.getItem("gs.presets")); } catch {}
if (!presets || !Object.keys(presets).length) presets = JSON.parse(JSON.stringify(DEF));
const savePre = () => { try { localStorage.setItem("gs.presets", JSON.stringify(presets)); } catch { toast("Stockage local indisponible : profils non conservés."); } };
function snap() { const o = {}; for (const k of SK) o[k] = S[k]; o.spd = +$("tpSpd").value; o.size = +$("tpSize").value; o.pos = +$("tpPos").value; o.gain = +$("gain").value; o.ns = $("ns").checked; return o; }
function applyPre(p) {
  const v = { ...BASE, ...p };
  for (const k of SK) { S[k] = v[k]; $(k).value = v[k]; }
  $("tpSpd").value = v.spd; $("tpSize").value = v.size; $("tpPos").value = v.pos; $("gain").value = v.gain; if (gainN) gainN.gain.value = v.gain;
  if ($("ns").checked !== v.ns) { $("ns").checked = v.ns; if (hasMic) initMic($("micSel").value); }
  tpApply();
}
function fillPre(sel) { $("preSel").replaceChildren(...Object.keys(presets).map((n) => new Option(n, n))); if (sel) $("preSel").value = sel; }
$("preSel").onchange = () => { applyPre(presets[$("preSel").value]); try { localStorage.setItem("gs.last", $("preSel").value); } catch {} };
$("preSave").onclick = () => { presets[$("preSel").value] = snap(); savePre(); toast("Profil enregistré.", 2000); };
$("preNew").onclick = () => { const n = prompt("Nom du profil :")?.trim(); if (!n) return; presets[n] = snap(); savePre(); fillPre(n); };
$("preDup").onclick = () => { const n = prompt("Nom de la copie :", $("preSel").value + " (copie)")?.trim(); if (!n) return; presets[n] = snap(); savePre(); fillPre(n); };
$("preDel").onclick = () => { if (Object.keys(presets).length < 2) return toast("Gardez au moins un profil."); delete presets[$("preSel").value]; savePre(); fillPre(); $("preSel").onchange(); };
let last = null; try { last = localStorage.getItem("gs.last"); } catch {}
fillPre(last in presets ? last : null); applyPre(presets[$("preSel").value]);
/* ---------- Cadrage caméra ---------- */
function camFit() { const a = video.videoWidth / video.videoHeight; return a ? Math.min(a / TA, TA / a) : 1; }
function setCz(z) { S.cz = z; $("cz").value = z; }
$("cz").oninput = (e) => (S.cz = +e.target.value);
const pickLens = (m) => { lens = m; try { localStorage.setItem("gs.lens", m); } catch {} applyLens(m); };
$("czFit").onclick = () => pickLens("wide"); $("czFill").onclick = () => pickLens("fill");
/* ---------- Bibliothèque de décors ---------- */
const GEN = [['#0f2a1d', '#1c6b46'], ['#1a1033', '#6a3cc2'], ['#0b1f33', '#1f7ab8'], ['#2a0f0f', '#c2573c']];
const lib = [...GEN.map((g, i) => ({ id: 'g' + i, kind: 'gen', g })), { id: 'blur', kind: 'blur' }]; // « Flou » : votre vrai fond, flouté
let bi = 0, swTok = 0; const cache = new Map();
function genCanvas(g) { const c = document.createElement('canvas'); c.width = 720; c.height = 1280; const x = c.getContext('2d'); const gr = x.createLinearGradient(0, 0, 0, 1280); gr.addColorStop(0, g[0]); gr.addColorStop(1, g[1]); x.fillStyle = gr; x.fillRect(0, 0, 720, 1280); return c; }
const idb = new Promise((res, rej) => { try { const r = indexedDB.open('greenstudio', 1); r.onupgradeneeded = () => r.result.createObjectStore('bgs', { keyPath: 'id' }); r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); } catch (e) { rej(e); } });
idb.catch(() => {});
const dbDo = (mode, fn) => idb.then((db) => new Promise((res, rej) => { const t = db.transaction('bgs', mode); const rq = fn(t.objectStore('bgs')); t.oncomplete = () => res(rq && rq.result); t.onerror = () => rej(t.error); }));
async function makeThumb(blob, isVideo) {
  const c = document.createElement('canvas'); c.width = 96; c.height = 96; const x = c.getContext('2d');
  let src, w, h, url;
  if (isVideo) {
    url = URL.createObjectURL(blob); const v = document.createElement('video'); v.muted = true; v.playsInline = true; v.src = url;
    await new Promise((r, j) => { v.onloadeddata = r; v.onerror = j; });
    const sk = new Promise((r) => (v.onseeked = r)); v.currentTime = 0.1; await sk;
    src = v; w = v.videoWidth; h = v.videoHeight;
  } else { src = await createImageBitmap(blob); w = src.width; h = src.height; }
  const s = Math.max(96 / w, 96 / h); x.drawImage(src, (96 - w * s) / 2, (96 - h * s) / 2, w * s, h * s);
  if (url) URL.revokeObjectURL(url); if (src.close) src.close();
  return c.toDataURL('image/jpeg', 0.7);
}
async function srcFor(i) {
  const it = lib[i]; if (!it) return null; if (cache.has(it.id)) return cache.get(it.id);
  let s;
  if (it.kind === 'gen') s = genCanvas(it.g);
  else if (it.kind === 'blur') s = genCanvas(['#2c3036', '#4a5058']); // texture de secours (le fond réel est calculé par le GPU)
  else if (it.kind === 'img') {
    const bmp = await createImageBitmap(it.blob); const k = Math.min(1, (String(it.id).startsWith('pres-') ? 4096 : 1920) / Math.max(bmp.width, bmp.height)); // planche : pleine définition
    const c = document.createElement('canvas'); c.width = Math.round(bmp.width * k); c.height = Math.round(bmp.height * k);
    c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height); bmp.close(); s = c;
  } else { const v = document.createElement('video'); v.src = URL.createObjectURL(it.blob); v.loop = true; v.muted = true; v.playsInline = true; await v.play(); v.pause(); s = v; }
  cache.set(it.id, s); return s;
}
const KEEP = 2; // décors voisins gardés prêts (en mémoire et sur le GPU) de chaque côté
function prune() {
  const keep = new Set(); for (let d = -KEEP; d <= KEEP; d++) keep.add(lib[(bi + d + lib.length * 3) % lib.length].id);
  if (bgPrev) keep.add(bgPrev.id);
  for (const [id, s] of cache) if (!keep.has(id)) { if (s instanceof HTMLVideoElement) { s.pause(); URL.revokeObjectURL(s.src); s.removeAttribute('src'); } cache.delete(id); }
  for (const [id, e] of texCache) if (!keep.has(id) && e !== bgCur && e !== bgPrev) { gl.deleteTexture(e.t); texCache.delete(id); }
}
/** Prépare un décor (décodage + envoi GPU) sans l'afficher : appelé pour les voisins et dès que le doigt touche une vignette. */
function prefetch(i) { i = (i + lib.length) % lib.length; const it = lib[i]; if (!it || texCache.has(it.id)) return;
  srcFor(i).then((s) => { if (s && !texCache.has(it.id)) texFor(it.id, s); }).catch(() => {}); }
async function setBg(i) {
  i = (i + lib.length) % lib.length; const tok = ++swTok, it = lib[i]; let e = texCache.get(it.id);
  if (!e) { let s; try { s = await srcFor(i); } catch { toast('Décor illisible.'); return; } if (tok !== swTok || !s) return; e = texFor(it.id, s); }
  if (bgCur?.video && bgCur !== e) setTimeout(((v) => () => v !== bgCur?.src && v.pause())(bgCur.src), MIX_MS + 50);
  if (e.video) e.src.play().catch(() => {});
  if (bgCur !== e) buzz(6); showBg(e); sendBgNative(e); bi = i; markStrip();
  setTimeout(() => { if (tok !== swTok) return; prune(); for (let d = 1; d <= KEEP; d++) { prefetch(i + d); prefetch(i - d); } }, MIX_MS + 30); // après le fondu
}
function markStrip() {
  const ch = [...$('strip').children]; ch.forEach((el, k) => el.classList.toggle('on', k === bi + 1));
  if (ch[bi + 1]) ch[bi + 1].scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'smooth' });
}
/** Barre « Annuler » quelques secondes après une suppression. */
let snackT = 0;
function snack(msg, undo) { const n = $('snack'); n.dataset.shown = '1'; n.firstElementChild.textContent = msg; n.hidden = false; n.lastElementChild.onclick = () => { n.hidden = true; clearTimeout(snackT); undo(); }; clearTimeout(snackT); snackT = setTimeout(() => (n.hidden = true), 5000); }
const bgPref = (k, v) => { try { if (v === undefined) return JSON.parse(localStorage.getItem(k) || '[]'); localStorage.setItem(k, JSON.stringify(v)); } catch { return []; } };
const saveOrder = () => bgPref('gs.bgOrder', lib.map((x) => x.id));
let editing = false;
function setEditing(on) { editing = on; $('strip').classList.toggle('edit', on); if (on) buzz(12); }
function renderStrip() {
  const st = $('strip'); st.replaceChildren();
  const add = document.createElement('button'); add.className = 'th add'; add.textContent = '+'; add.setAttribute('aria-label', 'Ajouter des décors'); add.onclick = () => $('file').click(); st.appendChild(add);
  lib.forEach((it, i) => {
    const b = document.createElement('button'); b.className = 'th'; b.setAttribute('aria-label', 'Décor ' + (i + 1)); b.dataset.id = it.id;
    b.style.background = it.kind === 'gen' ? `linear-gradient(${it.g[0]},${it.g[1]})` : it.kind === 'blur' ? 'radial-gradient(circle at 50% 38%,#b8c2cc 0,#59616b 45%,#2a2f35 100%)' : `center/cover url(${it.thumb})`;
    if (it.kind === 'blur') { b.textContent = 'Flou'; b.style.fontSize = '11px'; b.style.fontWeight = '700'; b.setAttribute('aria-label', 'Fond flouté'); }
    if (it.kind !== 'blur') { const x = document.createElement('span'); x.className = 'x'; x.textContent = '✕'; x.setAttribute('role', 'button'); x.setAttribute('aria-label', 'Supprimer ce décor'); b.appendChild(x); }
    b.addEventListener('pointerdown', (e) => thumbDown(e, b));
    b.onclick = (e) => { if (e.target.classList?.contains('x')) return delBg(lib.findIndex((x) => x.id === it.id)); if (b.dataset.dragged) { delete b.dataset.dragged; return; } setBg(lib.findIndex((x) => x.id === it.id)); };
    st.appendChild(b);
  });
  const done = document.createElement('button'); done.className = 'th done'; done.textContent = 'OK'; done.onclick = () => setEditing(false); st.appendChild(done);
  st.classList.toggle('edit', editing); markStrip();
}
/* appui long → mode édition ; en mode édition, glisser une vignette la déplace */
function thumbDown(e, b) {
  const id = b.dataset.id, i0 = lib.findIndex((x) => x.id === id); prefetch(i0); // le décor se prépare pendant l'appui
  const x0 = e.clientX, y0 = e.clientY, tDown = performance.now(); let moved = false, dragging = false;
  const lp = editing ? 0 : setTimeout(() => { if (!moved) { setEditing(true); b.dataset.dragged = '1'; } }, 450);
  const move = (ev) => {
    const dx = ev.clientX - x0; if (Math.abs(dx) > 8 || Math.abs(ev.clientY - y0) > 8) moved = true;
    if (!editing) { if (moved) clearTimeout(lp); return; }
    if (!dragging && Math.abs(dx) > 8) { dragging = true; b.classList.add('drag'); b.setPointerCapture?.(ev.pointerId); }
    if (dragging) b.style.transform = `translateX(${dx}px) scale(1.18)`;
  };
  const up = (ev) => {
        clearTimeout(lp); removeEventListener('pointermove', move); removeEventListener('pointerup', up); removeEventListener('pointercancel', up);
    if (!editing && !moved && performance.now() - tDown >= 450) { setEditing(true); b.dataset.dragged = '1'; return; } // appui long (même si le minuteur a pris du retard)
    if (!dragging) return; b.dataset.dragged = '1'; b.classList.remove('drag'); b.style.transform = '';
    // nouvelle place : d'après le centre de la vignette lâchée parmi les autres
    const cx = ev.clientX, others = [...$('strip').querySelectorAll('.th[data-id]')].filter((x) => x !== b);
    let to = others.findIndex((o) => { const r = o.getBoundingClientRect(); return cx < r.left + r.width / 2; }); if (to < 0) to = others.length;
    const from = lib.findIndex((x) => x.id === id), cur = lib[bi]?.id, [it] = lib.splice(from, 1); lib.splice(to, 0, it);
    bi = Math.max(0, lib.findIndex((x) => x.id === cur)); saveOrder(); renderStrip(); buzz(8);
  };
  addEventListener('pointermove', move); addEventListener('pointerup', up); addEventListener('pointercancel', up);
}
function delBg(i) {
  const it = lib[i]; if (!it || it.kind === 'blur') return;
  const cur = lib[bi]?.id; lib.splice(i, 1); cache.delete(it.id);
  if (it.kind === 'gen') bgPref('gs.bgHidden', [...new Set([...bgPref('gs.bgHidden'), it.id])]);
  saveOrder(); const was = cur === it.id; bi = was ? Math.min(i, lib.length - 1) : Math.max(0, lib.findIndex((x) => x.id === cur)); renderStrip(); if (was) setBg(bi);
  // suppression définitive (fichier) seulement quand le délai d'annulation est passé
  const kill = setTimeout(() => { if (it.blob) dbDo('readwrite', (s) => s.delete(it.id)).catch(() => {}); }, 5200);
  snack('Décor supprimé', () => { clearTimeout(kill); if (it.blob) dbDo('readwrite', (st) => st.put({ id: it.id, t: Date.now(), video: it.kind === 'vid', blob: it.blob, thumb: it.thumb })).catch(() => {}); lib.splice(Math.min(i, lib.length), 0, it); if (it.kind === 'gen') bgPref('gs.bgHidden', bgPref('gs.bgHidden').filter((x) => x !== it.id)); saveOrder(); bi = Math.max(0, lib.findIndex((x) => x.id === cur)); renderStrip(); });
}
$('file').multiple = true;
$('file').onchange = async (e) => { const files = [...e.target.files]; e.target.value = ''; await addDecorFiles(files); };
/** Ajoute des décors (images ou vidéos) à la bibliothèque, mémorisés, et affiche le premier. */
async function addDecorFiles(files) {
  let first = -1;
  for (const f of files) {
    const video = f.type.startsWith('video/'); if (!video && !f.type.startsWith('image/')) continue;
    try {
      const thumb = await makeThumb(f, video); const id = 'u' + Date.now() + Math.random().toString(36).slice(2, 5);
      lib.push({ id, kind: video ? 'vid' : 'img', blob: f, thumb }); if (first < 0) first = lib.length - 1;
      dbDo('readwrite', (s) => s.put({ id, t: Date.now(), video, blob: f, thumb })).catch(() => toast('Décor non mémorisé (stockage local indisponible).'));
    } catch { toast('Fichier illisible : ' + f.name); }
  }
  saveOrder(); renderStrip(); if (first >= 0) setBg(first);
}
async function loadLib() {
  try { const rows = await dbDo('readonly', (s) => s.getAll()); rows.sort((a, b) => a.t - b.t).forEach((r) => lib.push({ id: r.id, kind: r.video ? 'vid' : 'img', blob: r.blob, thumb: r.thumb })); } catch {}
  const hidden = new Set(bgPref('gs.bgHidden')), order = bgPref('gs.bgOrder');
  for (let k = lib.length - 1; k >= 0; k--) if (hidden.has(lib[k].id)) lib.splice(k, 1);
  if (order.length) { const pos = (id) => { const p = order.indexOf(id); return p < 0 ? 1e6 : p; }; lib.sort((a, b) => pos(a.id) - pos(b.id)); }
  renderStrip(); setBg(0);
}
loadLib();
document.querySelectorAll('[data-anim]').forEach((b) => (b.onclick = async () => {
  const kind = b.dataset.anim; b.disabled = true; toast('Création du décor animé…', 60000);
  try { const { makeAnimatedDecor } = await import('/src/ui/animdecor.ts'); const f = await makeAnimatedDecor(kind, (p) => toast(`Création du décor animé… ${Math.round(p * 100)} %`, 60000));
    await addDecorFiles([f]); toast('✦ Décor animé ajouté.', 2500); }
  catch (err) { toast('Décor animé impossible : ' + (err?.message ?? err), 6000); }
  finally { b.disabled = false; }
}));

/* ---------- Gestes : mode Sujet (déplacer / pincer ma silhouette) ou mode Fond (décor) ---------- */
let gmode = "sub", lastTap = 0, tapT = 0;
$("gmode").onclick = () => { gmode = gmode === "sub" ? "bg" : "sub"; $("gmode").textContent = gmode === "sub" ? "✋ Sujet" : "🖼 Fond"; $("gmode").setAttribute("aria-pressed", gmode === "sub"); toast(gmode === "sub" ? "Glissez pour déplacer, pincez pour agrandir/réduire. Double-tap : recentrer." : "Pincez pour zoomer le décor, glissez de côté pour changer de décor.", 3500); };
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const pts = new Map(); let sw = null, pinch = null, drag = null;
const dist = () => { const [a, b] = [...pts.values()]; return Math.hypot(a.x - b.x, a.y - b.y); };
const mid = () => { const [a, b] = [...pts.values()]; return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }; };
canvas.onpointerdown = (e) => {
  if (editing) setEditing(false); // toucher l'image termine le mode édition des décors
  canvas.setPointerCapture(e.pointerId); pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (pts.size === 1) { sw = { x: e.clientX, y: e.clientY, t: performance.now(), multi: false }; drag = { x: e.clientX, y: e.clientY, sx: S.sx, sy: S.sy }; }
  else if (pts.size === 2) { if (sw) sw.multi = true; const m = mid(); pinch = { d: dist(), z: S.zoom, cz: S.cz, m, m0: m, sx: S.sx, sy: S.sy }; }
};
canvas.onpointermove = (e) => {
  if (!pts.has(e.pointerId)) return; pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (pts.size === 1 && gmode === "sub" && drag) {
    S.sx = clamp(drag.sx + (e.clientX - drag.x) / w, -1, 1); S.sy = clamp(drag.sy + (e.clientY - drag.y) / h, -1, 1);
  } else if (pts.size === 2 && pinch) {
    const m = mid();
    if (gmode === "sub") {
      S.cz = clamp(pinch.cz * dist() / pinch.d, .3, 3); $("cz").value = S.cz;
      S.sx = clamp(pinch.sx + (m.x - pinch.m0.x) / w, -1, 1); S.sy = clamp(pinch.sy + (m.y - pinch.m0.y) / h, -1, 1);
    } else {
      S.zoom = clamp(pinch.z * dist() / pinch.d, 1, 4);
      S.px = clamp(S.px - (m.x - pinch.m.x) / w * 2, -1, 1); S.py = clamp(S.py - (m.y - pinch.m.y) / h * 2, -1, 1); pinch.m = m;
      $("zoom").value = S.zoom; $("px").value = S.px; $("py").value = S.py;
    }
  }
};
const endPtr = (e) => {
  if (!pts.has(e.pointerId)) return; const last = pts.get(e.pointerId); pts.delete(e.pointerId);
  if (pts.size < 2) pinch = null;
  if (pts.size === 1) { const [p] = [...pts.values()]; drag = { x: p.x, y: p.y, sx: S.sx, sy: S.sy }; } // reprise du glissement avec le doigt restant
  if (sw && !sw.multi && pts.size === 0) {
    const dx = last.x - sw.x, dy = last.y - sw.y, dt = performance.now() - sw.t;
    if (gmode === "bg" && Math.abs(dx) > 50 && Math.abs(dx) > 1.5 * Math.abs(dy) && dt < 700) setBg(bi + (dx < 0 ? 1 : -1));
    else if (Math.abs(dx) < 10 && Math.abs(dy) < 10) {
      const now = performance.now();
      if (gmode === "sub" && now - lastTap < 350) { clearTimeout(tapT); applyLens(lens); lastTap = 0; }
      else { lastTap = now; clearTimeout(tapT); tapT = setTimeout(() => openP(null), gmode === "sub" ? 360 : 0); }
    }
  }
  if (pts.size === 0) { sw = null; drag = null; }
};
canvas.onpointerup = endPtr; canvas.onpointercancel = endPtr;

/* ---------- Contours et réglages ---------- */
document.querySelectorAll('[data-e]').forEach((b) => (b.onclick = () => { const [lo, hi] = b.dataset.e.split(',').map(Number); S.lo = lo; S.hi = hi; $('lo').value = lo; $('hi').value = hi; toast('Contours : ' + b.textContent, 1500); }));

/* Looks : un seul toucher règle contour, anti-halo, lumière, ombre et stabilité. */
const LOOKS = { nat: { dsp: .5, wrap: .2, shd: .12, stab: .6, lo: .4, hi: .62 }, stu: { dsp: .6, wrap: .3, shd: .25, stab: .6, lo: .35, hi: .65 }, net: { dsp: .8, wrap: 0, shd: 0, stab: .5, lo: .5, hi: .7 } };
document.querySelectorAll("[data-look]").forEach((b) => (b.onclick = () => {
  Object.entries(LOOKS[b.dataset.look]).forEach(([k, v]) => { S[k] = v; $(k).value = v; });
  document.querySelectorAll("[data-look]").forEach((x) => x.classList.toggle("on", x === b)); toast("Look : " + b.firstChild.textContent, 1500);
}));
$("go").addEventListener("click", () => setTimeout(() => { try { if (!localStorage.gsHint) { localStorage.gsHint = 1; const t = $("toast"); t.classList.add("ok"); toast("Glissez pour vous placer · pincez pour agrandir · double-tap pour recentrer", 6000); setTimeout(() => t.classList.remove("ok"), 6200); } } catch { /* stockage indisponible */ } }, 1800));
// Diagnostic en lecture seule (tests, et « IA » touché pour l'afficher) : état du décor, du modèle et de la synchro.
window.gsDebug = { get renders() { return renderCount; }, get pending() { return pendingModel; }, get deferred() { return deferredModel; }, get recording() { return !!rec; }, get lens() { return lens; }, get bg() { return bgCur?.id; }, get model() { return curModel; }, get sync() { return !!(segWorker && sync); }, get inferMs() { return inferMs; },
  get cam() { return camInfo; }, get maskRect() { return sentRect; },
  get maskQ() { return maskQ; }, get engine() { return nativeOn ? "native" : "web"; },
  get light() { return { subjLum, bgLum, target: lightTarget(), lightG, expo: expo?.v ?? null }; },
  get vad() { return !!vad?.speaking; }, get tpPos() { return tpPos; }, get mic() { return micStream?.getAudioTracks()[0]?.label; } };
try { S.autoLight = localStorage.getItem("gs.autoLight") !== "0"; } catch {}
$("autoLight").checked = S.autoLight;
$("autoLight").onchange = (e) => {
  S.autoLight = e.target.checked; try { localStorage.setItem("gs.autoLight", S.autoLight ? "1" : "0"); } catch {}
  if (!S.autoLight && expo) { expo.v = 0; expo.tr.applyConstraints({ advanced: [{ exposureCompensation: 0 }] }).catch(() => {}); }
};
$("appVer").textContent = `Green Studio ${APP_VERSION} · moteur ${ENGINE === "native" ? "natif" : "web"}`;
/* ---------- Sauvegarde / restauration des réglages (pas les vidéos ni les décors) ---------- */
const cfgKey = (k) => (k.startsWith("gs.") || k === "gsHint") && !/^gs\.(log|qe\.|th\.|coach|asrHost|bgOrder|bgHidden|bank)/.test(k);
$("cfgSave").onclick = async () => {
  const data = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (cfgKey(k)) data[k] = localStorage.getItem(k); }
  const txt = JSON.stringify({ app: "green-studio", version: APP_VERSION, date: new Date().toISOString(), data }, null, 1), name = `green-studio-reglages-${new Date().toISOString().slice(0, 10)}.json`;
  try {
    if (NATIVE) await (await nativeP).shareText(txt, name, "Réglages Green Studio");
    else { const u = URL.createObjectURL(new Blob([txt], { type: "application/json" })), a = document.createElement("a"); a.href = u; a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(u), 30000); }
  } catch (e) { toast("Sauvegarde impossible : " + (e?.message ?? e), 5000); }
};
$("cfgLoad").onclick = () => $("cfgFile").click();
$("cfgFile").onchange = async (e) => {
  const f = e.target.files?.[0]; e.target.value = ""; if (!f) return;
  try { const j = JSON.parse(await f.text()); if (j?.app !== "green-studio" || typeof j.data !== "object") throw new Error("ce n’est pas une sauvegarde Green Studio");
    const keys = Object.keys(j.data).filter(cfgKey); if (!confirm(`Restaurer ${keys.length} réglage(s) du ${String(j.date).slice(0, 10)} ? Les réglages actuels seront remplacés.`)) return;
    for (const k of keys) localStorage.setItem(k, String(j.data[k])); toast("Réglages restaurés.", 1500); setTimeout(() => location.reload(), 1200);
  } catch (err) { toast("Restauration impossible : " + (err?.message ?? err), 5000); }
};
$("logShare").onclick = async () => {
  const txt = logReport(), name = `green-studio-journal-${new Date().toISOString().slice(0, 16).replace(/[:T]/g, "-")}.txt`;
  try {
    if (NATIVE) await (await nativeP).shareText(txt, name);
    else { const u = URL.createObjectURL(new Blob([txt], { type: "text/plain" })), a = document.createElement("a"); a.href = u; a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(u), 30000); }
  } catch (e) { try { await navigator.clipboard.writeText(txt); toast("Journal copié dans le presse-papiers.", 3000); } catch { toast("Partage impossible : " + (e?.message ?? e), 5000); } }
};
$("logClear").onclick = () => { try { localStorage.removeItem(LOG_KEY); } catch {} logEvent("info", "journal effacé"); toast("Journal effacé.", 2000); };
if (NATIVE) nativeP.then(async (n) => { try { const c = await n.Studio.lastCrash(); if (c?.text) { logEvent("plantage", c.text); toast("L’app s’est fermée lors de la dernière utilisation : le journal en garde la trace (Réglages › Assistance).", 7000); } } catch {} });
$("engSel").value = ENGINE;
if (nativeFailed && NATIVE) setTimeout(() => toast("Moteur natif indisponible (" + nativeFailed + ") : moteur web utilisé.", 7000), 1500);
$("engSel").onchange = (e) => { try { localStorage.setItem("gs.engine", e.target.value); } catch {} toast("Changement de moteur : redémarrage…", 2000); setTimeout(() => location.reload(), 600); };
try { S.fine = localStorage.getItem("gs.fine") !== "0"; } catch {}
/* ---------- Vrai fond vert ---------- */
let KT = { u: .5, v: .5, ru: .5, rv: .5, raw: 0, hits: 0, on: false, kind: null, push() { return false; } };
import("/src/core/chroma.ts").then((m) => { const t = new m.KeyTracker(); KT = t; }).catch(() => {});
let keyToast = false;
function keySeen(k) { const was = KT.on; KT.push(k); if (KT.on && !was && S.key === "auto" && !keyToast) { keyToast = true; toast(`Fond ${KT.kind === "blue" ? "bleu" : "vert"} détecté : incrustation studio activée`, 3000); logEvent("info", "fond " + KT.kind + " détecté"); } }
const keyOn = () => S.key === "on" ? KT.raw > 0 : S.key === "auto" && KT.on;
try { S.key = localStorage.getItem("gs.key") || "auto"; S.ktol = +(localStorage.getItem("gs.ktol") || .5); } catch {}
$("keySel").value = S.key; $("ktol").value = S.ktol;
$("keySel").onchange = (e) => { S.key = e.target.value; try { localStorage.setItem("gs.key", S.key); } catch {} };
$("ktol").oninput = (e) => { S.ktol = +e.target.value; try { localStorage.setItem("gs.ktol", String(S.ktol)); } catch {} };
window.gsKey = { get on() { return keyOn(); }, get kt() { return KT; } };
$("fine").checked = S.fine;
$("fine").onchange = (e) => { S.fine = e.target.checked; try { localStorage.setItem("gs.fine", S.fine ? "1" : "0"); } catch {} };
$("qSel").value = quality;
$("qSel").onchange = (e) => { quality = e.target.value; try { localStorage.setItem("gs.q", quality); } catch {} demoted = false;
  setModel(quality === "fast" ? "fast" : "hq"); toast(quality === "fast" ? "Détourage Rapide." : "Détourage Précis : chargement du modèle…", 2500); };
$('advBtn').onclick = () => $('panel').classList.toggle('adv');
$('ai').onclick = () => ($('perf').hidden = !$('perf').hidden);

/* Accueil de première ouverture (ignoré par les tests automatisés) */
(() => {
  const o = $("onb"), pg = $("onbPages"), dots = [...$("onbDots").children], next = $("onbNext");
  let seen = true; try { seen = !!localStorage.getItem("gs.onb") || navigator.webdriver; } catch { /* */ }
  if (seen) return; o.hidden = false;
  let cur = 0, tgt = -1; const idx = () => (tgt >= 0 ? tgt : cur);
  const upd = () => { cur = Math.round(pg.scrollLeft / Math.max(1, pg.clientWidth)); if (cur === tgt) tgt = -1; const i = idx(); dots.forEach((d, k) => d.classList.toggle("on", k === i)); next.textContent = i >= dots.length - 1 ? "C’est parti" : "Suivant"; };
  const done = () => { try { localStorage.setItem("gs.onb", "1"); } catch { /* */ } o.hidden = true; };
  pg.addEventListener("scroll", upd, { passive: true });
  next.onclick = () => { const i = idx(); if (i >= dots.length - 1) done(); else { tgt = i + 1; pg.scrollTo({ left: tgt * pg.clientWidth, behavior: "smooth" }); upd(); } };
  $("onbSkip").onclick = done;
})();

/* ---------- Check studio : lumière, bruit de fond, cadrage (avant de filmer) ---------- */
const rmsHist = [];
let recPeak = 0;
function coachRms(r) { if (!$("recChip").hidden && r > recPeak) recPeak = r; if (vad?.speaking) return; rmsHist.push(r); if (rmsHist.length > 240) rmsHist.shift(); }
async function runCheck(manual) {
  const C = await import("/src/core/coach.ts");
  if (manual) { $("checkList").innerHTML = "<li><span>⏳</span><span>Restez face à la caméra, sans parler…</span></li>"; $("check").hidden = false; }
  rmsHist.length = 0; await new Promise((r) => setTimeout(r, 3000));
  if (!manual && (!(inferMs > 0) || suspended || !$("recChip").hidden)) return; // détourage pas prêt, montage ouvert ou déjà en train de filmer
  const ns = nativeStats, nat = nativeOn && ns;
  const head = nat ? (ns.hx >= 0 ? { x: ns.hx, y: ns.hy, s: ns.hs } : null) : performance.now() - PAR.last < 3000 ? PAR.h : null;
  const sides = nat ? (ns.sl >= 0 ? { l: ns.sl, r: ns.sr, t: ns.st, b: ns.sb } : null) : bgSides, onKey = nat ? !!ns.key : keyOn();
  const input = { subj: nat ? (ns.subj >= 0 ? ns.subj : null) : subjLum, bg: nat ? (ns.bg >= 0 ? ns.bg : null) : bgLum, head, floorDb: C.noiseFloorDb(rmsHist), screen: onKey && sides ? sides : null };
  const items = C.studioCheck(input); window.gsCheckLast = { input, age: performance.now() - PAR.last, n: rmsHist.length };
  const bad = items.filter((x) => !x.ok); logEvent("info", "check studio : " + (bad.map((x) => x.id).join(",") || "ok"));
  if (!manual && !bad.length) return;
  $("checkList").innerHTML = items.map((x) => `<li><span class="${x.ok ? "ok" : "ko"}">${x.ok ? "✓" : "⚠"}</span><span>${x.label}</span>${x.tip ? `<small>${x.tip}</small>` : ""}</li>`).join("");
  $("check").hidden = false; if (bad.length) buzz(15);
}
$("go").addEventListener("click", () => { try { if (navigator.webdriver || sessionStorage.getItem("gs.checked")) return; sessionStorage.setItem("gs.checked", "1"); } catch { return; } setTimeout(() => runCheck(false), 5000); });
$("checkOk").onclick = () => ($("check").hidden = true);
$("checkRun").onclick = () => { openP(null); runCheck(true); };
window.gsCheck = runCheck;
