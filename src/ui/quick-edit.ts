/** Quick Edit : montage par le texte. Lecteur qui saute les coupes, forme d'onde + timeline, transcription cliquable,
 *  suggestions (répétitions, hésitations, silences…), annuler/rétablir, export. Tout reste sur l'appareil. */
import { EditSession, wordsToRange, sourceToEdited, editedDuration, EPS, type Range, type Word } from "../core/timeline.ts";
import { bestTakes, type TakeResult } from "../core/takes.ts";
import { clipsOf, snapSplit, hitAt, trimEdge, wavePeaks } from "../core/derush.ts";
import { compose, drawTitle, activeAt, activeMarks, drawMark, sfxFromWords, SFX, type Mark, clipTime, zoomRect, zoomEase, pathDuration, ANIMS, drawSafeZones, drawProgress, drawLabel, setCharColors, type OverlayAnim, type Overlay, type OverlayMode, type Title, type Freeze, type ZoomTarget } from "../core/overlay.ts";

import { mediaPut, mediaGet } from "./mediastore.ts";
import { editGet, editPut } from "./editstore.ts";
import { takeReport } from "../core/coach.ts";
import { applyDictionary, findPhrase, type DictEntry } from "../core/dictionary.ts";
import { TICS, RHYTHM, type Rhythm, type SnapMode, snapToQuiet, refineCuts, withBounds, tightenWords, dropCrumbs, cleanTranscript, analyze, analyzeAudio, type Suggestion, type IssueType } from "../core/speech-analysis.ts";
import { peaks as computePeaks, loudnessGain, speechBounds } from "../core/audio.ts";
import { buildCaptions, drawCaption, lineAt, CAPTION_DEFAULT, PRESETS, type CapLine, type CaptionStyle, type CaptionPreset } from "../core/captions.ts";
import { probe, extractAudio, exportEdited, webCodecsAvailable, extractClip, LOOKS, type Transition, type Aspect, type Look } from "../core/media.ts";
import { hookCheck, staticGaps, keptSentences, autoDress } from "../core/viral.ts";
import { StudioVoice, loadDenoiser } from "../core/voice.ts";
import { exportRealtime } from "../core/export.ts";

const LABEL: Record<IssueType, string> = { retake: "Reprise (« je reprends »)", filler_word: "Tic de langage", repetition: "Répétition", stutter: "Bégaiement", false_start: "Faux départ", hesitation: "Hésitation", long_silence: "Silence long", untranscribed: "Bégaiement / son non transcrit", breath: "Respiration" };
const SAFE = 0.7;
const fmt = (t: number) => { t = Math.max(0, t); const m = Math.floor(t / 60), s = Math.floor(t % 60); return `${m}:${String(s).padStart(2, "0")}`; };
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

const CSS = `
.qe{position:fixed;inset:0;z-index:60;background:#000;color:var(--fg);display:flex;flex-direction:column;padding:env(safe-area-inset-top,0) 0 env(safe-area-inset-bottom,0);font-family:var(--font)}
.qe header{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;height:50px;padding:0 16px}
.qe header h2{margin:0;font-size:17px;font-weight:650}
.qe header [data-a=close]{justify-self:start;color:var(--accent);font-size:17px}
.qe header [data-a=export]{justify-self:end;color:var(--accent);font-size:17px;font-weight:650}
.qe .ib{display:inline-flex;align-items:center;justify-content:center;gap:6px;height:34px;padding:0 14px;border-radius:17px;background:var(--fill);font-size:14px;font-weight:600;white-space:nowrap;transition:transform .12s}
.qe .ib:active{transform:scale(.95)}
.qe .ib:disabled{opacity:.3}
.qe .go{background:var(--accent);color:#000}
.qe .round{width:44px;height:44px;padding:0;border-radius:50%;font-size:17px}
.qe .icon{width:40px;padding:0;background:none;font-size:20px}
.qe .vw{position:relative;background:#000;height:34vh;margin:0 12px;border-radius:16px;overflow:hidden;flex:0 0 auto;transition:height .25s}
.qe.big .vw{height:19vh}
.qe .tl{position:relative;padding:8px 12px 0}
.qe .tlz{position:absolute;right:18px;top:12px;display:flex;gap:4px}
.qe .tlz button{width:26px;height:22px;border-radius:7px;background:rgba(40,40,44,.85);color:#fff;font-size:14px;line-height:1}
.qe .transport .row{padding:0;margin-left:6px;font-size:12px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1 1 auto;min-width:0}
.qe .tabs .grow{flex:0 0 34px;font-size:16px;transition:transform .25s}.qe.big .tabs .grow{transform:rotate(180deg)}
.qe .tbar{flex:0 0 auto;display:flex;gap:2px;overflow-x:auto;scrollbar-width:none;padding:6px 8px calc(6px + env(safe-area-inset-bottom,0px));border-top:1px solid rgba(255,255,255,.08);background:rgba(18,18,20,.96)}
.qe .tbar::-webkit-scrollbar{display:none}
.qe .tb{flex:0 0 auto;min-width:62px;padding:0 6px;height:54px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;border-radius:12px;color:#f2f2f7;font-size:11px;font-weight:600;position:relative}
.qe .tb .ic{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.qe .tb:active{background:rgba(255,255,255,.1)}.qe .tb:disabled{opacity:.35}.qe .tb[hidden]{display:none}
.qe .tb[data-a=del]:not(:disabled){color:#ff6961}.qe .tb[data-a=rest]{color:#64d2ff}.qe .tb[data-a=clean]{color:var(--accent)}
.qe .tb input{position:absolute;opacity:0;pointer-events:none}.qe label.tb:has(input:checked){color:var(--accent)}
.qe label.tb:has(input:checked)::after{content:"";position:absolute;bottom:3px;width:4px;height:4px;border-radius:2px;background:var(--accent)}
.qe video{position:absolute;inset:0;width:100%;height:100%;background:#000;object-fit:contain}.qe video.spare{visibility:hidden}
.qe .vwz{position:absolute;inset:0;transform-origin:0 0;touch-action:none}
.qe .vzr{position:absolute;top:8px;right:8px;z-index:3;padding:4px 10px;font-size:13px;background:rgba(0,0,0,.6)}
.qe .vw canvas.cc{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;border-radius:0;background:none}

.qe canvas.wave{width:100%;height:84px;display:block;border-radius:14px;background:#141416;touch-action:none}
.qe .dr{display:flex;align-items:center;gap:6px;padding:8px 0 0;overflow-x:auto;scrollbar-width:none}.qe .dr::-webkit-scrollbar{display:none}
.qe .dr .ib{flex:0 0 auto}.qe .dr .sp{flex:1}.qe .dr [data-a=del]:not(:disabled){color:#ff6961}
.qe .transport{display:flex;align-items:center;gap:8px;padding:8px 12px 0;min-width:0}
.qe .transport [data-r=time]{white-space:nowrap;font-variant-numeric:tabular-nums;font-size:15px;font-weight:600}
.qe .sp{flex:1}
.qe .tools{display:flex;gap:8px;overflow-x:auto;padding:10px 16px 2px;scrollbar-width:none}.qe .tools::-webkit-scrollbar{display:none}
.qe .tools label{display:inline-flex;align-items:center;gap:8px;height:34px;padding:0 6px 0 14px;border-radius:17px;background:var(--fill);font-size:14px;font-weight:600;white-space:nowrap}
.qe input[type=checkbox]{-webkit-appearance:none;appearance:none;position:relative;width:42px;height:26px;border-radius:13px;background:rgba(120,120,128,.32);margin:0;transition:background .2s;flex:none}
.qe input[type=checkbox]::after{content:"";position:absolute;top:2px;left:2px;width:22px;height:22px;border-radius:50%;background:#fff;transition:left .2s}
.qe input[type=checkbox]:checked{background:var(--accent)}.qe input[type=checkbox]:checked::after{left:18px}
.qe .row{display:flex;gap:6px;align-items:center;flex-wrap:wrap;padding:8px 16px 0;font-size:13px;color:var(--muted)}
.qe .tabs{display:flex;gap:2px;margin:10px 12px 0;padding:2px;border-radius:10px;background:var(--fill)}
.qe .tabs button{flex:1;height:32px;border-radius:8px;font-size:14px;font-weight:600;color:var(--fg)}
.qe .tabs button[aria-selected=true]{background:#636366;box-shadow:0 3px 8px rgba(0,0,0,.12)}
.qe .body{flex:1;min-height:0;overflow:auto;padding:12px 14px 24px;-webkit-overflow-scrolling:touch}
.qe .tx{font-size:18px;line-height:1.7;letter-spacing:-.01em}
.qe .tx span{border-radius:5px;padding:1px 2px;cursor:pointer;transition:background .15s}
.qe .tx span.cut{text-decoration:line-through;color:rgba(235,235,245,.3);background:rgba(255,69,58,.14)}
.qe .tx span.sug{box-shadow:inset 0 -2px 0 #ffd60a}
.qe .tx span.sel{background:var(--accent);color:#000}
.qe .tx span.cur{box-shadow:0 0 0 1.5px var(--accent)}
.qe .card{background:#1c1c1e;border-radius:14px;padding:16px;display:flex;flex-direction:column;gap:12px}
.qe .card b{font-size:17px;font-weight:650}
.qe .card p{margin:0;color:var(--muted);font-size:14px;line-height:1.4}
.qe .bar{height:4px;border-radius:2px;background:var(--fill);overflow:hidden}.qe .bar i{display:block;height:100%;background:var(--accent);width:0;transition:width .2s}
.qe .sg{display:flex;gap:10px;align-items:center;padding:10px 14px;background:#1c1c1e}
.qe .sg:first-of-type{border-radius:14px 14px 0 0}.qe .sg:last-of-type{border-radius:0 0 14px 14px}.qe .sg+.sg{border-top:.5px solid var(--line)}
.qe .sg .t{flex:1;min-width:0}.qe .sg .t b{font-size:12px;color:#ffd60a;font-weight:600}.qe .sg .t div{font-size:15px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:pointer;margin-top:2px}
.qe .sg.on .t b{color:var(--red)}.qe .sg.ign{opacity:.4}
.qe .selbar{position:absolute;left:12px;right:12px;bottom:calc(14px + env(safe-area-inset-bottom,0px));background:rgba(44,44,46,.92);backdrop-filter:blur(30px) saturate(1.6);border-radius:18px;padding:8px;display:flex;gap:6px;align-items:center;box-shadow:0 12px 40px rgba(0,0,0,.5);animation:qeUp .25s cubic-bezier(.2,.9,.3,1)}
@keyframes qeUp{from{transform:translateY(20px);opacity:0}}
.qe .selbar span{flex:1;font-size:13px;color:var(--muted);overflow:hidden;white-space:nowrap;text-overflow:ellipsis;padding-left:6px}
.qe .modal{position:absolute;inset:0;background:rgba(0,0,0,.55);backdrop-filter:blur(6px);display:flex;align-items:flex-end;justify-content:center;padding:12px 12px calc(12px + env(safe-area-inset-bottom,0px))}
.qe .modal .card{width:100%;max-width:440px;background:rgba(44,44,46,.96);border-radius:22px;animation:qeUp .3s cubic-bezier(.2,.9,.3,1)}
.qe .modal .row{padding:4px 0 0}.qe .modal .ib{height:46px;border-radius:12px;font-size:16px;flex:1}
.qe a.ib{text-decoration:none;text-align:center}
.qe select{-webkit-appearance:none;appearance:none;background:var(--fill);color:var(--fg);border:0;border-radius:10px;padding:8px 12px;font:inherit;font-size:15px}
.qe .opt{display:flex;align-items:center;gap:12px;font-size:15px}.qe .opt input[type=range]{flex:1;accent-color:var(--accent)}
.qe .chips{display:flex;gap:6px;flex-wrap:wrap}.qe .chips button[aria-pressed=true]{background:var(--accent);color:#000}

/* verre sombre (esprit iOS actuel) */
.qe header,.lib header{margin:6px 8px 8px;border-radius:22px;background:rgba(255,255,255,.08);-webkit-backdrop-filter:blur(26px) saturate(185%);backdrop-filter:blur(26px) saturate(185%);border:.5px solid rgba(255,255,255,.18);box-shadow:inset 0 1px 0 rgba(255,255,255,.28)}
.qe .ib,.lib .ib{background:rgba(255,255,255,.1);border:.5px solid rgba(255,255,255,.18);box-shadow:inset 0 1px 0 rgba(255,255,255,.22);-webkit-backdrop-filter:blur(20px);backdrop-filter:blur(20px)}
.qe .go,.lib .go{background:var(--accent);border-color:rgba(255,255,255,.3)}
.qe .tools label{background:rgba(255,255,255,.1);border:.5px solid rgba(255,255,255,.18);box-shadow:inset 0 1px 0 rgba(255,255,255,.22)}
.qe .tabs{background:rgba(255,255,255,.08);border:.5px solid rgba(255,255,255,.12);border-radius:16px;padding:3px}
.qe .tabs button{border-radius:13px;font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;padding:0 4px}.qe .tabs button[aria-selected=true]{background:rgba(255,255,255,.2);box-shadow:inset 0 1px 0 rgba(255,255,255,.25)}
.qe .card,.qe .sg,.lib li,.lib .empty{background:rgba(255,255,255,.07);border:.5px solid rgba(255,255,255,.1)}
.qe .card{border-radius:22px}
.qe .vw{border-radius:24px}.qe canvas.wave{border-radius:14px;background:rgba(255,255,255,.06)}
.qe .modal .card{background:rgba(28,28,32,.62);-webkit-backdrop-filter:blur(44px) saturate(190%);backdrop-filter:blur(44px) saturate(190%);border:.5px solid rgba(255,255,255,.2);border-radius:32px;box-shadow:inset 0 1px 0 rgba(255,255,255,.3),0 24px 60px rgba(0,0,0,.5)}
.qe .selbar{background:rgba(40,40,46,.55);-webkit-backdrop-filter:blur(30px) saturate(185%);backdrop-filter:blur(30px) saturate(185%);border:.5px solid rgba(255,255,255,.2);border-radius:26px;box-shadow:inset 0 1px 0 rgba(255,255,255,.28),0 14px 40px rgba(0,0,0,.5)}
/* outils d'habillage en tuiles, fenêtres plus nettes */
.qe .tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:0 0 12px}
.qe .tile{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;height:68px;border-radius:18px;background:rgba(255,255,255,.07);border:.5px solid rgba(255,255,255,.12);box-shadow:inset 0 1px 0 rgba(255,255,255,.14);font-size:11.5px;font-weight:600;color:rgba(235,235,245,.85);transition:transform .12s,background .2s}
.qe .tile span{font-size:22px;line-height:1}
.qe .ring{flex:0 0 52px;height:52px;border-radius:50%;display:grid;place-items:center;font-size:18px;font-weight:800;border:4px solid var(--c);color:var(--c)}.qe .tile:active{transform:scale(.94)}
.qe .tile[data-a=ins]{background:linear-gradient(160deg,rgba(48,209,88,.35),rgba(48,209,88,.12));border-color:rgba(48,209,88,.5);color:#fff}
.qe .tile.on{background:rgba(255,45,85,.25);border-color:rgba(255,45,85,.7);color:#fff}
.qe .modal .chips .ib{flex:0 1 auto;height:38px;border-radius:19px;font-size:14px;padding:0 16px}
.qe .opt.col{flex-direction:column;align-items:stretch;gap:8px}
.qe .modal .card>b{font-size:20px;letter-spacing:-.01em}
.qe .sg .chips.anim{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin-right:-6px;padding-bottom:2px}.qe .sg .chips.anim::-webkit-scrollbar{display:none}
.qe .sg .chips .ib{height:30px;font-size:13px;padding:0 11px}
.qe .tabs button{font-size:13.5px;letter-spacing:-.01em}
.qe .tbar .tb span{white-space:nowrap}
.qe .ib.big1{flex:1 1 100%;height:48px;font-size:16px;border-radius:24px}
.qe .ib.tt{flex:1;background:linear-gradient(90deg,#25f4ee33,#fe2c5533);border-color:rgba(254,44,85,.6);color:#fff;font-weight:700}
.qe .revbar{bottom:calc(84px + env(safe-area-inset-bottom,0px))}.qe .revbar .ib{height:34px;padding:0 11px;font-size:13px}
.qe .sg[data-o],.qe .sg[data-ti],.qe .sg[data-mk],.qe .sg[data-fz]{flex-wrap:wrap;justify-content:flex-end;row-gap:8px}
.qe .sg[data-o] .t,.qe .sg[data-ti] .t,.qe .sg[data-mk] .t,.qe .sg[data-fz] .t{flex:1 0 100%}
.qe .sg .t div.chips{white-space:normal;overflow:visible;font-size:inherit;cursor:default}.qe .sg .t div.chips.anim{white-space:nowrap;overflow-x:auto}
.lib ul{margin:0 12px}.lib li:first-child{border-radius:20px 20px 0 0}.lib li:last-child{border-radius:0 0 20px 20px}.lib li:only-child{border-radius:20px}
`;

interface Saved { marks?: Mark[]; freezes?: Freeze[]; hook?: Range | null; tight?: boolean; splits?: number[]; enWords?: Word[] | null; capLang?: "fr" | "en"; overlays?: Overlay[]; titles?: Title[]; v: 1; duration: number; words: Word[] | null; cuts: Range[]; ignored: string[]; peaks?: number[]; style?: CaptionStyle; norm?: boolean; q720?: boolean; voice?: boolean; zooms?: boolean }

export interface EditorOptions {
  file: Blob; key: string; name?: string; onClose?: () => void; toast?: (m: string, ms?: number) => void;
  /** App Android : enregistrer dans la Galerie / partager (sinon : lien de téléchargement et partage web). */
  save?: (b: Blob, name: string) => Promise<void>; share?: (b: Blob, name: string) => Promise<void>;
  /** Nettoyage en un geste : transcrire si besoin, puis supprimer tous les défauts détectés. */
  autoClean?: boolean;
  /** Express : transcription → nettoyage → export (réglages et modèle mémorisés) → Galerie, sans autre geste. */
  express?: boolean;
}
/** Seuil de confiance du nettoyage automatique (les suggestions plus incertaines restent proposées). */
const AUTO_MIN = 0.5;
/** Script du prompteur (s'il y en a un) : sert à « Meilleure prise ». */
const scriptText = () => { try { return (localStorage.getItem("gs.script") || "").trim(); } catch { return ""; } };
/** Modèle d'émission : réglages de montage réutilisables d'une vidéo à l'autre (style des sous-titres, zooms, voix, volume, bandeau d'ouverture). */
interface Template { id: string; name: string; rhythm?: Rhythm; lang?: "fr" | "en"; style: CaptionStyle; zooms: boolean; voice: boolean; norm: boolean; q720: boolean; intro?: { text: string; sub?: string } }
const loadTpls = (): Template[] => { try { return JSON.parse(localStorage.getItem("gs.tpl") || "[]"); } catch { return []; } };
const saveTpls = (l: Template[]) => { try { localStorage.setItem("gs.tpl", JSON.stringify(l)); } catch { /* */ } };
const autoTplId = () => { try { return localStorage.getItem("gs.tplAuto") || ""; } catch { return ""; } };
/** Tics de langage de l'utilisateur (modifiables dans Suggestions). */
const myTics = (): string[] => { try { const v = JSON.parse(localStorage.getItem("gs.tics") || "null"); return Array.isArray(v) ? v : TICS; } catch { return TICS; } };
const setTics = (l: string[]) => { try { localStorage.setItem("gs.tics", JSON.stringify(l)); } catch { /* */ } };
const myRhythm = (): Rhythm => { try { const v = localStorage.getItem("gs.rhythm") as Rhythm; return v && v in RHYTHM ? v : "punchy"; } catch { return "punchy"; } }; // Dynamique par défaut : le plus rythmé
/* Modèle de transcription préchargé dès la fin d'une prise : quand on ouvre le montage, il est déjà prêt (ou presque). */
let warm: Worker | null = null, warmT = 0;
const newAsrWorker = () => new Worker(new URL("../workers/transcribe.worker.ts", import.meta.url), { type: "module" });
export function prewarmASR() {
  clearTimeout(warmT); warmT = window.setTimeout(() => { warm?.terminate(); warm = null; }, 120000); // pas utilisé au bout de 2 min : mémoire rendue
  if (warm) return;
  // seulement si le modèle est déjà sur le téléphone : jamais de téléchargement de 250 Mo sans que vous l'ayez demandé
  caches.open("transformers-cache").then((c) => c.keys()).then((k) => {
    if (warm || !k.some((r) => /whisper-.*\.onnx/.test(r.url))) return;
    warm = newAsrWorker(); warm.postMessage({ type: "warm", model: "auto", language: "fr", host: asrHost() });
  }).catch(() => {});
}
const takeWarm = () => { const w = warm; warm = null; clearTimeout(warmT); return w; };
/** Banque d'images : une image (ou un extrait) par mot-clé, placée automatiquement quand le mot est dit. */
interface BankItem { id: string; key: string; kind: Overlay["kind"] }
const myBank = (): BankItem[] => { try { const v = JSON.parse(localStorage.getItem("gs.bank") || "[]"); return Array.isArray(v) ? v : []; } catch { return []; } };
const setBank = (l: BankItem[]) => { try { localStorage.setItem("gs.bank", JSON.stringify(l)); } catch { /* */ } };
/** Dictionnaire personnel (noms propres, titres…). */
const myDict = (): DictEntry[] => { try { const v = JSON.parse(localStorage.getItem("gs.dict") || "[]"); return Array.isArray(v) ? v : []; } catch { return []; } };
const setDict = (l: DictEntry[]) => { try { localStorage.setItem("gs.dict", JSON.stringify(l)); } catch { /* */ } };
const asrHost = () => { try { return localStorage.getItem("gs.asrHost") || ""; } catch { return ""; } };
const verbPref = () => { try { return localStorage.getItem("gs.verbatim") !== "0"; } catch { return true; } };
const autoPref = () => { try { return localStorage.getItem("gs.autoClean") !== "0"; } catch { return true; } };

export async function openEditor(o: EditorOptions) {
  if (!document.getElementById("qe-css")) { const st = document.createElement("style"); st.id = "qe-css"; st.textContent = CSS; document.head.appendChild(st); }
  const toast = o.toast ?? ((m: string) => console.log(m));
  const root = document.createElement("section"); root.className = "qe"; root.setAttribute("aria-label", "Montage");
  root.innerHTML = `
    <header><button data-a="close">Fermer</button><h2>Montage</h2><button data-a="export">Exporter</button></header>
    <div class="vw"><div class="vwz"><video playsinline preload="auto"></video><video class="spare" playsinline preload="auto" muted></video><canvas class="cc" aria-hidden="true"></canvas></div><button class="ib vzr" data-a="vzReset" hidden>🔍 1×</button></div>
    <div class="transport"><button class="ib round go" data-a="play" aria-label="Lecture">▶</button><span data-r="time">0:00</span><span class="row" data-r="status"></span><span class="sp"></span>
      <button class="ib icon" data-a="undo" aria-label="Annuler">↶</button><button class="ib icon" data-a="redo" aria-label="Rétablir">↷</button></div>
    <div class="tl"><canvas class="wave" aria-label="Timeline : glissez pour vous déplacer, pincez pour zoomer, touchez un clip pour le sélectionner"></canvas>
      <div class="tlz"><button data-a="zout" aria-label="Dézoomer">−</button><button data-a="zin" aria-label="Zoomer">＋</button><button data-a="fit" aria-label="Voir toute la vidéo">⤢</button></div></div>
    <div class="tabs" role="tablist"><button role="tab" data-tab="tx" aria-selected="true">Texte</button><button role="tab" data-tab="sg" aria-selected="false">Nettoyage</button><button role="tab" data-tab="cc" aria-selected="false">Sous-titres</button><button role="tab" data-tab="dress" aria-selected="false">Habillage</button><button class="grow" data-a="grow" aria-label="Agrandir la zone de travail">⌃</button></div>
    <input type="file" data-r="ovFile" accept="image/*,video/*" hidden><input type="file" data-r="withFile" accept="image/*" hidden><input type="file" data-r="moreFile" accept="image/*" multiple hidden><input type="file" data-r="bankFile" accept="image/*,video/*" hidden>
    <div class="body" data-r="body"></div>
    <nav class="tbar" aria-label="Outils">
      <button class="tb" data-a="split" ><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M8.6 7.6 20 18M8.6 16.4 20 6"/></svg><span>Scinder</span></button><button class="tb" data-a="del" disabled><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/></svg><span>Supprimer</span></button><button class="tb" data-a="rest" hidden><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12a8 8 0 1 0 2.4-5.7L4 8.6M4 3.5V8.6h5.1"/></svg><span>Restaurer</span></button><button class="tb" data-a="clean" ><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l1.8 4.6L18.5 9l-4.7 1.8L12 15.5l-1.8-4.7L5.5 9l4.7-1.4zM18.5 15l.9 2.1 2.1.9-2.1.9-.9 2.1-.9-2.1-2.1-.9 2.1-.9z"/></svg><span>Nettoyer</span></button><button class="tb" data-a="review" ><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 12h6M15 12h6M9 7v10M15 7v10"/><path d="m6 9-3 3 3 3M18 9l3 3-3 3"/></svg><span>Raccords</span></button><button class="tb" data-a="freezeAdd" ><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21M8.5 8v5M12.5 8v5"/></svg><span>Pause + zoom</span></button>
      <button class="tb" data-a="annot" ><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20 17 7M11 7h6v6"/><ellipse cx="9" cy="16" rx="5" ry="3.5" transform="rotate(-15 9 16)" opacity=".6"/></svg><span>Annoter</span></button><button class="tb" data-a="sfx" ><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="m12 2 2 5 5-2-2 5 5 2-5 2 2 5-5-2-2 5-2-5-5 2 2-5-5-2 5-2-2-5 5 2z"/></svg><span>Onomatopée</span></button><button class="tb" data-a="ins" ><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="9" cy="10" r="2"/><path d="m21 16-5-5-9 9"/></svg><span>Insérer</span></button><button class="tb" data-a="title" ><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="14" width="18" height="6" rx="2"/><path d="M6 4h12M12 4v7"/></svg><span>Bandeau</span></button><button class="tb" data-a="voiceAB" ><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg><span>Voix studio</span></button><button class="tb" data-a="pub" ><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20h4L19 9l-4-4L4 16zM13.5 6.5l4 4"/></svg><span>Publication</span></button><button class="tb" data-a="trim" ><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4v16M20 4v16M8 12h8M10 9l-2 3 2 3M14 9l2 3-2 3"/></svg><span>Bords muets</span></button>
      <label class="tb"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9V3h6M21 9V3h-6M3 15v6h6M21 15v6h-6"/><circle cx="12" cy="12" r="2.5"/></svg><span>Zooms</span><input type="checkbox" data-a="zooms"></label>
      <label class="tb"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5l7 7-7 7M13 5l7 7-7 7"/></svg><span>Sauter coupes</span><input type="checkbox" data-a="pv" checked></label>
    </nav>`;
  document.body.appendChild(root);
  try { if (localStorage.getItem("gs.qeBig") === "1") root.classList.add("big"); } catch { /* */ }
  const q = <T extends Element = HTMLElement>(sel: string) => root.querySelector(sel) as unknown as T;
  // Deux lecteurs : l'un joue, l'autre attend déjà calé sur la suite après la prochaine coupe → raccord instantané, sans pause.
  let [video, spare] = Array.from(root.querySelectorAll("video")) as HTMLVideoElement[];
  const cv = q<HTMLCanvasElement>("canvas.wave"), ccv = q<HTMLCanvasElement>("canvas.cc"), body = q("[data-r=body]");
  const url = URL.createObjectURL(o.file); video.src = url; spare.src = url;

  /* ---------- État ---------- */
  const storeKey = "gs.qe." + o.key;
  const saved = await editGet<Saved>(storeKey);
  let duration = saved?.duration ?? 0;
  try { duration = (await probe(o.file)).duration || duration; } catch { /* repli : métadonnées du lecteur */ }
  if (!duration || !isFinite(duration)) { await new Promise((r) => (video.onloadedmetadata = r)); duration = isFinite(video.duration) ? video.duration : 0; }
  const session = new EditSession(duration, saved?.cuts ?? []);
  let words: Word[] | null = saved?.words ? cleanTranscript(saved.words) : null, sugs: Suggestion[] = words ? analyze(words, { tics: myTics(), longSilence: RHYTHM[myRhythm()].longSilence, keepPause: RHYTHM[myRhythm()].keepPause }) : [];
  /** Suggestions du texte + du son (bégaiements et hésitations que Whisper n'a pas écrits). */
  const suggest = (w: Word[]) => { const R = RHYTHM[myRhythm()]; const t = analyze(w, { tics: myTics(), longSilence: R.longSilence, keepPause: R.keepPause }); const l = pcm ? [...t, ...analyzeAudio(w, pcm, 16000, t)].sort((a, b) => a.range.start - b.range.start) : t;
    for (const s of l) if (aiYes.has(s.id)) s.confidence = Math.max(s.confidence, 0.72); return l; };
  const ignored = new Set(saved?.ignored ?? []);
  let pk: Float32Array | null = saved?.peaks ? Float32Array.from(saved.peaks, (x) => x / 255) : null;
  let pcm: Float32Array | null = null, audioErr = "";
  let style: CaptionStyle = { ...CAPTION_DEFAULT, ...(saved?.style ?? {}) }, norm = saved?.norm ?? true, q720 = saved?.q720 ?? false, voice = saved?.voice ?? true, zooms = saved?.zooms ?? true, /* zooms actifs par défaut : montage dynamique */ lines: CapLine[] = [];
  (root.querySelector("[data-a=zooms]") as HTMLInputElement).checked = zooms;
  let overlays: Overlay[] = saved?.overlays ?? [], titles: Title[] = (saved?.titles ?? []).filter((x: any) => x.kind !== "bubble" && x.kind !== "card" && x.kind !== "quiz");
  let splits: number[] = saved?.splits ?? [], tight = saved?.tight ?? false; // tight : débuts de mots déjà recalés sur le son
  let marks: Mark[] = saved?.marks ?? []; // annotations (flèches, cercles) et onomatopées
  let freezes: Freeze[] = saved?.freezes ?? [], fz: { f: Freeze; t0: number } | null = null, lastT = 0; // arrêts sur image ; celui en cours de lecture
  let hook: Range | null = saved?.hook ?? null; // accroche : passage rejoué en ouverture de la vidéo exportée
  const aiYes = new Set<string>(); // faux départs confirmés par l'IA du téléphone
  let enWords: Word[] | null = saved?.enWords ?? null, capLang: "fr" | "en" = saved?.capLang ?? "fr";
  function applyTpl(tp: Template) {
    style = { ...CAPTION_DEFAULT, ...tp.style }; capLang = tp.lang ?? "fr"; if (tp.rhythm) try { localStorage.setItem("gs.rhythm", tp.rhythm); } catch { /* */ } zooms = tp.zooms; voice = tp.voice; norm = tp.norm; q720 = tp.q720;
    (root.querySelector("[data-a=zooms]") as HTMLInputElement).checked = zooms;
    if (tp.intro?.text && !titles.some((x) => x.id.startsWith("intro"))) titles.push({ id: "intro" + Date.now().toString(36), text: tp.intro.text, sub: tp.intro.sub, start: Math.min(0.3, duration / 4), end: Math.min(duration, 4.3) });
  }
  if (!saved) { const tp = loadTpls().find((x) => x.id === autoTplId()); if (tp) applyTpl(tp); }
  const LOOKS_UI: [Look, string][] = [["none", "Naturel"], ["cine", "Ciné"], ["comics", "Comics"], ["noir", "Noir & blanc"]];
  let look = ((): Look => { try { return (localStorage.getItem("gs.look") as Look) || "none"; } catch { return "none"; } })();
  let sfxOn = (() => { try { return localStorage.getItem("gs.sfx") !== "0"; } catch { return true; } })();
  let prog = (() => { try { return localStorage.getItem("gs.prog") !== "0"; } catch { return true; } })();
  let safeOn = (() => { try { return localStorage.getItem("gs.safe") === "1"; } catch { return false; } })();
  const ovSrc = new Map<string, { blob: Blob; img?: ImageBitmap; vid?: HTMLVideoElement }>();
  async function loadOverlay(id: string, kind: Overlay["kind"], blob?: Blob | null) {
    blob ??= await mediaGet(id); if (!blob) return;
    const e: { blob: Blob; img?: ImageBitmap; vid?: HTMLVideoElement } = { blob };
    if (kind === "image") e.img = await createImageBitmap(blob).catch(() => undefined);
    else { const v = document.createElement("video"); v.muted = true; v.playsInline = true; v.preload = "auto"; v.src = URL.createObjectURL(blob); e.vid = v; }
    ovSrc.set(id, e);
  }
  /* Planche présentée pendant le tournage : les gestes (zoom sur une case, retour, case suivante) deviennent des étapes d'incrustation. */
  let presAdded = 0;
  if (!saved) try {
    const pd = JSON.parse(localStorage.getItem("gs.pres.pending") ?? "null") as import("./presenter.ts").PresData | null;
    if (pd && Date.now() - pd.at < 30 * 60e3) {
      localStorage.removeItem("gs.pres.pending");
      const { presToOverlays } = await import("./presenter.ts");
      presToOverlays(pd, duration).forEach((st, i) => { presAdded++; overlays.push({ id: "pr" + Date.now().toString(36) + i, src: st.src, kind: "image", start: st.start, end: st.end, mode: "pip", zmove: true, zfrom: st.zfrom, zoom: st.zoom, seq: st.seq }); });
      overlays.sort((a, b) => a.start - b.start);
    }
  } catch { /* données illisibles : ignorées */ }
  { const need = new Map<string, Overlay["kind"]>(); for (const ov of overlays) { need.set(ov.src ?? ov.id, ov.kind); if (ov.with) need.set(ov.with, "image"); for (const k of ov.more ?? []) need.set(k, "image"); }
    need.forEach((k, id) => loadOverlay(id, k).catch(() => {})); }
  let tab: "tx" | "sg" | "cc" | "dress" = "tx", sel: { anchor: number; a: number; b: number } | null = null, inPt: number | null = null, stopAt: number | null = null;
  let worker: Worker | null = null, raf = 0, closed = false, curWord = -1, follow = true;
  const ctl = new AbortController();

  let saveWarned = false;
  const save = () => {
    const s: Saved = { v: 1, marks, freezes, hook, tight, splits, enWords, capLang, duration, words, cuts: session.cuts, ignored: [...ignored], style, norm, q720, voice, zooms, overlays, titles, peaks: pk ? Array.from(pk, (x) => Math.round(x * 255)) : undefined };
    editPut(storeKey, s).then((ok) => { // localStorage plein : IndexedDB ; sinon on prévient (une fois) au lieu de perdre le montage en silence
      if (ok) saveWarned = false; else if (!saveWarned) { saveWarned = true; toast("⚠ Montage non sauvegardé : stockage plein. Exportez-le, ou supprimez d’anciennes prises.", 8000); }
    });
  };
  const covered = (r: Range) => session.cuts.some((c) => c.start <= r.start + 0.02 && c.end >= r.end - 0.02);
  const inCut = (t: number) => session.cuts.find((c) => t >= c.start - EPS && t < c.end - 0.01);

  /* ---------- Audio : forme d'onde + PCM pour la transcription (lecture par morceaux, pas de chargement complet) ---------- */
  const audioP = extractAudio(o.file, 16000, (p) => { if (!pk) setStatus(`Analyse audio… ${Math.round(p * 100)} %`); }, ctl.signal)
    .then((a) => { pcm = a.pcm; if (words && !tight) { words = tightenWords(words, a.pcm, 16000); tight = true; save(); } if (words) sugs = suggest(words); if (!pk) { pk = computePeaks(a.pcm, 1200); let m = 0; for (const v of pk) m = Math.max(m, v); if (m > 0) for (let i = 0; i < pk.length; i++) pk[i] /= m; save(); } refresh(); })
    .catch((e) => { if (e?.name !== "AbortError") { audioErr = e?.message ?? String(e); refresh(); } });

  /* ---------- Rendu ---------- */
  const setStatus = (m: string) => { q("[data-r=status]").textContent = m; };
  function refresh() {
    if (closed) return;
    (q("[data-a=undo]") as HTMLButtonElement).disabled = !session.canUndo;
    (q("[data-a=redo]") as HTMLButtonElement).disabled = !session.canRedo;
    const ed = session.editedDuration, removed = duration - ed;
    setStatus(`Montage ${fmt(ed)} / ${fmt(duration)} · ${session.cuts.length} coupe(s)${removed > 0.5 ? ` · −${Math.round(removed)} s` : ""}${hook ? " · accroche en ouverture" : ""}${freezes.length ? ` · ${freezes.length} arrêt(s) sur image` : ""}`);
    const open = sugs.filter((s) => !ignored.has(s.id) && !covered(s.range)).length;
    q("[data-tab=sg]").textContent = `Nettoyage${sugs.length ? ` (${open})` : ""}`;
    root.querySelectorAll<HTMLElement>("[data-tab]").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.tab === tab)));
    { const cw = capLang === "en" && enWords ? enWords : words; lines = cw ? buildCaptions(cw, session.cuts, { strong: myDict().map((d) => d.to) }) : []; }
    if (tab === "tx") renderText(); else if (tab === "sg") renderSugs(); else if (tab === "dress") renderDress(); else renderCC();
    renderSel();
  }

  function dictCard() {
    const l = myDict();
    return `<details class="card" data-dict style="margin-top:12px"><summary><b>Mes mots</b> (${l.length})</summary>
      <p>Noms propres et titres que la transcription écorche : corrigés automatiquement à chaque vidéo, sous-titres compris. Corriger un mot avec ✎ propose de l’ajouter.</p>
      <div class="chips">${l.map((d, i) => `<button class="ib" data-a="dictDel" data-v="${i}">${esc(d.from)} → ${esc(d.to)} ✕</button>`).join("")}<button class="ib go" data-a="dictAdd">＋ Ajouter</button></div></details>`;
  }
  /** Applique le dictionnaire au texte courant et rafraîchit. */
  function redict(open = true) { if (words) { words = applyDictionary(words, myDict()); sugs = suggest(words); } sel = null; save(); body.innerHTML = ""; refresh(); if (open) body.querySelector<HTMLDetailsElement>("[data-dict]")?.setAttribute("open", ""); }
  function renderText() {
    if (!words) {
      const can = !audioErr;
      body.innerHTML = `<div class="card"><b>Transcription sur l’appareil</b>
        <p>Whisper tourne dans le téléphone : rien n’est envoyé en ligne. Premier usage : téléchargement du modèle (~80 à 300 Mo selon le choix), ensuite hors ligne.</p>
        ${audioErr ? `<p class="error">${esc(audioErr)}</p>` : ""}
        <label class="row" style="padding:0">Qualité <select data-a="model"><option value="auto">Auto (la plus précise possible)</option><option value="small">Très précise (~250 Mo)</option><option value="base">Précise (~80 Mo)</option><option value="tiny">Rapide (~40 Mo)</option></select></label>
        <label class="row" style="padding:0;justify-content:space-between">Supprimer automatiquement les défauts<input type="checkbox" data-a="autoPref" ${autoPref() ? "checked" : ""}></label>
        <label class="row" style="padding:0;justify-content:space-between">Mot pour mot (écrit les « euh », répétitions et faux départs)<input type="checkbox" data-a="verbPref" ${verbPref() ? "checked" : ""}></label>
        <button class="ib go" data-a="transcribe" ${can ? "" : "disabled"}>Transcrire</button>
        <div class="bar" hidden><i></i></div><p data-r="tp"></p>
        <p>Sans transcription, vous pouvez couper avec ⟦ Début / Couper ⟧ sur la timeline.</p></div>`;
      return;
    }
    if (!body.querySelector(".tx")) {
      body.scrollTop = 0; body.innerHTML = `<div class="tx">${words.map((w, i) => `<span data-i="${i}">${esc(w.text)}</span>`).join(" ")}</div>
        <p style="color:var(--muted);font-size:12px;margin-top:18px">Touchez un mot pour vous y placer, touchez-en un autre pour étendre la sélection. <button class="ib" data-a="retx">Retranscrire</button></p>` + dictCard();
      curWord = -1;
    }
    const inSug = new Set<number>();
    for (const s of sugs) if (!ignored.has(s.id) && !covered(s.range) && s.type !== "long_silence") for (let i = s.firstWord; i <= s.lastWord; i++) inSug.add(i);
    const spans = body.querySelectorAll<HTMLElement>(".tx span");
    spans.forEach((el, i) => {
      const w = words![i], mid = (w.start + w.end) / 2;
      el.classList.toggle("cut", !!inCut(mid)); el.classList.toggle("sug", inSug.has(i)); el.classList.toggle("sel", !!sel && i >= sel.a && i <= sel.b);
    });
  }

  /** Bilan de la prise (coach) + comparaison avec la moyenne des prises précédentes. */
  function coachCard() {
    if (!words || words.length < 8) return "";
    const r = takeReport(words, sugs, duration, session.cuts);
    let hist: { k: string; score: number; wpm: number; tpm: number }[] = []; try { hist = JSON.parse(localStorage.getItem("gs.coach") || "[]"); } catch { /* */ }
    const prev = hist.filter((h) => h.k !== storeKey).slice(-10);
    hist = [...hist.filter((h) => h.k !== storeKey), { k: storeKey, score: r.score, wpm: r.wpm, tpm: r.ticsPerMin }].slice(-40);
    try { localStorage.setItem("gs.coach", JSON.stringify(hist)); } catch { /* */ }
    const avg = prev.length ? Math.round(prev.reduce((a, h) => a + h.score, 0) / prev.length) : null;
    const cmp = avg == null ? "" : r.score > avg + 2 ? ` · <span style="color:var(--accent)">▲ ${r.score - avg} vs vos ${prev.length} dernières prises</span>` : r.score < avg - 2 ? ` · <span style="color:#ffd60a">▼ ${avg - r.score} vs vos ${prev.length} dernières prises</span>` : " · comme d’habitude";
    const col = r.score >= 80 ? "var(--accent)" : r.score >= 60 ? "#ffd60a" : "#ff6961";
    return `<div class="card" data-coach style="margin-bottom:10px"><div style="display:flex;align-items:center;gap:14px">
      <div style="flex:0 0 58px;height:58px;border-radius:29px;border:4px solid ${col};display:grid;place-items:center;font-size:20px;font-weight:800">${r.score}</div>
      <div><b>Bilan de la prise</b><p style="margin:2px 0 0">${r.wpm ? r.wpm + " mots/min · " : ""}${r.tics} tic(s) · ${r.silences} silence(s)${r.removed > 0.5 ? ` · −${Math.round(r.removed)} s` : ""}${cmp}</p></div></div>
      <ul style="margin:8px 0 0;padding-left:18px">${r.tips.map((t) => `<li>${esc(t)}</li>`).join("")}</ul></div>`;
  }
  /** Relance l'analyse avec la nouvelle liste de tics, en gardant le panneau ouvert. */
  function retic() { if (words) sugs = suggest(words); body.innerHTML = ""; refresh(); body.querySelector<HTMLDetailsElement>("[data-tics]")?.setAttribute("open", ""); }
  function rhythmCard() {
    const r = myRhythm();
    return `<div class="card" style="margin-bottom:10px;gap:8px"><b>Rythme</b><div class="chips">${(Object.keys(RHYTHM) as Rhythm[]).map((k) => `<button class="ib" data-a="rhythm" data-v="${k}" aria-pressed="${k === r}">${RHYTHM[k].label}</button>`).join("")}</div>
      <p>${r === "punchy" ? "Coupes serrées façon TikTok : silences de plus de 0,3 s retirés, 0,1 s de respiration gardée ; hésitations, répétitions et faux départs coupés au plus près du son." : r === "calm" ? "Pauses respectées : seuls les silences de plus de 1,2 s sont raccourcis." : "Silences de plus de 0,7 s raccourcis à 0,3 s."}</p></div>`;
  }
  function ticsCard() {
    const l = myTics();
    return `<details class="card" data-tics style="margin-bottom:10px"><summary><b>Mes tics de langage</b> (${l.length})</summary>
      <p>Retirés quand ils sont isolés par une pause (« du coup, … »). Touchez-en un pour l’enlever de la liste.</p>
      <div class="chips">${l.map((t) => `<button class="ib" data-a="ticDel" data-v="${esc(t)}">${esc(t)} ✕</button>`).join("")}<button class="ib go" data-a="ticAdd">＋ Ajouter</button></div></details>`;
  }
  /** Accroche (2 premières secondes) : note, problèmes, phrases plus fortes à mettre en ouverture. */
  function hookCard() {
    if (!words) return "";
    const h = hookCheck(words, session.cuts, duration), col = h.score >= 80 ? "#30d158" : h.score >= 55 ? "#ffd60a" : "#ff453a";
    return `<div class="card" data-hookc style="margin-bottom:10px"><div style="display:flex;align-items:center;gap:12px"><div class="ring" style="--c:${col}">${h.score}</div><div><b>Accroche (2 premières secondes)</b><p>${h.issues.length ? "TikTok décide en 1 à 2 s si on reste." : "Démarrage direct et intrigant. 🔥"}</p></div></div>
      ${h.issues.map((x) => `<p>• ${esc(x)}</p>`).join("")}
      <div class="chips">${h.lead > 0.5 ? `<button class="ib go" data-a="leadCut">✂ Couper le blanc du début</button>` : ""}<button class="ib" data-a="hookText">🅰 Texte d’accroche géant</button><button class="ib" data-a="loopEnd">🔁 Fin en boucle</button></div>
      ${h.candidates.length ? `<p style="margin-top:4px">Phrases plus fortes pour ouvrir (rejouées au début) :</p>` + h.candidates.map((c) => `<div class="sg"><div class="t"><div style="white-space:normal">« ${esc(c)} »</div></div><button class="ib" data-a="hookUse" data-v="${esc(c)}">🎣 Ouvrir</button></div>`).join("") : ""}</div>`;
  }
  function renderSugs() {
    if (!words) { body.innerHTML = `<div class="card"><p>Les suggestions apparaissent après la transcription (onglet Texte).</p></div>`; return; }
    if (!sugs.length) { body.innerHTML = hookCard() + xpCard() + coachCard() + rhythmCard() + ticsCard() + `<div class="card"><p>Aucune répétition, hésitation ni silence long détecté. 👌</p>${scriptText() ? `<button class="ib" data-a="take">🎬 Meilleure prise</button>` : ""}</div>`; return; }
    const open = sugs.filter((s) => !ignored.has(s.id) && !covered(s.range));
    const all = open.filter((s) => s.confidence >= AUTO_MIN).length, sil = open.filter((s) => s.type === "long_silence").length;
    const take = takeInfo ? `<div class="card" style="margin-bottom:10px"><b>Meilleure prise</b><p>${esc(takeSummary())}</p>${takeInfo.missing.length ? `<p>Non dit : ${takeInfo.missing.map((m) => "« " + esc(m) + " »").join(", ")}</p>` : ""}</div>` : "";
    // l'action principale d'abord (un geste), les réglages et bilans ensuite
    body.innerHTML = `<div class="row" style="padding:0 0 10px"><button class="ib go big1" data-a="clean" ${all ? "" : "disabled"}>✨ Nettoyer tout · ${all} défaut${all > 1 ? "s" : ""}</button>${scriptText() ? `<button class="ib" data-a="take">🎬 Meilleure prise</button>` : ""}
      <button class="ib" data-a="sil" ${sil ? "" : "disabled"}>Silences seulement (${sil})</button><button class="ib" data-a="review">↔ Vérifier les raccords</button></div>` + hookCard() + xpCard() + coachCard() + take + rhythmCard() + ticsCard() +
      sugs.map((s) => { const on = covered(s.range), ign = ignored.has(s.id);
        return `<div class="sg ${on ? "on" : ""} ${ign ? "ign" : ""}" data-s="${esc(s.id)}"><div class="t"><b>${LABEL[s.type]} · ${Math.round(s.confidence * 100)} %${on ? " · coupé" : ""}</b>
          <div data-a="hear" title="Écouter">▶ ${esc(s.excerpt)}</div></div>
          <button class="ib" data-a="${on ? "keep" : "cut"}">${on ? "↺ Garder" : "✂ Couper"}</button>
          <button class="ib" data-a="ign" aria-label="${ign ? "Rétablir la suggestion" : "Ignorer"}">${ign ? "↩" : "✕"}</button></div>`; }).join("");
  }

  const MODES: [OverlayMode, string][] = [["full", "Plein écran"], ["pip", "Incrustation"], ["me", "Moi en petit"], ["compare", "Avant / Après"], ["page", "Planche"]];
  function bankCard() {
    const l = myBank();
    return `<details class="card" data-bank style="margin-top:10px" ${l.length ? "open" : ""}><summary><b>Banque d’images</b> (${l.length})</summary>
      <p>Associez une image à un mot (« Iron Man », « Batman »…) : elle s’affiche toute seule quand vous le dites. L’Express les place aussi.</p>
      <div class="chips">${l.map((b) => `<button class="ib" data-a="bankDel" data-v="${b.id}">${esc(b.key)} ✕</button>`).join("")}<button class="ib go" data-a="bankAdd">＋ Ajouter</button>${l.length ? `<button class="ib" data-a="bankAuto">✨ Placer dans cette vidéo</button>` : ""}</div></details>`;
  }
  /** Instants (temps source) où quelque chose change à l'écran. */
  function visualChanges(): number[] {
    const c: number[] = session.cuts.map((x) => x.end);
    if (zooms) c.push(...zoomTimes());
    for (const o of overlays) c.push(o.start, o.end); for (const t of titles) c.push(t.start, t.end); for (const m of marks) c.push(m.start); for (const f of freezes) c.push(f.at);
    return c;
  }
  const gaps = () => staticGaps(visualChanges(), duration, session.cuts, 3.5);
  /** Habillage repéré dans ce que vous dites, pas encore placé. */
  const spoken = () => (words ? autoDress(words, session.cuts).filter((d) => !titles.some((x) => x.id === d.id || (x.kind === d.kind && Math.abs(x.start - d.start) < 1.5))) : []);
  function placeSpoken(): number { const l = spoken(); for (const d of l) titles.push({ ...d, end: Math.min(duration, d.end) }); if (l.length) titles.sort((a, b) => a.start - b.start); return l.length; }
  function spokenCard() {
    const l = spoken(); if (!l.length) return "";
    const name = (d: Title) => d.kind === "rank" ? `🏆 N°${d.sub} ${d.text}` : d.kind === "number" ? `🔢 ${d.sub}` : d.kind === "spoiler" ? `⚠️ Spoiler ${d.text}` : d.kind === "multiverse" ? `🪐 ${d.sub}` : d.kind === "term" ? `💡 ${d.text}` : d.kind === "tag" ? `${d.sub === "Univers" ? "🌍" : d.sub === "Source" ? "📚" : "📅"} ${d.text}` : `🗓 ${(d.sub ?? "").split(";").length} dates`;
    return `<div class="card" data-spoken style="margin-bottom:10px"><b>✨ Repéré dans ce que vous dites</b><p>${l.map((d) => esc(name(d)) + " · " + fmt(d.start)).join("<br>")}</p><div class="chips"><button class="ib go" data-a="spokenAll">Tout placer (${l.length})</button></div></div>`;
  }
  function paceCard() {
    const g = gaps(); if (!duration) return "";
    return `<div class="card" style="margin-bottom:10px"><b>${g.length ? `⚠ ${g.length} passage${g.length > 1 ? "s" : ""} sans changement à l’écran` : "✓ Rythme visuel : ça bouge toutes les 3 s"}</b>
      ${g.length ? `<p>Plus de 3,5 s sans rien de nouveau : on décroche. Touchez un passage (en rouge sur la timeline), puis ajoutez une image, un zoom ou une onomatopée.</p><div class="chips">${g.slice(0, 8).map((r) => `<button class="ib" data-a="gapGo" data-v="${r.start}">${fmt(r.start)}</button>`).join("")}</div>` : ""}</div>`;
  }
  function renderDress() {
    const ovRows = overlays.map((ov) => `<div class="sg" data-o="${ov.id}"><div class="t"><b style="color:#64d2ff">${ov.kind === "image" ? "Image" : "Extrait vidéo"} · ${fmt(ov.start)} → ${fmt(ov.end)}</b>
        <div class="chips" style="margin-top:6px">${MODES.map(([m, l]) => `<button class="ib" data-a="omode" data-v="${m}" aria-pressed="${ov.mode === m}">${l}</button>`).join("")}</div>
        <div class="chips" style="margin-top:6px">${ov.kind === "video" ? `<button class="ib" data-a="ofreeze" aria-pressed="${ov.freeze != null}">${ov.freeze != null ? `⏸ Figé à ${ov.freeze.toFixed(1).replace(".", ",")} s` : "⏸ Figer ici"}</button>` : ""}${ov.kind === "image" && !ov.zmove ? `<button class="ib" data-a="ocut">✂ Découper en cases</button>` : ""}<button class="ib" data-a="olabel" aria-pressed="${!!ov.label}">🏷 ${ov.label ? esc(ov.label) : "Nom"}</button><button class="ib" data-a="ozoom" aria-pressed="${!!(ov.zoom || ov.path)}">🔍 ${ov.path ? `Parcours ${ov.path.length} cases` : ov.zoom ? `Zoom ${ov.zoom.z.toFixed(1).replace(".", ",")}×` : "Zoomer / cases"}</button></div>
        ${ov.mode === "page" ? `<div class="chips" style="margin-top:6px"><button class="ib ${ov.more?.length ? "" : "go"}" data-a="omore">🖼 ${ov.more?.length ? `Planche : ${ov.more.length + 1} cases — changer` : "Ajouter les autres cases (2 à 4 images)"}</button></div>` : ov.mode === "compare" ? `<div class="chips" style="margin-top:6px"><button class="ib ${ov.with ? "" : "go"}" data-a="owith">🖼 ${ov.with ? "Changer l’image « après »" : "Choisir l’image « après »"}</button><button class="ib" data-a="olabels">🏷 ${esc((ov.labels ?? ["Avant", "Après"]).join(" / "))}</button></div>`
        : `<div class="chips anim" style="margin-top:6px">${ANIMS.map(([k, l]) => `<button class="ib" data-a="oanim" data-v="${k}" aria-pressed="${(ov.anim ?? "none") === k}">${l}</button>`).join("")}</div>`}</div>
        <button class="ib" data-a="ominus" aria-label="Plus court">−</button><button class="ib" data-a="oplus" aria-label="Plus long">+</button><button class="ib" data-a="ohere">Ici</button><button class="ib" data-a="odel" aria-label="Supprimer">✕</button></div>`).join("")
      + marks.map((m) => `<div class="sg" data-mk="${m.id}"><div class="t"><b style="color:#ffd60a">${m.type === "arrow" ? "➜ Flèche" : m.type === "circle" ? "◯ Cercle" : m.type === "spot" ? "🔦 Projecteur" : "💥 " + esc(m.text ?? "")} · ${fmt(m.start)} → ${fmt(m.end)}</b></div>
        <button class="ib" data-a="mminus" aria-label="Plus court">−</button><button class="ib" data-a="mplus" aria-label="Plus long">+</button><button class="ib" data-a="mhere">Ici</button><button class="ib" data-a="mdel" aria-label="Supprimer">✕</button></div>`).join("")
      + freezes.map((f) => `<div class="sg" data-fz="${f.id}"><div class="t"><b style="color:#ff9f0a">⏸ Arrêt sur image · ${fmt(f.at)} · ${f.dur.toFixed(1).replace(".", ",")} s</b>
        <div class="chips" style="margin-top:6px"><button class="ib" data-a="fzoom" aria-pressed="${!!f.zoom}">🔍 ${f.zoom ? `Zoom ${f.zoom.z.toFixed(1).replace(".", ",")}×` : "Zoomer"}</button><button class="ib" data-a="fplay">▶ Voir</button></div></div>
        <button class="ib" data-a="fminus" aria-label="Plus court">−</button><button class="ib" data-a="fplus" aria-label="Plus long">+</button><button class="ib" data-a="fhere">Ici</button><button class="ib" data-a="fdel" aria-label="Supprimer">✕</button></div>`).join("");
    const tiRows = titles.map((ti) => `<div class="sg" data-ti="${ti.id}"><div class="t"><b style="color:#bf5af2">${ti.kind === "chapter" ? "📖 Chapitre" : ti.kind === "timeline" ? "🗓 Frise" : ti.kind === "hook" ? "🅰 Accroche" : ti.kind === "question" ? "👇 Question" : ti.kind === "rank" ? "🏆 Classement #" + esc(ti.sub ?? "") : ti.kind === "power" ? "⚡ Puissance" : ti.kind === "multiverse" ? "🪐 Multivers" : ti.kind === "number" ? "🔢 Chiffre clé" : ti.kind === "spoiler" ? "⚠️ Spoiler" : ti.kind === "series" ? "📚 Série" : ti.kind === "graph" ? "🔗 Relations" : ti.kind === "branch" ? "🔀 Divergence" : ti.kind === "recap" ? "✅ À retenir" : ti.kind === "term" ? "💡 Concept" : ti.kind === "tag" ? "📅 Repère · " + esc(ti.sub ?? "") : "Bandeau"} · ${fmt(ti.start)} → ${fmt(ti.end)}</b>
        <input data-a="ttext" value="${esc(ti.text)}" placeholder="Titre" style="width:100%;margin-top:6px;background:rgba(255,255,255,.08);border:0;border-radius:10px;padding:8px;color:#fff;font:inherit">
        <input data-a="tsub" value="${esc(ti.sub ?? "")}" placeholder="${ti.kind === "power" ? "Thor 30 ; Phénix 55 ; Galactus 78" : ti.kind === "multiverse" ? "Terre-616 ; Terre-1610 ; Terre-65" : ti.kind === "number" ? "13,8 milliards d’années" : ti.kind === "spoiler" ? "" : ti.kind === "series" ? "2/3" : ti.kind === "graph" ? "Phénix → Jean Grey → Dark Phoenix" : ti.kind === "branch" ? "Point de divergence ; branche A ; branche B" : ti.kind === "recap" ? "Élément ; élément ; élément" : ti.kind === "term" ? "Libellé (Concept, Artefact, Dimension…)" : ti.kind === "tag" ? "Libellé (Époque, Univers…)" : ti.kind === "rank" ? "Numéro" : ti.kind === "timeline" ? "1962 Création ; 1984 Secret Wars ; …" : "Sous-titre (facultatif)"}" style="width:100%;margin-top:4px;background:rgba(255,255,255,.06);border:0;border-radius:10px;padding:8px;color:#fff;font:inherit;font-size:14px"></div>
        <button class="ib" data-a="tminus" aria-label="Plus court">−</button><button class="ib" data-a="tplus" aria-label="Plus long">+</button><button class="ib" data-a="there">Ici</button><button class="ib" data-a="tdel" aria-label="Supprimer">✕</button></div>`).join("");
    body.innerHTML = spokenCard() + paceCard() + `<div class="tiles">${([["ins", "🖼", "Image"], ["title", "🅣", "Bandeau"], ["chapter", "📖", "Chapitre"], ["timeline", "🗓", "Frise"], ["hookText", "🅰", "Accroche"], ["rank", "🏆", "Classement"], ["term", "💡", "Concept"], ["tag", "📅", "Repère"], ["graph", "🔗", "Relations"], ["branch", "🔀", "Divergence"], ["power", "⚡", "Puissance"], ["multiverse", "🪐", "Multivers"], ["number", "🔢", "Chiffre clé"], ["spoiler", "⚠️", "Spoiler"], ["series", "📚", "Série"], ["recap", "✅", "À retenir"], ["question", "👇", "Question fin"], ["annot", "✏️", "Annoter"], ["sfx", "💥", "Onomatopée"], ["freezeAdd", "🔍", "Pause zoom"], ["safe", "📱", "Zones TikTok"]] as const).map(([a, i, l]) => `<button class="tile${a === "safe" && safeOn ? " on" : ""}" data-a="${a}"><span>${i}</span>${l}</button>`).join("")}</div><div class="row" style="padding:0 0 10px">${words && sfxFromWords(words, (x) => !!inCut(x)).filter((m) => !marks.some((k) => Math.abs(k.start - m.start) < 0.5)).length ? `<button class="ib go" data-a="sfxAuto">💥 Placer les onomatopées dites (${sfxFromWords(words, (x) => !!inCut(x)).filter((m) => !marks.some((k) => Math.abs(k.start - m.start) < 0.5)).length})</button>` : ""}</div>
      ${ovRows || tiRows || marks.length ? ovRows + tiRows : `<div class="card"><b>Habillez votre vidéo</b><p>Insérez une case de comic, une couverture ou un extrait : il s’affiche par-dessus la vidéo au moment choisi (tête de lecture, ou les mots sélectionnés dans Texte), en plein écran, en incrustation, ou avec vous en petit dans un coin, et animez-la (glissé, pop, zoom…). « Zones TikTok » montre ce que l’appli TikTok recouvre.</p></div>`}` + bankCard();
  }
  /**
   * Cadrage du zoom : l'image (vidéo figée, extrait ou image) s'affiche ; on touche le détail à agrandir, on pince ou on glisse
   * le curseur pour le niveau. Le rectangle montre exactement ce qui sera visible. undefined = annulé, null = sans zoom.
   */
  function zoomPick(src: CanvasImageSource, sw: number, sh: number, aspect: number, cur?: ZoomTarget | null, multi = false, curPath: ZoomTarget[] = []): Promise<ZoomTarget | ZoomTarget[] | null | undefined> {
    return new Promise((res) => {
      const m = document.createElement("div"); m.className = "modal";
      m.innerHTML = `<div class="card" style="gap:10px"><b>Zoom sur un détail</b><p>Touchez le détail à agrandir · pincez ou réglez le niveau.</p>
        <canvas data-z style="width:100%;height:46vh;border-radius:12px;background:#000;touch-action:none"></canvas>
        <label class="opt">Zoom <input type="range" data-zl min="1.2" max="4" step="0.1" value="${cur?.z ?? 2}" style="flex:1"> <b data-zv></b></label>
        ${multi ? `<div class="row" style="padding:0"><button class="ib" data-zx="add">＋ Case suivante</button><span data-zn style="color:var(--muted);font-size:13px"></span></div>` : ""}
        <div class="row" style="padding:0"><button class="ib go" data-zx="ok">Valider</button><button class="ib" data-zx="none">Sans zoom</button><button class="ib" data-zx="no">Annuler</button></div></div>`;
      root.appendChild(m);
      const cv2 = m.querySelector<HTMLCanvasElement>("[data-z]")!, sl = m.querySelector<HTMLInputElement>("[data-zl]")!, zv = m.querySelector<HTMLElement>("[data-zv]")!;
      const path: ZoomTarget[] = curPath.slice(0, -1); let zt: ZoomTarget = curPath.length ? { ...curPath[curPath.length - 1] } : { z: cur?.z ?? 2, x: cur?.x ?? 0.5, y: cur?.y ?? 0.4 };
      const geo = () => { const dpr = devicePixelRatio || 1, W = cv2.clientWidth * dpr, H = cv2.clientHeight * dpr, k = Math.min(W / sw, H / sh); return { dpr, W, H, k, ox: (W - sw * k) / 2, oy: (H - sh * k) / 2 }; };
      const paint = () => {
        const { dpr, W, H, k, ox, oy } = geo(); if (cv2.width !== Math.round(W)) { cv2.width = Math.round(W); cv2.height = Math.round(H); }
        const g = cv2.getContext("2d")!; g.clearRect(0, 0, W, H); g.drawImage(src, ox, oy, sw * k, sh * k);
        const r = zoomRect(sw, sh, aspect * 1000, 1000, zt, 1), rx = ox + r.sx * k, ry = oy + r.sy * k, rw = r.sw * k, rh = r.sh * k;
        g.fillStyle = "rgba(0,0,0,.55)"; g.fillRect(ox, oy, sw * k, ry - oy); g.fillRect(ox, ry + rh, sw * k, oy + sh * k - ry - rh); g.fillRect(ox, ry, rx - ox, rh); g.fillRect(rx + rw, ry, ox + sw * k - rx - rw, rh);
        g.strokeStyle = "#fff"; g.lineWidth = 2 * dpr; g.strokeRect(rx, ry, rw, rh);
        g.fillStyle = "#ff9f0a"; g.beginPath(); g.arc(ox + zt.x * sw * k, oy + zt.y * sh * k, 6 * dpr, 0, 7); g.fill();
        g.font = `800 ${13 * dpr}px system-ui`; g.textAlign = "center"; g.textBaseline = "middle";
        path.forEach((p2, i) => { const r2 = zoomRect(sw, sh, aspect * 1000, 1000, p2, 1); g.strokeStyle = "rgba(255,159,10,.8)"; g.lineWidth = 1.5 * dpr; g.strokeRect(ox + r2.sx * k, oy + r2.sy * k, r2.sw * k, r2.sh * k);
          g.fillStyle = "#ff9f0a"; g.beginPath(); g.arc(ox + p2.x * sw * k, oy + p2.y * sh * k, 10 * dpr, 0, 7); g.fill(); g.fillStyle = "#000"; g.fillText(String(i + 1), ox + p2.x * sw * k, oy + p2.y * sh * k); });
        zv.textContent = zt.z.toFixed(1).replace(".", ",") + "×";
        const zn = m.querySelector<HTMLElement>("[data-zn]"); if (zn) zn.textContent = path.length ? `Case ${path.length + 1} · ${path.length} déjà placée(s)` : "Touchez la 1re case, puis « ＋ Case suivante »";
      };
      const pts = new Map<number, { x: number; y: number }>(); let pinch: { d: number; z: number } | null = null;
      const at = (e: PointerEvent) => { const b = cv2.getBoundingClientRect(), { dpr, k, ox, oy } = geo();
        zt = { ...zt, x: Math.min(1, Math.max(0, ((e.clientX - b.left) * dpr - ox) / (sw * k))), y: Math.min(1, Math.max(0, ((e.clientY - b.top) * dpr - oy) / (sh * k))) }; };
      const dist = () => { const [a, b] = [...pts.values()]; return Math.hypot(a.x - b.x, a.y - b.y) || 1; };
      cv2.onpointerdown = (e) => { cv2.setPointerCapture(e.pointerId); pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (pts.size === 2) pinch = { d: dist(), z: zt.z }; else { at(e); paint(); } };
      cv2.onpointermove = (e) => { if (!pts.has(e.pointerId)) return; pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
        if (pinch && pts.size === 2) { zt = { ...zt, z: Math.min(4, Math.max(1.2, pinch.z * dist() / pinch.d)) }; sl.value = String(zt.z); } else if (!pinch) at(e); paint(); };
      cv2.onpointerup = cv2.onpointercancel = (e) => { pts.delete(e.pointerId); if (pts.size < 2) pinch = null; };
      sl.oninput = () => { zt = { ...zt, z: +sl.value }; paint(); };
      m.querySelectorAll<HTMLElement>("[data-zx]").forEach((b) => (b.onclick = () => {
        if (b.dataset.zx === "add") { path.push({ ...zt }); paint(); return; }
        m.remove(); res(b.dataset.zx === "ok" ? (path.length ? [...path, zt] : zt) : b.dataset.zx === "none" ? null : undefined); }));
      requestAnimationFrame(paint);
    });
  }
  /**
   * Annoter l'image à la tête de lecture : flèche ou cercle (glisser du doigt), ou onomatopée (toucher pour la placer).
   * Renvoie la marque (coordonnées 0–1 de l'image) ou null si annulé.
   */
  function markPick(mode: "draw" | "sfx"): Promise<Mark | null> {
    return new Promise((res) => {
      const vw0 = video.videoWidth, vh0 = video.videoHeight, at = video.currentTime;
      const m0 = document.createElement("div"); m0.className = "modal";
      const COLORS = ["#ffd60a", "#e8202a", "#ffffff", "#30d158", "#64d2ff"];
      m0.innerHTML = `<div class="card" style="gap:10px"><b>${mode === "sfx" ? "Onomatopée" : "Annoter"}</b><p>${mode === "sfx" ? "Choisissez le mot, puis touchez l'image pour le placer." : "Glissez du doigt sur l'image : une flèche du départ vers le détail, ou un cercle autour."}</p>
        <div class="chips">${mode === "sfx" ? SFX.map((x, i) => `<button class="ib" data-mt="${esc(x)}" aria-pressed="${i === 0}">${esc(x)}</button>`).join("") + `<button class="ib" data-mt="+">＋ Autre…</button>`
          : `<button class="ib" data-mk2="arrow" aria-pressed="true">➜ Flèche</button><button class="ib" data-mk2="circle" aria-pressed="false">◯ Cercle</button><button class="ib" data-mk2="spot" aria-pressed="false">🔦 Projecteur</button>`}</div>
        <div class="chips">${COLORS.map((c, i) => `<button class="ib" data-mc="${c}" aria-pressed="${i === 0}" style="width:34px;padding:0;background:${c}"></button>`).join("")}</div>
        <canvas data-mz style="width:100%;height:44vh;border-radius:12px;background:#000;touch-action:none"></canvas>
        ${mode === "sfx" ? `<label class="opt">Taille <input type="range" data-ms min="0.1" max="0.3" step="0.01" value="0.16" style="flex:1"></label>` : ""}
        <div class="row" style="padding:0"><button class="ib go" data-mx="ok">Valider</button><button class="ib" data-mx="no">Annuler</button></div></div>`;
      root.appendChild(m0);
      const cv2 = m0.querySelector<HTMLCanvasElement>("[data-mz]")!;
      const mk: Mark = mode === "sfx" ? { id: "mk" + Date.now().toString(36), type: "sfx", start: at, end: Math.min(duration, at + 1.3), x1: 0.5, y1: 0.25, x2: 0.16, y2: 0, text: SFX[0], color: COLORS[0] }
        : { id: "mk" + Date.now().toString(36), type: "arrow", start: at, end: Math.min(duration, at + 2.5), x1: 0.3, y1: 0.7, x2: 0.55, y2: 0.45, color: COLORS[0] };
      let drawn = mode === "sfx";
      const geo = () => { const dpr = devicePixelRatio || 1, W = cv2.clientWidth * dpr, H = cv2.clientHeight * dpr, k = Math.min(W / vw0, H / vh0); return { dpr, W, H, k, ox: (W - vw0 * k) / 2, oy: (H - vh0 * k) / 2 }; };
      const paint = () => { const { W, H, k, ox, oy } = geo(); if (cv2.width !== Math.round(W)) { cv2.width = Math.round(W); cv2.height = Math.round(H); }
        const g = cv2.getContext("2d")!; g.clearRect(0, 0, W, H); g.drawImage(video, ox, oy, vw0 * k, vh0 * k);
        if (drawn) { g.save(); g.translate(ox, oy); drawMark(g, vw0 * k, vh0 * k, mk.start + 1, mk); g.restore(); } };
      const norm = (e: PointerEvent) => { const b = cv2.getBoundingClientRect(), { dpr, k, ox, oy } = geo(); return { x: Math.min(1, Math.max(0, ((e.clientX - b.left) * dpr - ox) / (vw0 * k))), y: Math.min(1, Math.max(0, ((e.clientY - b.top) * dpr - oy) / (vh0 * k))) }; };
      let down = false;
      cv2.onpointerdown = (e) => { cv2.setPointerCapture(e.pointerId); down = true; const p0 = norm(e);
        if (mode === "sfx") { mk.x1 = p0.x; mk.y1 = p0.y; } else { mk.x1 = mk.x2 = p0.x; mk.y1 = mk.y2 = p0.y; drawn = true; } paint(); };
      cv2.onpointermove = (e) => { if (!down) return; const p1 = norm(e); if (mode === "sfx") { mk.x1 = p1.x; mk.y1 = p1.y; } else { mk.x2 = p1.x; mk.y2 = p1.y; } paint(); };
      cv2.onpointerup = cv2.onpointercancel = () => { down = false; };
      m0.querySelector<HTMLInputElement>("[data-ms]")?.addEventListener("input", (e) => { mk.x2 = +(e.target as HTMLInputElement).value; paint(); });
      m0.addEventListener("click", (e) => {
        const t2 = e.target as HTMLElement, mt = t2.closest<HTMLElement>("[data-mt]"), mk2 = t2.closest<HTMLElement>("[data-mk2]"), mc = t2.closest<HTMLElement>("[data-mc]"), mx = t2.closest<HTMLElement>("[data-mx]");
        const press = (sel: string, el: HTMLElement) => m0.querySelectorAll<HTMLElement>(sel).forEach((b) => b.setAttribute("aria-pressed", String(b === el)));
        if (mt) { let v = mt.dataset.mt!; if (v === "+") { v = (prompt("Votre onomatopée (ex. « VLAN ! ») :", "") ?? "").trim().toUpperCase(); if (!v) return; } mk.text = v; press("[data-mt]", mt); paint(); }
        if (mk2) { mk.type = mk2.dataset.mk2 as Mark["type"]; press("[data-mk2]", mk2); paint(); }
        if (mc) { mk.color = mc.dataset.mc; press("[data-mc]", mc); paint(); }
        if (mx) { m0.remove(); res(mx.dataset.mx === "ok" && drawn && (mode === "sfx" || Math.hypot(mk.x2 - mk.x1, mk.y2 - mk.y1) > 0.02) ? mk : null); }
      });
      requestAnimationFrame(paint);
    });
  }
  /** Image d'un extrait à l'instant voulu (pour le cadrage du zoom). */
  async function overlayFrame(ov: Overlay): Promise<{ src: CanvasImageSource; w: number; h: number } | null> {
    const e = ovSrc.get(ov.src ?? ov.id); if (!e) return null;
    if (e.img) return { src: e.img, w: e.img.width, h: e.img.height };
    const v = e.vid!, want = ov.freeze ?? Math.min(Math.max(0, video.currentTime - ov.start), ov.end - ov.start);
    if (Math.abs(v.currentTime - want) > 0.02) await new Promise((r) => { v.onseeked = r; v.currentTime = want; setTimeout(r, 1500); });
    return { src: v, w: v.videoWidth, h: v.videoHeight };
  }
  /** Forme du cadre où l'extrait s'affiche (même géométrie que l'export). */
  const ovAspect = (ov: Overlay) => { const W = video.videoWidth || 9, H = video.videoHeight || 16; if (ov.mode !== "pip") return W / H; const w = W * 0.88; return w / Math.min(H * 0.42, w * 0.75); };
  /** Insère le fichier choisi : sur les mots sélectionnés, sinon à la tête de lecture (3,5 s pour une image). */
  async function insertMedia(f: File) {
    const kind: Overlay["kind"] = f.type.startsWith("video/") ? "video" : "image", id = "ov" + Date.now().toString(36);
    let start = video.currentTime, end = start + 3.5;
    if (sel && words) { start = words[sel.a].start; end = Math.max(words[sel.b].end, start + 1); sel = null; }
    if (kind === "video") { try { const d = (await probe(f)).duration; if (!sel) end = start + Math.min(Math.max(1, d), 8); } catch { /* */ } }
    end = Math.min(duration, end); if (end - start < 0.5) start = Math.max(0, end - 2);
    await mediaPut(id, f).catch(() => toast("Fichier gardé pour cette session seulement (stockage indisponible).", 4000));
    await loadOverlay(id, kind, f);
    overlays.push({ id, kind, start, end, mode: "full" }); overlays.sort((a, b) => a.start - b.start);
    tab = "dress"; body.innerHTML = ""; commit(); toast("Inséré. Choisissez son affichage dans Habillage.", 2500);
  }
  function addTitle(kind: Title["kind"] = "lower", text?: string) {
    const n = titles.filter((x) => x.kind === "chapter").length + 1;
    const ask = kind === "chapter" ? ["Chapitre — titre (ex. « Les origines de Venom »)", "Surtitre (ex. « Partie " + n + " »)", "Partie " + n]
      : kind === "hook" ? ["Texte d’accroche (affiché en géant au début, 6 mots max)", "", ""]
      : kind === "question" ? ["Question de fin (pour les commentaires)", "", ""]
      : kind === "rank" ? ["Classement — le nom (ex. « Venom »)", "Numéro (5, 4, 3…)", String(Math.max(1, 6 - titles.filter((x) => x.kind === "rank").length - 1))]
      : kind === "power" ? ["Échelle de puissance — question (ex. « Qui est le plus puissant ? »)", "Personnages du plus faible au plus fort, séparés par ; (chiffre sur 100 facultatif : « Thor 30 »)", "Thor 30 ; Phénix 55 ; Thanos 62 ; Galactus 78 ; Tribunal Vivant 97"]
      : kind === "multiverse" ? ["Carte du multivers — titre (ex. « Le multivers »)", "Univers séparés par ; (le premier = « vous êtes ici »)", universes()]
      : kind === "number" ? ["Chiffre clé — phrase d’introduction (ex. « Le Phénix existe depuis »)", "Le chiffre et son unité (ex. « 13,8 milliards d’années »)", ""]
      : kind === "spoiler" ? ["Alerte spoiler — œuvres concernées (ex. « Secret Wars (2015) · Endgame »)", "", ""]
      : kind === "series" ? ["Fin de série — nom de la saga (ex. « La saga du Phénix »)", "Partie actuelle / total (ex. « 2/3 »)", "1/3"]
      : kind === "graph" ? ["Schéma — petit titre (facultatif, ex. « La lignée du Phénix »)", "Les éléments, reliés par → (ex. « Phénix → Jean Grey → Dark Phoenix »)", "Phénix → Jean Grey → Dark Phoenix"]
      : kind === "branch" ? ["Divergence — titre (facultatif, ex. « Deux réalités »)", "Point de divergence ; branche A ; branche B", "La mort de Gwen ; Terre-616 ; Terre-65"]
      : kind === "recap" ? ["Titre (« À retenir »)", "Les éléments séparés par ; ", recapItems()]
      : kind === "term" ? ["Concept à mettre en avant (ex. « Force Phénix », « Multivers »)", "Libellé (Concept, Artefact, Dimension, Personnage…)", "Concept"]
      : kind === "tag" ? ["Repère (ex. « 1984 », « Terre-616 », « Âge d’or »)", "Libellé (Époque, Univers…)", "Époque"]
      : kind === "timeline" ? ["Frise — le titre (ex. « L’histoire de Venom »)", "Dates et événements séparés par ; ", "1984 Le costume noir ; 1988 Venom naît ; 2018 Le film"]
      : ["Bandeau — titre (ex. « Comics News »)", "Sous-titre (facultatif, ex. « Le nouveau Spider-Man »)", ""];
    const raw = text ?? prompt(ask[0], kind === "question" ? endQuestion() : kind === "recap" ? "À retenir" : ""); if (raw == null) return;
    const t = raw.trim(); if (!t && kind !== "graph" && kind !== "branch") return; // schéma et divergence : titre facultatif
    const sub = ask[1] ? prompt(ask[1], ask[2])?.trim() || undefined : undefined;
    const nRows = (sub ?? "").split(/[;\n]|→|->|=>|>/).filter((x) => x.trim()).length;
    let start = video.currentTime; const len = kind === "chapter" ? 2.6 : kind === "timeline" ? 2.5 + nRows * 1.2 : kind === "hook" ? 1.8 : kind === "question" ? 3.5 : kind === "rank" ? 2.5 : kind === "term" ? 2.4 : kind === "tag" ? 3 : kind === "power" ? 2.2 + nRows * 0.45 : kind === "multiverse" ? 4.5 : kind === "number" ? 3 : kind === "spoiler" ? 3 : kind === "series" ? 4 : kind === "graph" ? 1.2 + nRows * 1.1 : kind === "branch" ? 4.5 : kind === "recap" ? 2 + nRows * 0.6 : 4;
    if (kind === "hook" || kind === "spoiler") start = firstKept(); if (kind === "question" || kind === "series") start = Math.max(0, lastKept() - len);
    titles.push({ id: "ti" + Date.now().toString(36), text: t, sub, start, end: Math.min(duration, start + len), kind }); titles.sort((a, b) => a.start - b.start);
    titles.sort((a, b) => a.start - b.start); tab = "dress"; body.innerHTML = ""; commit();
  }
  const keptWords = () => (words ?? []).filter((w) => !inCut((w.start + w.end) / 2) && /[\p{L}\p{N}]/u.test(w.text));
  const firstKept = () => { const k = keptWords()[0]; return k ? Math.max(0, k.start - 0.05) : 0; };
  const lastKept = () => { const k = keptWords(); return k.length ? Math.min(duration, k[k.length - 1].end + 0.1) : duration; };
  /** Couleurs des personnages : mémorisées pour toutes les vidéos, appliquées aux sous-titres, noms, échelles et cartes. */
  const PALETTE = ["#bf5af2", "#ff453a", "#0a84ff", "#30d158", "#ff9f0a", "#64d2ff", "#ff375f", "#ffd60a"];
  type Ch = { name: string; color: string };
  const myChars = (): Ch[] => { try { return JSON.parse(localStorage.getItem("gs.chars") ?? "[]"); } catch { return []; } };
  const saveChars = (l: Ch[]) => { try { localStorage.setItem("gs.chars", JSON.stringify(l)); } catch { /* */ } setCharColors(l); };
  setCharColors(myChars());
  function charsCard() {
    const l = myChars();
    return `<div class="opt col" data-chars>Couleur par personnage <div class="chips">${l.map((c, i) => `<button class="ib" data-a="charCol" data-v="${i}" title="Toucher pour changer la couleur"><i style="display:inline-block;width:10px;height:10px;border-radius:50%;background:${c.color}"></i>${esc(c.name)}</button><button class="ib" data-a="charDel" data-v="${i}" aria-label="Retirer ${esc(c.name)}">✕</button>`).join("")}<button class="ib go" data-a="charAdd">＋ Personnage</button></div></div>`;
  }
  /** Univers déjà cités (repères « UNIVERS »), pour la carte du multivers. */
  function universes(): string { const u = titles.filter((x) => x.kind === "tag" && x.sub === "Univers").map((x) => x.text); return [...new Set(u)].join(" ; ") || "Terre-616 ; Terre-1610 ; Terre-65"; }
  /** Éléments du « À retenir » proposés : concepts, univers et dates déjà à l'écran. */
  function recapItems(): string {
    const it: string[] = [];
    for (const x of titles) { if (x.kind === "term") it.push(x.text); else if (x.kind === "tag") it.push(`${x.sub ?? ""} ${x.text}`.trim()); else if (x.kind === "rank") it.push(`N°${x.sub} ${x.text}`); }
    return [...new Set(it)].slice(0, 5).join(" ; ");
  }
  /** Question de fin proposée : dernière question dite, sinon une formule qui fait réagir. */
  function endQuestion() {
    const q = (words ? keptWords().map((w) => w.text).join(" ") : "").split(/(?<=[.!?…])\s+/).filter((x) => x.endsWith("?")).pop();
    return q && q.split(/\s+/).length <= 12 ? q : "Et vous, vous en pensez quoi ?";
  }
  /** Image de l'extrait pour l'aperçu (extrait vidéo calé sur la lecture). */
  function previewSrc(ov: Overlay, t: number) {
    const e = ovSrc.get(ov.src ?? ov.id); if (!e) return null;
    if (e.img) return e.img;
    const v = e.vid!; const want = clipTime(ov, t), frozen = ov.freeze != null && t - ov.start >= ov.freeze;
    if (Math.abs(v.currentTime - want) > (frozen ? 0.04 : 0.3)) v.currentTime = want;
    if (!video.paused && !frozen && v.paused) v.play().catch(() => {}); if ((video.paused || frozen) && !v.paused) v.pause();
    return v.readyState >= 2 ? v : null;
  }

  function tplCard() {
    const l = loadTpls(), au = autoTplId();
    return `<div class="card" data-tpl style="margin-bottom:10px"><b>Modèle d’émission</b><p>Gardez votre style (sous-titres, zooms, voix, bandeau d’ouverture) et réappliquez-le en un geste.</p>
      ${l.length ? `<div class="chips">${l.map((tp) => `<button class="ib" data-a="tplUse" data-v="${tp.id}">${tp.id === au ? "★ " : ""}${esc(tp.name)}</button>`).join("")}</div>
      <label class="opt"><select data-a="tplAuto" style="flex:1"><option value="">Nouvelles vidéos : aucun modèle</option>${l.map((tp) => `<option value="${tp.id}" ${tp.id === au ? "selected" : ""}>Nouvelles vidéos : ${esc(tp.name)}</option>`).join("")}</select></label>` : ""}
      <div class="row" style="padding:6px 0 0"><button class="ib go" data-a="tplSave">＋ Enregistrer ce style</button>${l.length ? `<button class="ib" data-a="tplDel">Supprimer…</button>` : ""}</div></div>`;
  }
  function renderCC() {
    if (!words) { body.innerHTML = tplCard() + `<div class="card"><p>Les sous-titres sont générés à partir de la transcription (onglet Texte).</p></div>`; return; }
    if (body.querySelector("[data-cc]")) return; // déjà affiché : on ne casse pas le curseur en cours de glissement
    body.innerHTML = tplCard() + `<div class="card" data-cc><b>Sous-titres incrustés</b><p>Aperçu en direct sur la vidéo. Ils sont gravés dans l’export (visibles partout, même son coupé).</p>
      <div class="chips" style="margin-bottom:8px"><button class="ib" data-a="lang" data-v="fr" aria-pressed="${capLang === "fr"}">🇫🇷 Français</button><button class="ib" data-a="lang" data-v="en" aria-pressed="${capLang === "en"}">🇬🇧 Anglais (traduit)</button></div>
      ${capLang === "en" ? `<p data-r="trs">${enWords ? `Traduction prête (${enWords.length} mots). <button class="ib" data-a="retr">Retraduire</button>` : "Traduction en cours…"}</p>` : ""}
      <div class="chips">${(Object.keys(PRESETS) as CaptionPreset[]).map((k) => `<button class="ib" data-a="preset" data-v="${k}" aria-pressed="${style.preset === k}">${PRESETS[k]}</button>`).join("")}</div>
      <label class="opt">Haut <input type="range" data-a="pos" min="0.12" max="0.88" step="0.01" value="${style.pos}"> Bas</label>
      <label class="opt"><input type="checkbox" data-a="upper" ${style.upper ? "checked" : ""}> MAJUSCULES</label>
      <label class="opt"><input type="checkbox" data-a="strong" ${style.strong !== false ? "checked" : ""}> Mots forts en couleur (noms propres, chiffres, « Mes mots »)</label>
      ${charsCard()}
      <label class="opt"><input type="checkbox" data-a="emoji" ${style.emoji ? "checked" : ""}> Emojis sur les mots forts (mort 💀, secret 🤫, pouvoir 💪…)</label>
      <label class="opt">Couleur du mot actif <input type="color" data-a="color" value="${style.color}"></label>
      <p>Un mot mal transcrit ? Onglet Texte : touchez-le, puis ✎.</p></div>`;
  }
  const setStyle = (p: Partial<CaptionStyle>) => { style = { ...style, ...p }; save(); };
  q<HTMLInputElement>("[data-r=bankFile]").onchange = async (e) => {
    const f = (e.target as HTMLInputElement).files?.[0]; (e.target as HTMLInputElement).value = ""; if (!f) return;
    const key = prompt("Quel mot fait apparaître cette image ? (ex. « Iron Man »)", f.name.replace(/\.[^.]+$/, "").replace(/[-_]+/g, " "))?.trim(); if (!key) return;
    const id = "bank" + Date.now().toString(36);
    try { await mediaPut(id, f); } catch { toast("Stockage indisponible : image non gardée.", 4000); return; }
    setBank([...myBank(), { id, key, kind: f.type.startsWith("video/") ? "video" : "image" }]); body.innerHTML = ""; refresh();
  };
  q<HTMLInputElement>("[data-r=moreFile]").onchange = async (e) => {
    const inp = e.target as HTMLInputElement, files = [...(inp.files ?? [])].slice(0, 3), ov = overlays.find((x) => x.id === inp.dataset.o); inp.value = ""; if (!files.length || !ov) return;
    const ids: string[] = []; for (const [i, f] of files.entries()) { const id = "ov" + Date.now().toString(36) + "p" + i; await mediaPut(id, f).catch(() => {}); await loadOverlay(id, "image", f); ids.push(id); }
    ov.more = ids; ov.mode = "page"; if (ov.end - ov.start < 2 + ids.length * 1.5) ov.end = Math.min(duration, ov.start + 2 + ids.length * 1.5);
    body.innerHTML = ""; commit(); toast(`📄 Planche de ${ids.length + 1} cases : elles apparaissent une à une.`, 2500);
  };
  q<HTMLInputElement>("[data-r=withFile]").onchange = async (e) => {
    const inp = e.target as HTMLInputElement, f = inp.files?.[0], ov = overlays.find((x) => x.id === inp.dataset.o); inp.value = ""; if (!f || !ov) return;
    const id = "ov" + Date.now().toString(36) + "b"; await mediaPut(id, f).catch(() => {}); await loadOverlay(id, "image", f);
    ov.with = id; ov.mode = "compare"; body.innerHTML = ""; commit(); toast("Avant / Après prêt : le rideau s’ouvre au milieu.", 2500);
  };
  q<HTMLInputElement>("[data-r=ovFile]").onchange = (e) => { const f = (e.target as HTMLInputElement).files?.[0]; (e.target as HTMLInputElement).value = ""; if (f) insertMedia(f).catch((err) => toast("Insertion impossible : " + (err?.message ?? err), 5000)); };
  body.addEventListener("input", (e) => {
    const t = e.target as HTMLInputElement, a = t.dataset.a;
    if (a === "ttext" || a === "tsub") { const ti = titles.find((x) => x.id === t.closest<HTMLElement>("[data-ti]")?.dataset.ti); if (ti) { if (a === "ttext") ti.text = t.value; else ti.sub = t.value || undefined; save(); } return; }
    if (a === "tplAuto") { try { localStorage.setItem("gs.tplAuto", t.value); } catch { /* */ } body.innerHTML = ""; renderCC(); return; }
    if (a === "pos") setStyle({ pos: +t.value }); else if (a === "upper") setStyle({ upper: t.checked }); else if (a === "strong") setStyle({ strong: t.checked }); else if (a === "emoji") setStyle({ emoji: t.checked }); else if (a === "xp") { const P = xp(); (P as any)[t.dataset.v!] = t.checked; try { localStorage.setItem("gs.xp", JSON.stringify(P)); } catch { /* */ } } else if (a === "color") setStyle({ color: t.value });
  });

  /** Sous-titres en surimpression sur le lecteur (même rendu que l'export). */
  function drawCC() {
    const dpr = devicePixelRatio || 1, bw = ccv.clientWidth, bh = ccv.clientHeight;
    if (ccv.width !== Math.round(bw * dpr) || ccv.height !== Math.round(bh * dpr)) { ccv.width = Math.round(bw * dpr); ccv.height = Math.round(bh * dpr); }
    const g = ccv.getContext("2d")!; g.clearRect(0, 0, ccv.width, ccv.height);
    if (!video.videoWidth) return;
    const k = Math.min(bw / video.videoWidth, bh / video.videoHeight), w = video.videoWidth * k * dpr, h = video.videoHeight * k * dpr, t = video.currentTime;
    const ov = activeAt(overlays, t), ti = activeAt(titles, t);
    for (const o of overlays) if (o !== ov) { const v = ovSrc.get(o.src ?? o.id)?.vid; if (v && !v.paused) v.pause(); }
    const zk = fz ? zoomEase((performance.now() - fz.t0) / 1000) : 0;
    const speaker = (x: number, y: number, ww: number, hh: number) => {
      if (fz) { const r = zoomRect(video.videoWidth, video.videoHeight, ww, hh, fz.f.zoom, zk); g.drawImage(video, r.sx, r.sy, r.sw, r.sh, x, y, ww, hh); }
      else if (x || y || ww !== w || hh !== h) g.drawImage(video, x, y, ww, hh);
    };
    const mk = activeMarks(marks, t);
    if (ov || ti || fz || mk.length) {
      g.save(); g.translate((ccv.width - w) / 2, (ccv.height - h) / 2);
      compose(g, w, h, t, ov, ov ? previewSrc(ov, t) : null, speaker, ov?.with ? ovSrc.get(ov.with)?.img ?? null : null, (ov?.more ?? []).map((k) => ovSrc.get(k)?.img).filter((x): x is ImageBitmap => !!x)); if (ov) drawLabel(g, w, h, t, ov);
      drawTitle(g, w, h, t, ti); for (const m of mk) drawMark(g, w, h, fz ? t + (performance.now() - fz.t0) / 1000 : t, m); g.restore();
    }
    if (lines.length && style.preset !== "none") drawCaption(g, (ccv.width - w) / 2, (ccv.height - h) / 2, w, h, lineAt(lines, video.currentTime), video.currentTime, style);
    if (prog && session.editedDuration > 0) { g.save(); g.translate((ccv.width - w) / 2, (ccv.height - h) / 2); drawProgress(g, w, h, sourceToEdited(t, duration, session.cuts) / session.editedDuration); g.restore(); }
    { const f = LOOKS[look]; const fv = f === "none" ? "" : f; if (video.style.filter !== fv) { video.style.filter = fv; spare.style.filter = fv; } }
    if (safeOn) { g.save(); g.translate((ccv.width - w) / 2, (ccv.height - h) / 2); drawSafeZones(g, w, h); g.restore(); }
  }

  let selBar: HTMLElement | null = null;
  function renderSel() {
    if (!sel || !words || tab !== "tx") { selBar?.remove(); selBar = null; return; }
    if (!selBar) {
      selBar = document.createElement("div"); selBar.className = "selbar";
      selBar.innerHTML = `<span></span><button class="ib" data-a="hearSel">▶</button><button class="ib" data-a="fixSel" title="Corriger le mot">✎</button><button class="ib go" data-a="cutSel">✂ Couper</button><button class="ib" data-a="keepSel">↺ Garder</button><button class="ib" data-a="clearSel" aria-label="Désélectionner">✕</button>`;
      root.appendChild(selBar);
    }
    const n = sel.b - sel.a + 1, txt = words.slice(sel.a, sel.b + 1).map((w) => w.text).join(" ");
    selBar.querySelector("span")!.textContent = `${n} mot${n > 1 ? "s" : ""} · ${txt}`;
    (selBar.querySelector("[data-a=fixSel]") as HTMLElement).hidden = n !== 1;
  }

  /* ---------- Timeline de dérush ----------
     Vue d'ensemble (toute la vidéo) ou zoomée (tête de lecture fixe au centre, on fait défiler la vidéo dessous, comme CapCut).
     Clips = parties gardées (découpées aux scissions) ; coupes en rouge ; mots sous la forme d'onde ; poignées pour rogner. */
  let pps = 0, tsel: { kind: "clip" | "cut"; start: number; end: number } | null = null, trimPrev: Range[] | null = null;
  const fitPps = () => cv.clientWidth / (duration || 1), zoomed = () => pps > fitPps() * 1.05;
  const view = () => { const W = cv.clientWidth, p = zoomed() ? pps : fitPps(); return { p, t0: zoomed() ? video.currentTime - W / 2 / p : 0 }; };
  const timeAt = (x: number) => { const v = view(); return Math.max(0, Math.min(duration, v.t0 + x / v.p)); };
  const curCuts = () => trimPrev ?? session.cuts;
  function selClip() { if (tsel?.kind !== "clip") return null; const m = (tsel.start + tsel.end) / 2; return clipsOf(duration, curCuts(), splits).find((c) => m >= c.start && m < c.end) ?? null; }
  function updateDr() {
    const c = tsel?.kind === "clip", k = tsel?.kind === "cut";
    (q("[data-a=del]") as HTMLButtonElement).disabled = !c; (q("[data-a=rest]") as HTMLElement).hidden = !k; (q("[data-a=del]") as HTMLElement).hidden = k;
  }
  function draw() {
    const dpr = devicePixelRatio || 1, Wc = cv.clientWidth, Hc = cv.clientHeight, W = Math.round(Wc * dpr), H = Math.round(Hc * dpr);
    if (!W || !H) return;
    if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
    if (!pps) pps = fitPps();
    const g = cv.getContext("2d")!, { p, t0 } = view(), t1 = t0 + Wc / p, X = (t: number) => (t - t0) * p * dpr, cuts = curCuts(), zm = zoomed();
    g.clearRect(0, 0, W, H);
    const yT = (zm ? 12 : 6) * dpr, yB = (words && p >= 40 ? Hc - 22 : Hc - 6) * dpr, hh = yB - yT;
    // vue d'ensemble miniature (en mode zoom) : coupes et fenêtre visible
    if (zm) { g.fillStyle = "#2c2c2e"; g.fillRect(0, 2 * dpr, W, 4 * dpr); g.fillStyle = "rgba(255,69,58,.8)"; for (const c of cuts) g.fillRect((c.start / duration) * W, 2 * dpr, Math.max(1, ((c.end - c.start) / duration) * W), 4 * dpr);
      g.fillStyle = "rgba(255,255,255,.85)"; g.fillRect((Math.max(0, t0) / duration) * W, 1 * dpr, Math.max(3, ((t1 - t0) / duration) * W), 6 * dpr); }
    // forme d'onde (fine si le son est décodé)
    const cols = Math.max(1, Math.floor(W / (2 * dpr))), ta = Math.max(0, t0), tb = Math.min(duration, t1);
    let wav: Float32Array | null = null, wa = ta, wb = tb;
    if (pcm && tb > ta) { wav = wavePeaks(pcm, 16000, ta, tb, Math.max(1, Math.round(((tb - ta) * p) / 2))); }
    let wmax = 0.02; if (wav) for (const v of wav) wmax = Math.max(wmax, v);
    const waveIn = (a: number, b: number, color: string) => {
      g.fillStyle = color;
      if (wav) { const n = wav.length, step = (wb - wa) / n; for (let i = Math.max(0, Math.floor((a - wa) / step)); i < Math.min(n, Math.ceil((b - wa) / step)); i++) {
        const h = Math.max(1, (wav[i] / wmax) * (hh - 6 * dpr)); g.fillRect(X(wa + i * step), yT + (hh - h) / 2, Math.max(1, step * p * dpr - dpr), h); } }
      else if (pk) { const n = pk.length; for (let i = Math.max(0, Math.floor((a / duration) * n)); i < Math.min(n, Math.ceil((b / duration) * n)); i++) {
        const h = Math.max(1, pk[i] * (hh - 6 * dpr)); g.fillRect(X((i / n) * duration), yT + (hh - h) / 2, Math.max(1, (duration / n) * p * dpr - dpr), h); } }
    };
    void cols;
    const rr = (x: number, y: number, w: number, h: number, r: number) => { g.beginPath(); (g as any).roundRect ? (g as any).roundRect(x, y, w, h, r) : g.rect(x, y, w, h); };
    // coupes : fond rouge discret, son grisé
    for (const c of cuts) { if (c.end < t0 || c.start > t1) continue; g.fillStyle = "rgba(255,69,58,.16)"; g.fillRect(X(c.start), yT, X(c.end) - X(c.start), hh); waveIn(c.start, c.end, "rgba(255,255,255,.16)");
      g.fillStyle = "rgba(255,69,58,.9)"; g.fillRect(X(c.start), yT, X(c.end) - X(c.start), 2 * dpr); }
    // clips gardés
    const cl = clipsOf(duration, cuts, splits), sc = tsel?.kind === "clip" ? selClip() : null;
    for (const c of cl) { if (c.end < t0 || c.start > t1) continue; const x = X(c.start) + dpr, w = Math.max(2, X(c.end) - X(c.start) - 2 * dpr);
      rr(x, yT, w, hh, 7 * dpr); g.fillStyle = sc && c.start === sc.start ? "#24453a" : "#1f2f28"; g.fill(); g.save(); rr(x, yT, w, hh, 7 * dpr); g.clip(); waveIn(c.start, c.end, "#6fd39c"); g.restore(); }
    // repères : extraits (bleu), bandeaux (violet), suggestions (jaune)
    g.fillStyle = "rgba(100,210,255,.95)"; for (const o of overlays) g.fillRect(X(o.start), yT + 2 * dpr, Math.max(2, X(o.end) - X(o.start)), 3 * dpr);
    g.fillStyle = "rgba(255,214,10,.95)"; for (const m of marks) g.fillRect(X(m.start), yT + 10 * dpr, Math.max(2, X(m.end) - X(m.start)), 3 * dpr);
    g.fillStyle = "#ff9f0a"; for (const f of freezes) { const fx = X(f.at); g.fillRect(fx - 1.5 * dpr, yT, 3 * dpr, hh); g.beginPath(); g.moveTo(fx - 5 * dpr, yT); g.lineTo(fx + 5 * dpr, yT); g.lineTo(fx, yT + 6 * dpr); g.fill(); }
    g.fillStyle = "rgba(191,90,242,.95)"; for (const ti of titles) g.fillRect(X(ti.start), yT + 6 * dpr, Math.max(2, X(ti.end) - X(ti.start)), 3 * dpr);
    if (tab === "dress") { g.fillStyle = "rgba(255,69,58,.85)"; for (const r of gaps()) g.fillRect(X(r.start), yB - 9 * dpr, Math.max(2, X(r.end) - X(r.start)), 3 * dpr); }
    g.fillStyle = "#ffd60a"; for (const s of sugs) if (!ignored.has(s.id) && !covered(s.range)) g.fillRect(X(s.range.start), yB - 4 * dpr, Math.max(2, X(s.range.end) - X(s.range.start)), 3 * dpr);
    // sélection : cadre blanc + poignées
    if (sc) { const x = X(sc.start), w = X(sc.end) - x; g.lineWidth = 2 * dpr; g.strokeStyle = "#fff"; rr(x + dpr, yT, w - 2 * dpr, hh, 7 * dpr); g.stroke();
      g.fillStyle = "#fff"; for (const hx of [x, x + w - 9 * dpr]) { rr(hx + dpr, yT, 8 * dpr, hh, 4 * dpr); g.fill(); }
      g.fillStyle = "#1f2f28"; for (const hx of [x, x + w - 9 * dpr]) g.fillRect(hx + 4 * dpr, yT + hh / 2 - 8 * dpr, 2 * dpr, 16 * dpr); }
    else if (tsel?.kind === "cut") { const x = X(tsel.start), w = X(tsel.end) - x; g.lineWidth = 2 * dpr; g.strokeStyle = "#ff6961"; g.setLineDash([5 * dpr, 4 * dpr]); g.strokeRect(x, yT, w, hh); g.setLineDash([]); }
    // mots
    if (words && p >= 40) { g.font = `${11 * dpr}px system-ui,sans-serif`; g.textAlign = "center"; g.textBaseline = "middle"; let lastR = -1e9;
      for (const w of words) { if (w.end < t0 || w.start > t1) continue; const cx = X((w.start + w.end) / 2), tw = g.measureText(w.text).width; if (cx - tw / 2 < lastR + 4 * dpr) continue; lastR = cx + tw / 2;
        const m = (w.start + w.end) / 2, off = cuts.some((c) => m >= c.start && m < c.end); g.fillStyle = off ? "rgba(255,105,97,.6)" : "rgba(235,235,245,.8)"; g.fillText(w.text, cx, yB + 11 * dpr);
        if (off) g.fillRect(cx - tw / 2, yB + 11 * dpr, tw, dpr); } }
    // tête de lecture
    const ph = X(video.currentTime); g.fillStyle = "#fff"; g.fillRect(ph - dpr, 0, 2 * dpr, H); g.beginPath(); g.moveTo(ph - 6 * dpr, 0); g.lineTo(ph + 6 * dpr, 0); g.lineTo(ph, 7 * dpr); g.fill();
    updateDr();
  }
  /* gestes : glisser = défiler (ou rogner sur une poignée), pincer = zoomer, toucher = sélectionner */
  const ptrs = new Map<number, number>(); let gst: { x0: number; cur0: number; moved: boolean; mode: "pan" | "trim" | "pinch"; side?: "start" | "end"; clip?: Range; d0?: number; p0?: number; was?: boolean } | null = null;
  const cx = (e: PointerEvent) => e.clientX - cv.getBoundingClientRect().left;
  cv.onpointerdown = (e) => {
    cv.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, cx(e));
    if (ptrs.size === 2) { const [a, b] = [...ptrs.values()]; gst = { x0: 0, cur0: video.currentTime, moved: true, mode: "pinch", d0: Math.abs(a - b) || 1, p0: zoomed() ? pps : fitPps() }; return; }
    const x = cx(e), sc = selClip(); let mode: "pan" | "trim" = "pan", side: "start" | "end" | undefined;
    if (sc) { const v = view(), xs = (sc.start - v.t0) * v.p, xe = (sc.end - v.t0) * v.p; if (Math.abs(x - xs) < 16) { mode = "trim"; side = "start"; } else if (Math.abs(x - xe) < 16) { mode = "trim"; side = "end"; } }
    gst = { x0: x, cur0: video.currentTime, moved: false, mode, side, clip: sc ?? undefined, was: !video.paused };
  };
  cv.onpointermove = (e) => {
    if (!gst || !ptrs.has(e.pointerId)) return; ptrs.set(e.pointerId, cx(e));
    if (gst.mode === "pinch") { if (ptrs.size < 2) return; const [a, b] = [...ptrs.values()]; pps = Math.max(fitPps(), Math.min(800, gst.p0! * (Math.abs(a - b) || 1) / gst.d0!)); return; }
    const x = cx(e); if (!gst.moved && Math.abs(x - gst.x0) < 6) return; gst.moved = true;
    if (gst.mode === "trim") { let t = timeAt(x); t = snapSplit(t, words, 0.08); trimPrev = trimEdge(duration, session.cuts, gst.clip!, gst.side!, t); if (!video.paused) video.pause(); seek(t); return; }
    if (!video.paused) video.pause();
    if (zoomed()) seek(gst.cur0 - (x - gst.x0) / pps); else seek(timeAt(x));
  };
  cv.onpointerup = cv.onpointercancel = (e) => {
    ptrs.delete(e.pointerId); if (!gst) return;
    if (gst.mode === "pinch") { if (ptrs.size === 0) gst = null; return; }
    if (gst.mode === "trim" && trimPrev) { const m = (gst.clip!.start + gst.clip!.end) / 2; session.replace(trimPrev); trimPrev = null; const c = clipsOf(duration, session.cuts, splits).find((k) => m >= k.start && m < k.end) ?? clipsOf(duration, session.cuts, splits).find((k) => k.end > gst!.clip!.start && k.start < gst!.clip!.end); tsel = c ? { kind: "clip", start: c.start, end: c.end } : null; commit(); }
    else if (!gst.moved) { const t = timeAt(gst.x0), h = hitAt(t, clipsOf(duration, session.cuts, splits), session.cuts);
      if (!zoomed()) seek(t);
      tsel = !h ? null : h.kind === "clip" ? (tsel?.kind === "clip" && tsel.start === h.clip.start && zoomed() ? null : { kind: "clip", start: h.clip.start, end: h.clip.end }) : { kind: "cut", start: h.cut.start, end: h.cut.end }; }
    gst = null;
  };
  /** Actions de la barre de dérush. */
  function derush(a: string) {
    switch (a) {
      case "zin": pps = Math.min(800, (zoomed() ? pps : fitPps()) * 1.8); break;
      case "zout": pps = Math.max(fitPps(), pps / 1.8); break;
      case "fit": pps = fitPps(); break;
      case "split": { const t = snapSplit(video.currentTime, words); const h = hitAt(t, clipsOf(duration, session.cuts, splits), session.cuts);
        if (h?.kind !== "clip" || t - h.clip.start < 0.05 || h.clip.end - t < 0.05) { toast("Placez la tête de lecture dans un clip gardé.", 2000); break; }
        splits = [...splits.filter((x) => Math.abs(x - t) > 0.02), t]; tsel = { kind: "clip", start: t, end: h.clip.end }; save(); toast("Clip scindé. Touchez un morceau pour le supprimer.", 2200); break; }
      case "del": { const c = selClip(); if (!c) break; session.addCut({ start: c.start, end: c.end }); tsel = null; commit(); toast(`Clip supprimé (${fmt(c.end - c.start)}).`, 1800); break; }
      case "rest": if (tsel?.kind === "cut") { session.restore({ start: tsel.start, end: tsel.end }); tsel = null; commit(); } break;
    }
  }

  /* ---------- Loupe de l'aperçu : pincer pour zoomer, glisser pour se déplacer, double-tap pour 2× / 1× (l'export n'est pas touché) ---------- */
  { const vw = q<HTMLElement>(".vw"), vz = q<HTMLElement>(".vwz"), rb = q<HTMLElement>("[data-a=vzReset]");
    let S = 1, X = 0, Y = 0, lastTap = 0; const pts = new Map<number, { x: number; y: number }>(); let g0: { d: number; S: number; X: number; Y: number; mx: number; my: number } | null = null;
    const apply = () => { const w = vw.clientWidth, h = vw.clientHeight; S = Math.min(5, Math.max(1, S)); X = Math.min(0, Math.max(w - w * S, X)); Y = Math.min(0, Math.max(h - h * S, Y));
      vz.style.transform = S > 1.01 ? `translate(${X}px,${Y}px) scale(${S})` : ""; rb.hidden = S <= 1.01; rb.textContent = `🔍 ${S.toFixed(1).replace(".", ",")}× ✕`; };
    const zoomAtPt = (ns: number, px: number, py: number) => { X = px - (px - X) * ns / S; Y = py - (py - Y) * ns / S; S = ns; apply(); };
    const loc = (e: PointerEvent) => { const b = vw.getBoundingClientRect(); return { x: e.clientX - b.left, y: e.clientY - b.top }; };
    vw.addEventListener("pointerdown", (e) => { if ((e.target as HTMLElement).closest("button")) return; vw.setPointerCapture(e.pointerId); pts.set(e.pointerId, loc(e));
      if (pts.size === 2) { const [a, b] = [...pts.values()]; g0 = { d: Math.hypot(a.x - b.x, a.y - b.y) || 1, S, X, Y, mx: (a.x + b.x) / 2, my: (a.y + b.y) / 2 }; }
      else { const now = performance.now(), p = loc(e); if (now - lastTap < 300) { zoomAtPt(S > 1.01 ? 1 : 2.5, p.x, p.y); lastTap = 0; } else lastTap = now; g0 = { d: 0, S, X, Y, mx: p.x, my: p.y }; } });
    vw.addEventListener("pointermove", (e) => { if (!pts.has(e.pointerId) || !g0) return; pts.set(e.pointerId, loc(e));
      if (pts.size === 2 && g0.d) { const [a, b] = [...pts.values()], d = Math.hypot(a.x - b.x, a.y - b.y), mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2, ns = Math.min(5, Math.max(1, g0.S * d / g0.d));
        X = mx - (g0.mx - g0.X) * ns / g0.S; Y = my - (g0.my - g0.Y) * ns / g0.S; S = ns; apply(); }
      else if (pts.size === 1 && S > 1.01) { const p = loc(e); X = g0.X + p.x - g0.mx; Y = g0.Y + p.y - g0.my; apply(); } });
    const up = (e: PointerEvent) => { pts.delete(e.pointerId); if (pts.size === 1) { const p = [...pts.values()][0]; g0 = { d: 0, S, X, Y, mx: p.x, my: p.y }; } else if (!pts.size) g0 = null; };
    vw.addEventListener("pointerup", up); vw.addEventListener("pointercancel", up);
    rb.onclick = () => { S = 1; X = Y = 0; apply(); };
  }

  /* ---------- Lecture : saute les parties coupées ---------- */
  /** Cale le lecteur de réserve sur `at` (en pause, image décodée) avant d'en avoir besoin. */
  function prepare(at: number) { if (+(spare.dataset.at ?? -1) !== at) { spare.dataset.at = String(at); spare.pause(); spare.currentTime = at; } }
  /** Passe à `at` : bascule instantanée vers le lecteur de réserve s'il est prêt, sinon saut classique. */
  function jump(at: number) {
    if (+(spare.dataset.at ?? -1) === at && !spare.seeking && spare.readyState >= 3) {
      spare.muted = false; spare.play().catch(() => {}); spare.classList.remove("spare");
      video.classList.add("spare"); video.muted = true; video.pause();
      [video, spare] = [spare, video]; spare.dataset.at = "-1"; arm();
    } else video.currentTime = at;
  }
  /* Garde-fou image par image : vérifié juste avant l'affichage de chaque image vidéo (indépendant de la fluidité de l'interface). */
  let vfEl: HTMLVideoElement | null = null, vfH = 0;
  const onVF = (_n: number, meta: { mediaTime: number }) => {
    if (closed) return;
    if (!video.paused && pvOn() && stopAt == null) { const c = inCut(meta.mediaTime + 0.008); if (c) { if (c.end >= duration - 0.05) video.pause(); else jump(c.end); } }
    arm();
  };
  function arm() { const v = video as any; if (!v.requestVideoFrameCallback) return; if (vfEl) (vfEl as any).cancelVideoFrameCallback(vfH); vfEl = video; vfH = v.requestVideoFrameCallback(onVF); }
  arm();
  /* Vérification express des raccords : 1 s avant / 1 s après chaque coupe, enchaînés ; une coupe ratée s'annule d'un geste. */
  let review: { list: Range[]; i: number; end: number } | null = null, revBar: HTMLElement | null = null;
  function reviewStart() {
    const list = session.cuts.filter((c) => c.start > 0.05 && c.end < duration - 0.05);
    if (!list.length) { toast("Aucun raccord à vérifier.", 2000); return; }
    review = { list, i: 0, end: 0 }; (q("[data-a=pv]") as HTMLInputElement).checked = true; reviewGo();
  }
  function reviewGo() {
    if (!review) return; const c = review.list[review.i]; seek(Math.max(0, c.start - 1.1)); review.end = c.end + 0.9; follow = true; video.play().catch(() => {});
    if (!revBar) { revBar = document.createElement("div"); revBar.className = "selbar revbar"; root.appendChild(revBar); }
    revBar.innerHTML = `<span>Raccord ${review.i + 1} / ${review.list.length} · −${(c.end - c.start).toFixed(2).replace(".", ",")} s</span><button class="ib" data-a="revAgain" aria-label="Revoir">↺</button><button class="ib" data-a="revUndo">Annuler la coupe</button><button class="ib go" data-a="revNext">${review.i + 1 < review.list.length ? "Suivant ›" : "Terminer"}</button><button class="ib" data-a="revStop" aria-label="Arrêter">✕</button>`;
  }
  function reviewNext() { if (!review) return; review.i++; if (review.i >= review.list.length) reviewEnd(true); else reviewGo(); }
  function reviewEnd(done = false) { if (review && done) toast(`✓ ${review.list.length} raccord(s) vérifié(s).`, 2500); review = null; video.pause(); revBar?.remove(); revBar = null; }
  function reviewAct(a: string) {
    if (!review) return; const c = review.list[review.i];
    if (a === "revAgain") reviewGo();
    else if (a === "revNext") reviewNext();
    else if (a === "revStop") reviewEnd();
    else if (a === "revUndo") { session.restore(c); commit(); toast("Coupe annulée.", 1500); review.list.splice(review.i, 1); if (review.i >= review.list.length) reviewEnd(true); else reviewGo(); }
  }
  function seek(t: number) { stopAt = null; fz = null; lastT = t; video.currentTime = Math.max(0, Math.min(duration, t)); }
  function playRange(a: number, b: number) { video.currentTime = Math.max(0, a); stopAt = b; follow = true; video.play().catch(() => {}); }
  const pvOn = () => (q("[data-a=pv]") as HTMLInputElement).checked;
  function tick() {
    if (closed) return;
    const t = video.currentTime;
    if (fz) { if ((performance.now() - fz.t0) / 1000 >= fz.f.dur) { fz = null; video.play().catch(() => {}); } }
    else if (!video.paused) {
      const f = freezes.find((x) => x.at > lastT && x.at <= t + 0.02 && t - x.at < 0.4 && !inCut(x.at));
      if (f) { video.pause(); fz = { f, t0: performance.now() }; }
    }
    lastT = t;
    if (!video.paused) {
      if (review && review.end && t >= review.end && t < review.end + 1.5) { video.pause(); review.end = 0; setTimeout(() => { if (review && video.paused) reviewNext(); }, 450); }
      if (stopAt != null && t >= stopAt) { video.pause(); stopAt = null; }
      else if (pvOn() && stopAt == null) {
        const c = inCut(t + 0.008);
        if (c) { if (c.end >= duration - 0.05) video.pause(); else jump(c.end); }
        else { const nx = session.cuts.find((x) => x.start > t); if (nx && nx.start - t < 2 && nx.end < duration - 0.05) prepare(nx.end); }
      }
    }
    q("[data-r=time]").textContent = fmt(t);
    q("[data-a=play]").textContent = video.paused && !fz ? "▶" : "⏸";
    if (words && tab === "tx") { // mot en cours
      let lo = 0, hi = words.length - 1, k = -1; while (lo <= hi) { const m = (lo + hi) >> 1; if (words[m].start <= t) { k = m; lo = m + 1; } else hi = m - 1; }
      if (k !== curWord) { const sp = body.querySelectorAll<HTMLElement>(".tx span"); sp[curWord]?.classList.remove("cur"); curWord = k;
        if (sp[k]) { sp[k].classList.add("cur"); if (!video.paused && follow) sp[k].scrollIntoView({ block: "center", behavior: "smooth" }); } }
    }
    { const z = zooms ? zoomAt(t) : 1; video.style.transform = z > 1 ? `scale(${z})` : ""; video.style.transformOrigin = "50% 30%"; spare.style.transform = ""; }
    draw(); drawCC(); raf = requestAnimationFrame(tick);
  }
  body.addEventListener("touchmove", () => (follow = false), { passive: true }); // l'utilisateur fait défiler : on ne le contrarie pas

  /* ---------- Transcription ---------- */
  async function transcribe() {
    const btn = body.querySelector<HTMLButtonElement>("[data-a=transcribe]"), bar = body.querySelector<HTMLElement>(".bar"), tp = body.querySelector<HTMLElement>("[data-r=tp]");
    const model = body.querySelector<HTMLSelectElement>("[data-a=model]")?.value ?? "auto";
    if (btn) btn.disabled = true; if (bar) bar.hidden = false;
    const show = (p: number, m: string) => { if (bar) (bar.firstElementChild as HTMLElement).style.width = Math.round(p * 100) + "%"; if (tp) tp.textContent = m; };
    show(0, "Préparation de l’audio…");
    await audioP; if (!pcm) { show(0, audioErr || "Audio indisponible."); if (btn) btn.disabled = false; return; }
    worker?.terminate();
    const m0 = body.querySelector<HTMLSelectElement>("[data-a=model]")?.value ?? "auto";
    worker = (m0 === "auto" ? takeWarm() : null) ?? newAsrWorker(); // modèle déjà préchargé si la prise vient d'être filmée
    const t0 = performance.now();
    worker.onmessage = (e) => {
      const d = e.data;
      if (d.type === "download") show(d.p, `Téléchargement du modèle (une seule fois) : ${Math.round(d.p * 100)} % de ${Math.round(d.mb)} Mo`);
      else if (d.type === "loaded") show(0, `Transcription en cours (modèle ${d.model}, ${d.device === "webgpu" ? "GPU" : "processeur"})…`);
      else if (d.type === "progress") show(d.p, `Transcription ${Math.round(d.p * 100)} %${d.eta > 1 ? ` · reste ~${fmt(d.eta)}` : ""}`);
      else if (d.type === "done") {
        worker?.terminate(); worker = null; words = applyDictionary(cleanTranscript(d.words), myDict()); if (pcm) { words = tightenWords(words, pcm, 16000); tight = true; } else tight = false; sugs = suggest(words!); // élisions recollées, génériques inventés retirés sel = null; save();
        body.innerHTML = ""; refresh();
        if (o.express) express(); // express : tout s’enchaîne
        else if (o.autoClean || autoPref()) cleanAll(); // nettoyage automatique (option, activée par défaut)
        else toast(`Transcrit en ${fmt((performance.now() - t0) / 1000)} · ${sugs.length} suggestion(s).`, 4000);
      } else if (d.type === "error") {
        worker?.terminate(); worker = null; if (btn) btn.disabled = false;
        const net = /fetch|network|load/i.test(d.message);
        if (o.express) { toast("Transcription impossible : export sans nettoyage.", 4000); runExport(true); }
        show(0, net ? "Impossible de télécharger le modèle de transcription. Vérifiez la connexion (nécessaire une seule fois), puis réessayez."
          : "Échec de la transcription : " + d.message);
      }
    };
    const copy = pcm.slice(); worker.postMessage({ type: "run", audio: copy, language: "fr", model, verbatim: verbPref(), host: asrHost() }, [copy.buffer]);
  }

  /** Sous-titres anglais : Whisper traduit directement l'audio (sur l'appareil), phrase par phrase. */
  let trWorker: Worker | null = null;
  async function translateEN() {
    const msg = (m: string) => { const e = body.querySelector<HTMLElement>("[data-r=trs]"); if (e) e.textContent = m; };
    await audioP; if (!pcm) { msg(audioErr || "Audio indisponible."); return; }
    trWorker?.terminate(); trWorker = new Worker(new URL("../workers/transcribe.worker.ts", import.meta.url), { type: "module" });
    trWorker.onmessage = (e) => { const d = e.data;
      if (d.type === "download") msg(`Téléchargement du modèle (une seule fois) : ${Math.round(d.p * 100)} %`);
      else if (d.type === "progress") msg(`Traduction ${Math.round(d.p * 100)} %${d.eta > 1 ? ` · reste ~${fmt(d.eta)}` : ""}`);
      else if (d.type === "done") { trWorker?.terminate(); trWorker = null; enWords = d.words; save(); if (tab === "cc") body.innerHTML = ""; refresh(); toast("Sous-titres anglais prêts.", 2500); }
      else if (d.type === "error") { trWorker?.terminate(); trWorker = null; msg("Échec de la traduction : " + d.message); } };
    const copy = pcm.slice(); trWorker.postMessage({ type: "run", audio: copy, language: "fr", model: "auto", translate: true }, [copy.buffer]);
  }

  /** Coupe le silence avant la première parole et après la dernière (mots si transcrits, sinon énergie audio). */
  async function edgeCuts(): Promise<Range[] | null> {
    let b: { start: number; end: number } | null = null;
    if (words?.length) b = { start: words[0].start, end: words[words.length - 1].end };
    else { await audioP; if (pcm) b = speechBounds(pcm, 16000); }
    if (!b) return null;
    const r: Range[] = []; if (b.start - 0.25 > 0.1) r.push({ start: 0, end: b.start - 0.25 }); if (duration - (b.end + 0.4) > 0.1) r.push({ start: b.end + 0.4, end: duration });
    return r.filter((x) => !covered(x));
  }
  async function trimEdges() {
    const r = await edgeCuts();
    if (!r) return toast("Aucune parole détectée.", 2500);
    if (!r.length) return toast("Pas de silence à couper au début ni à la fin.", 2500);
    session.addCuts(r); commit(); toast(`Bords coupés (−${r.reduce((s, x) => s + x.end - x.start, 0).toFixed(1)} s). ↶ pour annuler.`, 3000);
  }
  /** Supprime d'un coup tous les défauts détectés (bégaiements, « euh », répétitions, faux départs, silences, bords muets).
   *  Une seule action : ↶ annule tout ; chaque coupe reste visible et réversible dans Suggestions. */
  /** Meilleure prise selon le script, seulement si la prise suit vraiment le script (≥ 40 % des mots reconnus). */
  let takeInfo: TakeResult | null = null;
  function takeCuts(): Range[] {
    const sc = scriptText(); if (!sc || !words?.length) return [];
    const r = bestTakes(words, sc, duration), hit = r.matched.filter((m) => m >= 0).length / words.length;
    if (hit < 0.4) { takeInfo = null; return []; }
    takeInfo = r; return r.cuts.filter((c) => !covered(c));
  }
  const takeSummary = () => takeInfo ? `🎬 ${takeInfo.kept.length} phrase(s) gardée(s)${takeInfo.retakes ? `, ${takeInfo.retakes} reprise(s) retirée(s)` : ""}${takeInfo.missing.length ? ` · ${takeInfo.missing.length} non dite(s)` : ""}` : "";
  async function bestTake() {
    const r = takeCuts();
    if (!takeInfo) return toast(scriptText() ? "Cette prise ne suit pas le script du prompteur." : "Ajoutez votre script dans le prompteur pour utiliser « Meilleure prise ».", 4000);
    if (r.length) { session.addCuts(r); commit(); } else refresh();
    toast(takeSummary() + " · ↶ pour annuler.", 6000);
  }
  /** Comment caler les bords d'une coupe : vers le silence autour (hésitation isolée), sans approcher le mot suivant (parole avalée, blanc), ou au plus près. */
  const snapMode = (s: Suggestion): SnapMode => s.id.startsWith("swallowed-") || /avant «/.test(s.excerpt) && s.type === "long_silence" ? "pre" : s.type === "long_silence" ? "both" : "out";
  /** Gemini Nano (sur le téléphone) confirme ou non les débuts de phrase abandonnés ; 8 s au plus, sans effet s'il est absent. */
  async function aiJudge() {
    if (!words) return;
    const cand = sugs.filter((s) => s.type === "false_start" && s.confidence < AUTO_MIN && !ignored.has(s.id) && !aiYes.has(s.id)).slice(0, 5);
    if (!cand.length) return;
    const work = (async () => {
      const N = await import("../native.ts"); if (!N.isNative() || (await N.Writer.status()).status !== 3) return;
      const W = await import("../core/writer.ts"), txt = (a: number, b: number) => words!.slice(Math.max(0, a), Math.max(0, b)).map((w) => w.text).join(" ");
      for (const s of cand) {
        const r = await N.Writer.generate({ prompt: W.judgePrompt(txt(s.firstWord - 8, s.firstWord), txt(s.firstWord, s.lastWord + 1), txt(s.lastWord + 1, s.lastWord + 9)), temperature: 0.1, maxTokens: 4 });
        if (W.parseYes(r.text || "")) { aiYes.add(s.id); s.confidence = Math.max(s.confidence, 0.72); }
      }
    })().catch((e) => console.warn("IA du téléphone", e?.message ?? e));
    await Promise.race([work, new Promise((r) => setTimeout(r, 8000))]);
  }
  /** Banque d'images : place chaque image au moment où son mot-clé est dit (incrustation de 2,8 s, pas deux fois en 6 s). */
  async function autoPlace(): Promise<number> {
    if (!words) return 0; let n = 0;
    for (const it of myBank()) {
      const blob = await mediaGet(it.id); if (!blob) continue; let last = -1e9;
      for (const [a, b] of findPhrase(words, it.key)) {
        const start = words[a].start, end = Math.min(duration, start + 2.8);
        if (inCut((words[a].start + words[b].end) / 2) || start - last < 6 || end - start < 1 || overlays.some((o) => o.start < end && o.end > start)) continue;
        const id = "ov" + Date.now().toString(36) + n; await mediaPut(id, blob).catch(() => {}); await loadOverlay(id, it.kind, blob);
        overlays.push({ id, kind: it.kind, start, end, mode: "pip", label: it.key.charAt(0).toUpperCase() + it.key.slice(1) }); last = start; n++;
      }
    }
    if (n) { overlays.sort((a, b) => a.start - b.start); commit(); }
    return n;
  }
  /** Express : nettoyage, images de la banque, export. */
  /** Réglages de l'Express (mémorisés) : ce qui est ajouté tout seul après le nettoyage. */
  type XP = { loop: boolean; hookText: boolean; question: boolean; open: boolean; spoken: boolean; publish: boolean };
  const XP_DEF: XP = { loop: true, hookText: true, question: true, open: false, spoken: true, publish: false };
  const xp = (): XP => { try { return { ...XP_DEF, ...JSON.parse(localStorage.getItem("gs.xp") ?? "{}") }; } catch { return XP_DEF; } };
  function xpCard() {
    const P = xp(), row = (k: keyof XP, l: string) => `<label class="opt"><input type="checkbox" data-a="xp" data-v="${k}" ${P[k] ? "checked" : ""}> ${l}</label>`;
    return `<details class="card" style="margin-bottom:10px"><summary><b>⚡ Express : finition automatique</b></summary><p>Après le nettoyage, l’Express ajoute tout seul :</p>
      ${row("loop", "Fin en boucle (coupe net sur le dernier mot)")}${row("hookText", "Texte d’accroche géant au début")}${row("question", "Question de fin pour les commentaires")}${row("spoken", "Concepts, sources, univers, dates et frises repérés dans ce que vous dites")}${row("publish", "À la fin : ouvrir TikTok directement, légende copiée (il ne reste qu’à publier)")}${row("open", "Rejouer la phrase la plus forte en ouverture (si l’accroche est faible)")}</details>`;
  }
  /** Finition après nettoyage : boucle, accroche, question (selon les réglages). Renvoie ce qui a été fait. */
  function autoPolish(): string[] {
    const done: string[] = []; if (!words) return done; const P = xp(), k = keptWords(); if (!k.length) return done;
    if (P.loop) { const a = Math.max(0, k[0].start - 0.04), b = Math.min(duration, k[k.length - 1].end + 0.06), add: Range[] = [];
      if (a > 0.05) add.push({ start: 0, end: a }); if (b < duration - 0.05) add.push({ start: b, end: duration }); if (add.length) { session.addCuts(add); done.push("fin en boucle"); } }
    const h = hookCheck(words, session.cuts, duration);
    if (P.open && !hook && h.score < 60 && h.candidates[0]) { const f = findPhrase(words, h.candidates[0])[0]; if (f) { hook = { start: Math.max(0, words[f[0]].start - 0.05), end: Math.min(duration, words[f[1]].end + 0.2) }; done.push("phrase forte en ouverture"); } }
    if (P.hookText && !titles.some((x) => x.kind === "hook")) {
      const src = hook ? h.candidates[0] ?? "" : keptSentences(words, session.cuts)[0]?.text ?? "", txt = src.split(/\s+/).slice(0, 7).join(" ").replace(/[,.…;:]+$/, "");
      if (txt.split(/\s+/).length >= 2) { addTitle("hook", txt); done.push("accroche"); } }
    if (P.question && !titles.some((x) => x.kind === "question")) { addTitle("question", endQuestion()); done.push("question de fin"); }
    if (P.spoken) { const n = placeSpoken(); if (n) done.push(`${n} habillage(s) dit(s)`); }
    commit(); return done;
  }
  const express = () => cleanAll().then(() => { const d = autoPolish(); if (d.length) toast("⚡ " + d.join(" · "), 3000); }).then(() => (myBank().length ? autoPlace() : 0)).catch(() => 0).then(() => runExport(true));
  /** Coupes des suggestions, recalées au millimètre sur le son (si décodé). */
  function precise(list: Suggestion[]): Range[] {
    const r = list.map((x) => ({ ...x.range, mode: snapMode(x) }));
    return pcm ? refineCuts(snapToQuiet(withBounds(r, words), pcm, 16000), words, pcm, 16000) : r;
  }
  async function cleanAll() {
    await audioP; if (words) sugs = suggest(words);
    await aiJudge(); // phrases abandonnées : l'IA du téléphone tranche (si disponible), sinon elles restent de simples suggestions
    let r: Range[] = sugs.filter((s) => !ignored.has(s.id) && !covered(s.range) && s.confidence >= AUTO_MIN).map((s) => ({ ...s.range, mode: snapMode(s) }));
    if (pcm) r = refineCuts(snapToQuiet(withBounds(r, words), pcm, 16000), words, pcm, 16000); // bords sur le silence le plus proche, puis finition à l’échantillon (chutes et attaques protégées, passage par zéro)
    r.push(...takeCuts()); // reprises et hors-script retirés si la prise suit le script
    r.push(...((await edgeCuts()) ?? []));
    if (!r.length) { refresh(); toast("Aucun défaut à supprimer. 👌", 3000); return true; }
    r = dropCrumbs([...session.cuts, ...r], words, duration);
    // garde-fou : un nettoyage qui ne laisserait presque rien (son muet, micro coupé) n'est pas appliqué
    { const keep = editedDuration(duration, r); const spoken = (words ?? []).filter((w) => /[\p{L}\p{N}]/u.test(w.text)).length;
      if (duration > 4 && (keep < 1.5 || (spoken < 3 && keep < duration * 0.25))) {
      refresh(); toast(`Rien n'a été coupé : le nettoyage ne garderait que ${keep.toFixed(1).replace(".", ",")} s sur ${Math.round(duration)} s. Aucune parole nette détectée — micro coupé ou trop loin ?`, 8000); return false; } } // miettes entre deux coupes (< 0,15 s, sans mot) : coupées aussi
    const before = session.editedDuration; session.addCuts(r); commit();
    toast(`✨ ${r.length} défaut(s) supprimé(s) (−${(before - session.editedDuration).toFixed(1)} s)${takeInfo ? " · " + takeSummary() : ""}. ↶ pour annuler.`, 6000);
  }

  /** Zooms dynamiques (« punch-in ») : le zoom alterne 1× / 1,12× à chaque raccord et à chaque fin de phrase, avec au moins
   *  1,2 s (temps monté) entre deux changements : masque les sauts d'image sans effet stroboscopique quand les coupes sont serrées. */
  let zCache: { cuts: Range[]; words: Word[] | null; at: number[] } | null = null;
  function zoomTimes(): number[] {
    if (zCache && zCache.cuts === session.cuts && zCache.words === words) return zCache.at;
    const cand = session.cuts.map((c) => c.end);
    if (words) for (let i = 0; i + 1 < words.length; i++) if (/[.!?…]$/.test(words[i].text) && !inCut((words[i].end + words[i + 1].start) / 2)) cand.push(words[i + 1].start);
    cand.sort((a, b) => a - b); const at: number[] = []; let last = 0;
    for (const t of cand) { if (t >= duration - 0.3) continue; const e = sourceToEdited(t, duration, session.cuts); if (e - last >= 1.2) { at.push(t); last = e; } }
    zCache = { cuts: session.cuts, words, at }; return at;
  }
  function zoomAt(t: number): number {
    const at = zoomTimes(); let lo = 0, hi = at.length;
    while (lo < hi) { const m = (lo + hi) >> 1; if (at[m] <= t) lo = m + 1; else hi = m; }
    return lo % 2 ? 1.12 : 1;
  }

  /** Écoute comparée : 6 s à partir de la tête de lecture, son d'origine puis voix studio. */
  /** Miniature : image à la tête de lecture, assombrie en bas, grand titre sur 2–3 lignes (blanc / jaune, contour noir), légèrement penché. */
  async function thumbnail(text: string): Promise<Blob> {
    const W = 1080, H = 1920, c = document.createElement("canvas"); c.width = W; c.height = H;
    const g = c.getContext("2d")!, vw = video.videoWidth || W, vh = video.videoHeight || H, k = Math.max(W / vw, H / vh); g.drawImage(video, (W - vw * k) / 2, (H - vh * k) / 2, vw * k, vh * k);
    const gr = g.createLinearGradient(0, H * 0.45, 0, H); gr.addColorStop(0, "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(0,0,0,.88)"); g.fillStyle = gr; g.fillRect(0, H * 0.45, W, H * 0.55);
    await document.fonts?.ready;
    let fs = W * 0.13; const FONT = "'Inter Variable', system-ui, sans-serif", T = text.toUpperCase();
    const wrapL = () => { g.font = `900 ${fs}px ${FONT}`; const out: string[] = []; let l = ""; for (const w of T.split(/\s+/)) { const tr = l ? l + " " + w : w; if (l && g.measureText(tr).width > W * 0.88) { out.push(l); l = w; } else l = tr; } if (l) out.push(l); return out; };
    let lines = wrapL(); while (lines.length > 3 && fs > W * 0.07) { fs *= 0.9; lines = wrapL(); }
    g.save(); g.translate(W / 2, H * 0.68); g.rotate(-0.035); // dans le recadrage 3:4 de la grille du profil TikTok g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round";
    const lh = fs * 1.05, top = -((lines.length - 1) * lh) / 2;
    lines.forEach((l, i) => { g.lineWidth = fs * 0.2; g.strokeStyle = "#000"; g.strokeText(l, 0, top + i * lh); g.fillStyle = i % 2 ? "#ffd60a" : "#fff"; g.fillText(l, 0, top + i * lh); });
    g.restore();
    return new Promise((r) => c.toBlob((b) => r(b!), "image/png"));
  }
  /** Textes de publication : Gemini Nano sur le téléphone si possible, sinon version locale. */
  async function publishText() {
    if (!words) { toast("Transcrivez d’abord la vidéo (onglet Texte).", 3000); return; }
    video.pause();
    const W = await import("../core/writer.ts"), N = await import("../native.ts");
    const cutW = (w: Word) => { const m = (w.start + w.end) / 2; return session.cuts.some((c) => m >= c.start && m < c.end); };
    const text = words.filter((w) => !cutW(w)).map((w) => w.text).join(" ");
    const m = document.createElement("div"); m.className = "modal";
    m.innerHTML = `<div class="card" style="max-height:80vh;overflow:auto"><b>Publication</b><p data-r="pst">Rédaction sur votre téléphone…</p><div data-r="pres"></div>
      <div class="row" style="padding:0"><button class="ib" data-x="again" hidden>↻ Autres idées</button><button class="ib" data-x="ok">Fermer</button></div></div>`;
    root.appendChild(m);
    const st = m.querySelector<HTMLElement>("[data-r=pst]")!, res = m.querySelector<HTMLElement>("[data-r=pres]")!;
    let temp = 0.6;
    const show = (d: import("../core/writer.ts").Draft) => { lastDraft = d;
      const row = (label: string, v: string) => v ? `<div class="sg" style="margin:6px 0"><div class="t"><b>${label}</b><div style="white-space:pre-wrap">${esc(v)}</div></div><button class="ib" data-copy="${esc(v)}">Copier</button></div>` : "";
      const all = [d.description, d.hashtags.join(" ")].filter(Boolean).join(" ").trim();
      st.textContent = d.by === "ia" ? "Rédigé par Gemini Nano, sur votre téléphone." : "Version simple (l’IA de Google n’est pas disponible sur cet appareil).";
      res.innerHTML = row("Légende TikTok", d.description) + d.titles.map((t, i) => row(`Texte de couverture ${i + 1}`, t)).join("") + row("Hashtags", d.hashtags.join(" "))
        + row("Accroche (à dire en premier)", d.hook)
        + (d.hook && findPhrase(words!, d.hook).length ? `<div class="row" style="padding:0 0 6px"><button class="ib ${hook ? "go" : ""}" data-x="hook" data-v="${esc(d.hook)}">${hook ? "✓ Accroche en ouverture (toucher pour retirer)" : "🎣 Rejouer cette phrase en ouverture"}</button></div>` : "")
        + `<div class="row" style="padding:6px 0 0"><button class="ib" data-x="thumb" data-v="${esc(d.titles[0] ?? "")}">🖼 Couverture TikTok avec ce texte</button></div>`
        + `<div class="row" style="padding:6px 0 0"><button class="ib go" data-copy="${esc(all)}">Copier légende + hashtags</button>${N.isNative() ? `<button class="ib" data-x="share" data-v="${esc(all)}">Partager</button>` : ""}</div>`;
      m.querySelector<HTMLElement>("[data-x=again]")!.hidden = d.by !== "ia";
    };
    const run = async () => {
      if (N.isNative()) try {
        let s = (await N.Writer.status()).status;
        if (s === 1 || s === 2) { st.textContent = "Préparation de l’IA de Google (une seule fois)…"; const h = await N.Writer.addListener("progress", (e: any) => (st.textContent = `Téléchargement de l’IA : ${Math.round(e.p * 100)} %`)); try { await N.Writer.download(); s = 3; } finally { h.remove(); } }
        if (s === 3) { st.textContent = "Rédaction par Gemini Nano…"; const r = await N.Writer.generate({ prompt: W.buildPrompt(text), temperature: temp, maxTokens: 300 }); const d = W.parseDraft(r.text || ""); if (d) return show(d); }
      } catch (e: any) { console.warn("Gemini Nano", e?.message ?? e); }
      show(W.localDraft(text));
    };
    m.addEventListener("click", async (e) => {
      const t = e.target as HTMLElement, c = t.closest<HTMLElement>("[data-copy]"), x = t.closest<HTMLElement>("[data-x]")?.dataset.x;
      if (c) { try { await navigator.clipboard.writeText(c.dataset.copy!); toast("Copié.", 1200); } catch { toast("Copie impossible.", 2000); } }
      else if (x === "ok") m.remove();
      else if (x === "thumb") {
        const ttl = prompt("Texte de la miniature (court, percutant) :", t.closest<HTMLElement>("[data-x]")!.dataset.v ?? "")?.trim(); if (!ttl) return;
        const blob = await thumbnail(ttl), name = `green-studio-miniature-${new Date().toISOString().slice(0, 16).replace(/[:T]/g, "-")}.png`;
        try { if (N.isNative()) { await N.saveToGallery(blob, name); toast("🖼 Miniature enregistrée dans la Galerie (Images › Green Studio).", 3000); }
          else { const u = URL.createObjectURL(blob), aa = document.createElement("a"); aa.href = u; aa.download = name; aa.click(); setTimeout(() => URL.revokeObjectURL(u), 30000); } }
        catch (err: any) { toast("Miniature impossible : " + (err?.message ?? err), 5000); }
      }
      else if (x === "hook") {
        const b = t.closest<HTMLElement>("[data-x]")!, f = findPhrase(words!, b.dataset.v!)[0];
        if (hook) hook = null; else if (f) hook = { start: Math.max(0, words![f[0]].start - 0.05), end: Math.min(duration, words![f[1]].end + 0.2) };
        b.classList.toggle("go", !!hook); b.textContent = hook ? "✓ Accroche en ouverture (toucher pour retirer)" : "🎣 Rejouer cette phrase en ouverture"; commit();
      }
      else if (x === "again") { temp = Math.min(1, temp + 0.2); res.innerHTML = ""; run(); }
      else if (x === "share") N.shareCaption(t.closest<HTMLElement>("[data-x]")!.dataset.v!).catch(() => {});
    });
    run();
  }
  async function voiceAB() {
    video.pause();
    const m = document.createElement("div"); m.className = "modal";
    m.innerHTML = `<div class="card"><b>Voix studio</b><p data-r="vs">Préparation de l’extrait…</p>
      <div class="row" style="padding:0"><button class="ib" data-x="a" disabled>▶ Avant</button><button class="ib go" data-x="b" disabled>▶ Voix studio</button></div>
      <label class="opt"><input type="checkbox" data-x="on" ${voice ? "checked" : ""}> Appliquer à l’export</label>
      <div class="row" style="padding:0"><button class="ib" data-x="ok">Fermer</button></div></div>`;
    root.appendChild(m);
    const info = m.querySelector<HTMLElement>("[data-r=vs]")!; let ctx: AudioContext | null = null, node: AudioBufferSourceNode | null = null;
    const close = () => { node?.stop(); ctx?.close(); m.remove(); };
    m.querySelector<HTMLElement>("[data-x=ok]")!.onclick = close;
    m.querySelector<HTMLInputElement>("[data-x=on]")!.onchange = (e) => { voice = (e.target as HTMLInputElement).checked; save(); };
    try {
      const start = Math.max(0, Math.min(video.currentTime, duration - 6)), { pcm, sr } = await extractClip(o.file, start, 6);
      const v = new StudioVoice(sr, await loadDenoiser()), y = new Float32Array(pcm.length); let k = 0;
      for (const part of [v.process(pcm), v.flush()]) { y.set(part.subarray(0, y.length - k), k); k += part.length; }
      ctx = new AudioContext({ sampleRate: sr });
      const buf = (x: Float32Array) => { const b = ctx!.createBuffer(1, x.length, sr); b.getChannelData(0).set(x); return b; };
      const A = buf(pcm), B = buf(y);
      const play = (b: AudioBuffer) => { node?.stop(); node = ctx!.createBufferSource(); node.buffer = b; node.connect(ctx!.destination); node.start(); };
      m.querySelector<HTMLButtonElement>("[data-x=a]")!.onclick = () => play(A);
      m.querySelector<HTMLButtonElement>("[data-x=b]")!.onclick = () => play(B);
      m.querySelectorAll<HTMLButtonElement>("[data-x=a],[data-x=b]").forEach((b) => (b.disabled = false));
      info.textContent = `Extrait de ${fmt(start)} à ${fmt(start + 6)}. Écoutez au casque : bruit de fond retiré, voix plus nette et régulière.${v.denoising ? "" : " (Débruitage disponible seulement à 48 kHz : égaliseur et compresseur appliqués.)"}`;
    } catch (e: any) { info.textContent = "Écoute impossible : " + (e?.message ?? e); }
  }

  /* ---------- Export ---------- */
  /** Options d'export (mémorisées), puis lancement. */
  const TRANS: [Transition, string][] = [["none", "Aucun"], ["punch", "Coup de zoom"], ["flash", "Flash blanc"], ["whip", "Glissé"]];
  let trans = ((): Transition => { try { return (localStorage.getItem("gs.trans") as Transition) || "none"; } catch { return "none"; } })();
  const aspect: Aspect = "9:16"; // TikTok : toujours en vertical (une vidéo horizontale est posée sur un fond flouté)
  function doExport() {
    video.pause();
    const m = document.createElement("div"); m.className = "modal";
    const cc = !words ? "aucun (pas de transcription)" : style.preset === "none" ? "désactivés" : PRESETS[style.preset] + (capLang === "en" ? (enWords ? " · anglais" : " · anglais (traduction pas prête : français)") : "");
    m.innerHTML = `<div class="card"><b>Exporter pour TikTok</b><p>${fmt(session.editedDuration)} · ${session.cuts.length} coupe(s) · 9:16 · MP4 H.264${session.editedDuration > 60 ? " · plus d’1 min : pensez à une accroche forte" : ""}</p>
      <div class="opt">Sous-titres : ${esc(cc)} ${words ? `<button class="ib" data-x="cc">Modifier</button>` : ""}</div>
      <label class="opt"><input type="checkbox" data-x="zooms" ${zooms ? "checked" : ""}> Zooms dynamiques (à chaque coupe et fin de phrase)</label>
      <label class="opt"><input type="checkbox" data-x="voice" ${voice ? "checked" : ""}> Voix studio (bruit, écho, voix plus claire)</label>
      <label class="opt"><input type="checkbox" data-x="norm" ${norm ? "checked" : ""}> Volume optimisé pour les réseaux (≈ −14 LUFS)</label>
      <label class="opt"><input type="checkbox" data-x="q720" ${q720 ? "checked" : ""}> 720p (envoi plus rapide, TikTok préfère 1080p)</label>
      <label class="opt"><input type="checkbox" data-x="sfx" ${sfxOn ? "checked" : ""}> Habillage sonore (whoosh sur les images, sons discrets sur les titres)</label>
      <label class="opt"><input type="checkbox" data-x="prog" ${prog ? "checked" : ""}> Barre de progression en haut (on reste jusqu’au bout)</label>
      <div class="opt col">Look <div class="chips">${LOOKS_UI.map(([k, l]) => `<button class="ib" data-lk="${k}" aria-pressed="${look === k}">${l}</button>`).join("")}</div></div>
      <div class="opt col">Effet aux coupes <div class="chips">${TRANS.map(([k, l]) => `<button class="ib" data-tr="${k}" aria-pressed="${trans === k}">${l}</button>`).join("")}</div></div>

      <div class="row" style="padding:0"><button class="ib go" data-x="run">Exporter</button><button class="ib" data-x="no">Annuler</button></div></div>`;
    root.appendChild(m);
    m.addEventListener("click", (e) => { const b = (e.target as HTMLElement).closest<HTMLElement>("[data-tr],[data-lk]"); if (!b) return;
      const at = b.dataset.tr ? "data-tr" : "data-lk"; m.querySelectorAll(`[${at}]`).forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      if (b.dataset.tr) trans = b.dataset.tr as Transition; else look = b.dataset.lk as Look; });
    m.querySelector<HTMLElement>("[data-x=no]")!.onclick = () => m.remove();
    const ccb = m.querySelector<HTMLElement>("[data-x=cc]"); if (ccb) ccb.onclick = () => { m.remove(); tab = "cc"; body.innerHTML = ""; refresh(); };
    m.querySelector<HTMLElement>("[data-x=run]")!.onclick = () => {
      norm = m.querySelector<HTMLInputElement>("[data-x=norm]")!.checked; voice = m.querySelector<HTMLInputElement>("[data-x=voice]")!.checked; zooms = m.querySelector<HTMLInputElement>("[data-x=zooms]")!.checked; q720 = m.querySelector<HTMLInputElement>("[data-x=q720]")!.checked; prog = m.querySelector<HTMLInputElement>("[data-x=prog]")!.checked; sfxOn = m.querySelector<HTMLInputElement>("[data-x=sfx]")!.checked; try { localStorage.setItem("gs.sfx", sfxOn ? "1" : "0"); localStorage.setItem("gs.trans", trans); localStorage.setItem("gs.look", look); localStorage.setItem("gs.prog", prog ? "1" : "0"); } catch { /* */ } save(); m.remove(); runExport();
    };
  }
  async function runExport(auto = false) {
    const m = document.createElement("div"); m.className = "modal";
    m.innerHTML = `<div class="card"><b>Export</b><div class="bar"><i></i></div><p data-r="ep">Préparation…</p>
      <div class="row" style="padding:0"><button class="ib" data-x="cancel">Annuler</button></div></div>`;
    root.appendChild(m);
    const ac = new AbortController(), bar = m.querySelector<HTMLElement>(".bar i")!, ep = m.querySelector<HTMLElement>("[data-r=ep]")!;
    m.querySelector<HTMLElement>("[data-x=cancel]")!.onclick = () => { ac.abort(); m.remove(); };
    const t0 = performance.now(), onProgress = (p: number) => { bar.style.width = Math.round(p * 100) + "%"; ep.textContent = `${Math.round(p * 100)} %`; };
    try {
      let blob: Blob, ext: string, how: string;
      try {
        if (!webCodecsAvailable()) throw new Error("WebCodecs indisponible");
        let gain = 1; if (norm) { await audioP; if (pcm) gain = loudnessGain(pcm, 16000, session.kept); }
        const captions = words && style.preset !== "none" ? { lines, style } : null;
        const r = await exportEdited(o.file, session.cuts, { onProgress, signal: ac.signal, gain, captions, maxHeight: q720 ? 1280 : 0, voice, zoom: zooms ? zoomAt : null, intro: hook && !inCut((hook.start + hook.end) / 2) ? hook : null, freezes: freezes.filter((f) => !inCut(f.at)), transition: trans, aspect, progress: prog, look, sfx: sfxOn,
          dress: overlays.length || titles.length || marks.length ? { overlays, titles, marks, images: new Map([...ovSrc].filter(([, e]) => e.img).map(([id, e]) => [id, e.img!])), videos: new Map([...ovSrc].filter(([, e]) => !e.img).map(([id, e]) => [id, e.blob])) } : null }); blob = r.blob; ext = r.ext; how = `${r.video.toUpperCase()}${r.audio ? " + " + r.audio.toUpperCase() : ""}`;
      } catch (e: any) {
        if (e?.name === "AbortError") throw e;
        console.warn("Export rapide impossible, repli temps réel", e); ep.textContent = "Export en temps réel (plus lent)…";
        (window as any).gsLog?.("warn", "export rapide impossible → temps réel : " + (e?.message ?? e));
        blob = await exportRealtime(video, duration, session.cuts, onProgress, ac.signal); ext = blob.type.includes("mp4") ? "mp4" : "webm";
        how = "temps réel" + (words && style.preset !== "none" ? " · sans sous-titres (navigateur non compatible)" : "");
      }
      (window as any).gsLog?.("info", `export ${how} : ${fmt(session.editedDuration)} de vidéo en ${((performance.now() - t0) / 1000).toFixed(1)} s, ${(blob.size / 1e6).toFixed(1)} Mo`);
      const name = `green-studio-montage-${new Date().toISOString().slice(0, 16).replace(/[:T]/g, "-")}.${ext}`, href = URL.createObjectURL(blob);
      const file = new File([blob], name, { type: blob.type });
      const canShare = !!navigator.canShare?.({ files: [file] });
      m.querySelector(".card")!.innerHTML = `<b>Export terminé ✓</b><p>${(blob.size / 1e6).toFixed(1)} Mo · ${fmt(session.editedDuration)} · ${how} · ${((performance.now() - t0) / 1000).toFixed(1)} s</p>
        <div class="row" style="padding:0">${o.save ? `<button class="ib go" data-x="save">Enregistrer dans la Galerie</button>` : `<a class="ib go" href="${href}" download="${name}">Télécharger</a>`}${o.share || canShare ? `<button class="ib" data-x="share">Partager…</button>` : ""}<button class="ib" data-x="ok">Fermer</button></div>
        <div class="row" style="padding:6px 0 0"><button class="ib tt" data-x="tiktok">♪ Publier sur TikTok</button></div><p data-r="ttcap" style="font-size:12px"></p>`;
      const tt = m.querySelector<HTMLElement>("[data-x=tiktok]")!;
      tt.onclick = async () => {
        const cap = await tiktokCaption(); try { await navigator.clipboard.writeText(cap); } catch { /* */ }
        m.querySelector<HTMLElement>("[data-r=ttcap]")!.textContent = "Légende copiée : appuyez longuement dans le champ de description de TikTok puis « Coller ». " + cap;
        const N = await import("../native.ts");
        if (N.isNative()) { toast("Ouverture de TikTok…", 60000); N.shareToTikTok(blob, name, cap).then((r: string) => toast(r === "tiktok" ? "Légende copiée ✓ — collez-la dans TikTok." : "TikTok introuvable : choisissez l’appli dans la liste. Légende copiée.", 4000)).catch((e: any) => toast("Partage impossible : " + (e?.message ?? e), 5000)); }
        else (canShare ? navigator.share({ files: [file], text: cap }) : Promise.reject(new Error("partage indisponible"))).catch(() => toast("Légende copiée. Téléchargez la vidéo puis publiez-la dans TikTok.", 4000));
      };
      m.querySelector<HTMLElement>("[data-x=ok]")!.onclick = () => { URL.revokeObjectURL(href); m.remove(); };
      const sh = m.querySelector<HTMLElement>("[data-x=share]");
      if (sh) sh.onclick = () => (o.share ? o.share(blob, name) : navigator.share({ files: [file], title: "Green Studio" })).catch((e: any) => toast("Partage impossible : " + (e?.message ?? e), 5000));
      const sv = m.querySelector<HTMLButtonElement>("[data-x=save]");
      if (sv) sv.onclick = () => { sv.disabled = true; o.save!(blob, name).then(() => (sv.textContent = "✓ Enregistrée")).catch((e: any) => { sv.disabled = false; toast("Échec de l’enregistrement : " + (e?.message ?? e), 6000); }); };
      if (auto) { // express : enregistrée tout de suite, il ne reste qu'à partager
        if (sv) sv.click(); else m.querySelector<HTMLAnchorElement>("a[download]")?.click();
        m.querySelector(".card b")!.textContent = "⚡ Vidéo prête ✓";
        if (xp().publish) setTimeout(() => tt.click(), 600); // Express : direction TikTok
      }
    } catch (e: any) {
      if (e?.name === "AbortError") { toast("Export annulé.", 2000); return; }
      m.querySelector(".card")!.innerHTML = `<b>Export impossible</b><p class="error">${esc(e?.message ?? String(e))}</p><button class="ib" data-x="ok">Fermer</button>`;
      m.querySelector<HTMLElement>("[data-x=ok]")!.onclick = () => m.remove();
    }
  }

  /** Légende TikTok : celle de Publication si déjà rédigée, sinon version locale à partir du texte gardé. */
  let lastDraft: import("../core/writer.ts").Draft | null = null;
  async function tiktokCaption(): Promise<string> {
    const W = await import("../core/writer.ts"), d = lastDraft ?? W.localDraft(keptWords().map((w) => w.text).join(" "));
    return [d.description, d.hashtags.join(" ")].filter(Boolean).join(" ").trim();
  }
  /* ---------- Actions ---------- */
  const commit = () => { save(); refresh(); };
  function close() {
    closed = true; ctl.abort(); cancelAnimationFrame(raf); worker?.terminate(); trWorker?.terminate();
    for (const e of ovSrc.values()) { e.img?.close(); if (e.vid) { e.vid.pause(); URL.revokeObjectURL(e.vid.src); } } for (const v of [video, spare]) { v.pause(); v.removeAttribute("src"); v.load(); }
    URL.revokeObjectURL(url); removeEventListener("keydown", onKey); root.remove(); o.onClose?.();
  }
  root.addEventListener("click", async (e) => {
    const t = e.target as HTMLElement, a = t.closest<HTMLElement>("[data-a]")?.dataset.a, tb = t.closest<HTMLElement>("[data-tab]")?.dataset.tab;
    if (tb) { tab = tb as typeof tab; body.innerHTML = ""; refresh(); body.scrollTop = 0; return; }
    const wi = t.closest<HTMLElement>(".tx span")?.dataset.i;
    if (wi != null && words) {
      const i = +wi;
      if (!sel) sel = { anchor: i, a: i, b: i };
      else if (sel.a === sel.b && sel.a === i) sel = null;
      else sel = { anchor: sel.anchor, a: Math.min(sel.anchor, i), b: Math.max(sel.anchor, i) };
      if (sel) seek(words[i].start); follow = true; refresh(); return;
    }
    const sid = t.closest<HTMLElement>("[data-s]")?.dataset.s, sg = sid ? sugs.find((s) => s.id === sid) : undefined;
    switch (a) {
      case "close": close(); break;
      case "undo": if (session.undo()) commit(); break;
      case "redo": if (session.redo()) commit(); break;
      case "export": doExport(); break;
      case "play": if (fz) { fz = null; break; } if (video.paused) { stopAt = null; follow = true; if (video.currentTime >= duration - 0.05) video.currentTime = 0; video.play().catch(() => {}); } else video.pause(); break;
      case "zin": case "zout": case "fit": case "split": case "del": case "rest": derush(a); break;
      case "grow": root.classList.toggle("big"); try { localStorage.setItem("gs.qeBig", root.classList.contains("big") ? "1" : "0"); } catch { /* */ } break;
      case "transcribe": transcribe(); break;
      case "preset": style = { ...style, preset: t.closest<HTMLElement>("[data-v]")!.dataset.v as CaptionPreset }; save();
        root.querySelectorAll<HTMLElement>("[data-a=preset]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.v === style.preset))); break;
      case "fixSel": if (sel && words && sel.a === sel.b) { const v = prompt("Corriger le mot :", words[sel.a].text)?.trim();
        if (v) { const old = words[sel.a].text.replace(/[.,!?…;:]+$/, ""), nv = v.replace(/[.,!?…;:]+$/, "");
          if (old.length >= 3 && nv && old.toLowerCase() !== nv.toLowerCase() && confirm(`Toujours corriger « ${old} » en « ${nv} » dans vos prochaines vidéos ?`)) setDict([...myDict().filter((d) => d.from.toLowerCase() !== old.toLowerCase()), { from: old, to: nv }]);
          words[sel.a] = { ...words[sel.a], text: v }; const sp = body.querySelector<HTMLElement>(`.tx span[data-i="${sel.a}"]`); if (sp) sp.textContent = v; sugs = suggest(words); sel = null; commit(); } } break;
      case "trim": trimEdges(); break;
      case "voiceAB": voiceAB(); break;
      case "pub": publishText(); break;
      case "zooms": zooms = (t as HTMLInputElement).checked; save(); break;
      case "lang": capLang = t.closest<HTMLElement>("[data-v]")!.dataset.v as "fr" | "en"; save(); body.innerHTML = ""; refresh(); if (capLang === "en" && !enWords) translateEN(); break;
      case "retr": enWords = null; save(); body.innerHTML = ""; refresh(); translateEN(); break;
      case "bankAdd": q<HTMLInputElement>("[data-r=bankFile]").click(); break;
      case "bankDel": { const id = t.closest<HTMLElement>("[data-v]")!.dataset.v!; setBank(myBank().filter((b) => b.id !== id)); body.innerHTML = ""; refresh(); break; }
      case "bankAuto": if (!words) toast("Transcrivez d’abord la vidéo (onglet Texte).", 3000);
        else autoPlace().then((n) => { body.innerHTML = ""; refresh(); toast(n ? `${n} image(s) placée(s).` : "Aucun de vos mots-clés n’est dit dans cette vidéo.", 3000); }); break;
      case "dictAdd": { const from = prompt("Mot ou expression mal écrit par la transcription (ex. « korvak ») :")?.trim(); if (!from) break;
        const to = prompt(`Bonne écriture de « ${from} » :`)?.trim(); if (!to) break;
        setDict([...myDict().filter((d) => d.from.toLowerCase() !== from.toLowerCase()), { from, to }]); redict(); break; }
      case "dictDel": { const l = myDict(); l.splice(+t.closest<HTMLElement>("[data-v]")!.dataset.v!, 1); setDict(l); redict(); break; }
      case "rhythm": { const v = t.closest<HTMLElement>("[data-v]")!.dataset.v!; try { localStorage.setItem("gs.rhythm", v); } catch { /* */ } if (words) sugs = suggest(words); body.innerHTML = ""; refresh();
        toast(`Rythme ${RHYTHM[v as Rhythm].label} : touchez « Tout supprimer » pour l’appliquer.`, 2500); break; }
      case "ticAdd": { const v = prompt("Votre tic (ex. « tu vois », « en mode ») :")?.trim().toLowerCase(); if (!v) break; setTics([...new Set([...myTics(), v])]); retic(); break; }
      case "ticDel": { const v = t.closest<HTMLElement>("[data-v]")!.dataset.v!; setTics(myTics().filter((x) => x !== v)); retic(); break; }
      case "tplSave": { const name = prompt("Nom du modèle (ex. « Mon émission ») :", "Mon émission")?.trim(); if (!name) break;
        const intro = titles.find((x) => x.start < 1.5); const l = loadTpls().filter((x) => x.name !== name);
        const tp: Template = { id: "t" + Date.now().toString(36), name, rhythm: myRhythm(), lang: capLang, style, zooms, voice, norm, q720, intro: intro ? { text: intro.text, sub: intro.sub } : undefined };
        l.push(tp); saveTpls(l); if (!autoTplId()) try { localStorage.setItem("gs.tplAuto", tp.id); } catch { /* */ }
        toast(`Modèle « ${name} » enregistré${intro ? " (avec bandeau d’ouverture)" : ""}.`, 2500); body.innerHTML = ""; renderCC(); break; }
      case "tplUse": { const tp = loadTpls().find((x) => x.id === t.closest<HTMLElement>("[data-v]")?.dataset.v); if (!tp) break;
        applyTpl(tp); commit(); body.innerHTML = ""; renderCC(); toast(`Modèle « ${tp.name} » appliqué.`, 2000); break; }
      case "tplDel": { const l = loadTpls(); const name = prompt("Nom du modèle à supprimer :\n" + l.map((x) => "• " + x.name).join("\n"))?.trim(); if (!name) break;
        const r = l.filter((x) => x.name !== name); if (r.length === l.length) { toast("Aucun modèle de ce nom.", 2000); break; }
        saveTpls(r); body.innerHTML = ""; renderCC(); break; }
      case "ins": q<HTMLInputElement>("[data-r=ovFile]").click(); break;
      case "title": addTitle(); break;
      case "chapter": addTitle("chapter"); break;
      case "timeline": addTitle("timeline"); break;
      case "rank": addTitle("rank"); break;
      case "term": addTitle("term"); break;
      case "graph": addTitle("graph"); break;
      case "power": addTitle("power"); break;
      case "multiverse": addTitle("multiverse"); break;
      case "number": addTitle("number"); break;
      case "spoiler": { addTitle("spoiler"); const sp = titles.find((x) => x.kind === "spoiler" && Math.abs(x.start - video.currentTime) < 0.05); if (sp && video.currentTime > 3) toast("Astuce : l’alerte spoiler marche mieux dans les 2 premières secondes.", 3500); break; }
      case "series": { const n = titles.length; addTitle("series"); const se = titles.length > n ? titles.find((x) => x.kind === "series" && !x.id.startsWith("auto")) : null; if (se && se.start < duration - 6) toast("Astuce : la fin de série se place à la fin de la vidéo (bouton « Ici » à la fin).", 3500); break; }
      case "branch": addTitle("branch"); break;
      case "recap": addTitle("recap"); break;
      case "tag": addTitle("tag"); break;
      case "question": addTitle("question"); break;
      case "hookText": { const h = words ? hookCheck(words, session.cuts, duration) : null, first = words ? keptWords().slice(0, 7).map((w) => w.text).join(" ").replace(/[,.…]+$/, "") : "";
        const v = prompt("Texte d’accroche (affiché en géant au début, 6 mots max) :", h?.candidates[0]?.split(/\s+/).slice(0, 7).join(" ") ?? first)?.trim(); if (v) addTitle("hook", v); break; }
      case "hookUse": { const f = findPhrase(words!, t.dataset.v!)[0]; if (!f) break; hook = { start: Math.max(0, words![f[0]].start - 0.05), end: Math.min(duration, words![f[1]].end + 0.2) }; commit(); toast("Cette phrase ouvrira la vidéo (rejouée au début).", 2500); break; }
      case "leadCut": { const k = keptWords()[0]; if (k && k.start > 0.3) { session.addCut({ start: 0, end: Math.max(0, k.start - 0.08) }); commit(); toast("Blanc du début coupé.", 1800); } break; }
      case "loopEnd": { const k = keptWords(); if (!k.length) break; const a = Math.max(0, k[0].start - 0.04), b = Math.min(duration, k[k.length - 1].end + 0.06);
        if (a > 0.05) session.addCut({ start: 0, end: a }); if (b < duration - 0.05) session.addCut({ start: b, end: duration });
        commit(); toast("Fin en boucle : la vidéo s’arrête net sur le dernier mot et repart sans blanc. Astuce : finissez par une phrase qui s’enchaîne avec la première.", 6000); break; }
      case "gapGo": seek(+t.dataset.v! + 0.2); break;
      case "spokenAll": { const n = placeSpoken(); body.innerHTML = ""; commit(); toast(`${n} élément(s) placé(s). Retouchez le texte dans la liste si besoin.`, 3000); break; }
      case "review": reviewStart(); break;
      case "revUndo": case "revNext": case "revAgain": case "revStop": reviewAct(a); break;
      case "safe": safeOn = !safeOn; try { localStorage.setItem("gs.safe", safeOn ? "1" : "0"); } catch { /* */ } body.innerHTML = ""; refresh(); drawCC(); break;
      case "ocut": { const ov = overlays.find((x) => x.id === t.closest<HTMLElement>("[data-o]")?.dataset.o), img = ov ? ovSrc.get(ov.src ?? ov.id)?.img : null; if (!ov || !img) break;
        const { panelTarget } = await import("../core/panels.ts"), { detectPanelsSmart } = await import("../core/panelsml.ts");
        toast("Analyse des cases…", 60000); const pn = await detectPanelsSmart(img, img.width, img.height); // IA + bordures
        if (pn.length < 2) { toast("Aucune gouttière trouvée : cette image n’a pas de cases séparées.", 3500); break; }
        delete ov.zoom; ov.path = pn.slice(0, 8).map((p) => panelTarget(p, img.width, img.height, ovAspect(ov)));
        const need = pathDuration(ov.path.length); if (ov.end - ov.start < need) ov.end = Math.min(duration, ov.start + need);
        body.innerHTML = ""; commit(); toast(`✂ ${ov.path.length} cases : parcours créé (page entière, puis chaque case).`, 3000); break; }
      case "charAdd": { const n = prompt("Nom du personnage (ex. « Venom ») :")?.trim(); if (!n) break; const l = myChars(); l.push({ name: n, color: PALETTE[l.length % PALETTE.length] }); saveChars(l); body.innerHTML = ""; refresh(); break; }
      case "charCol": { const l = myChars(), i = +t.closest<HTMLElement>("[data-v]")!.dataset.v!; if (!l[i]) break; l[i].color = PALETTE[(PALETTE.indexOf(l[i].color) + 1) % PALETTE.length]; saveChars(l); body.innerHTML = ""; refresh(); break; }
      case "charDel": { const l = myChars(); l.splice(+t.closest<HTMLElement>("[data-v]")!.dataset.v!, 1); saveChars(l); body.innerHTML = ""; refresh(); break; }
      case "omore": { const inp = q<HTMLInputElement>("[data-r=moreFile]"); inp.value = ""; inp.dataset.o = t.closest<HTMLElement>("[data-o]")?.dataset.o ?? ""; inp.click(); break; }
      case "olabel": { const ov = overlays.find((x) => x.id === t.closest<HTMLElement>("[data-o]")?.dataset.o); if (!ov) break;
        const v = prompt("Nom affiché avec l’image (personnage, artefact, dimension) — vide pour retirer :", ov.label ?? ""); if (v == null) break; if (v.trim()) ov.label = v.trim(); else delete ov.label; body.innerHTML = ""; commit(); break; }
      case "oanim": case "owith": case "olabels": {
        const ov = overlays.find((x) => x.id === t.closest<HTMLElement>("[data-o]")?.dataset.o); if (!ov) break;
        if (a === "oanim") { const v = t.dataset.v as OverlayAnim; if (v === "none") delete ov.anim; else ov.anim = v; if (video.paused) { seek(Math.max(0, ov.start - 0.3)); video.play().catch(() => {}); stopAt = Math.min(duration, ov.start + 1.6); } }
        if (a === "olabels") { const l = prompt("Étiquettes (gauche / droite) :", (ov.labels ?? ["Avant", "Après"]).join(" / ")); if (l == null) break; const [x, y] = l.split("/").map((z) => z.trim()); ov.labels = [x ?? "", y ?? ""]; }
        if (a === "owith") { const inp = q<HTMLInputElement>("[data-r=withFile]"); inp.value = ""; inp.dataset.o = ov.id; inp.click(); break; }
        body.innerHTML = ""; commit(); break; }
      case "annot": case "sfx": { video.pause(); fz = null; if (!video.videoWidth) break;
        const m = await markPick(a === "sfx" ? "sfx" : "draw"); if (!m) break;
        marks = [...marks, m].sort((x, y) => x.start - y.start); body.innerHTML = ""; commit(); toast(a === "sfx" ? "💥 Onomatopée ajoutée." : "✏️ Annotation ajoutée (2,5 s).", 2000); break; }
      case "sfxAuto": { if (!words) break; const add = sfxFromWords(words, (x) => !!inCut(x)).filter((m) => !marks.some((k) => Math.abs(k.start - m.start) < 0.5));
        marks = [...marks, ...add].sort((x, y) => x.start - y.start); body.innerHTML = ""; commit(); toast(`💥 ${add.length} onomatopée(s) placée(s) sur vos mots.`, 2500); break; }
      case "mminus": case "mplus": case "mhere": case "mdel": {
        const m = marks.find((x) => x.id === t.closest<HTMLElement>("[data-mk]")?.dataset.mk); if (!m) break;
        if (a === "mminus") m.end = Math.max(m.start + 0.4, m.end - 0.5);
        if (a === "mplus") m.end = Math.min(duration, m.end + 0.5);
        if (a === "mhere") { const d = m.end - m.start; m.start = video.currentTime; m.end = Math.min(duration, m.start + d); }
        if (a === "mdel") marks = marks.filter((x) => x !== m);
        body.innerHTML = ""; commit(); break; }
      case "freezeAdd": { video.pause(); fz = null;
        if (!video.videoWidth) break;
        if (inCut(video.currentTime)) { toast("Placez la tête de lecture sur une partie gardée.", 2500); break; }
        const at0 = video.currentTime; await new Promise((r) => setTimeout(r, 60)); // image affichée avant le cadrage
        const zt0 = await zoomPick(video, video.videoWidth, video.videoHeight, video.videoWidth / video.videoHeight); if (zt0 === undefined) break; const zt = Array.isArray(zt0) ? zt0[0] : zt0;
        freezes = [...freezes.filter((f) => Math.abs(f.at - at0) > 0.05), { id: "fz" + Date.now().toString(36), at: at0, dur: 2, zoom: zt ?? undefined }].sort((a, b) => a.at - b.at);
        commit(); toast("⏸ Arrêt sur image ajouté (2 s). Réglez sa durée dans Habillage.", 3000); break; }
      case "fzoom": case "fminus": case "fplus": case "fhere": case "fdel": case "fplay": {
        const f = freezes.find((x) => x.id === t.closest<HTMLElement>("[data-fz]")?.dataset.fz); if (!f) break;
        if (a === "fminus") f.dur = Math.max(0.5, f.dur - 0.5);
        if (a === "fplus") f.dur = Math.min(8, f.dur + 0.5);
        if (a === "fhere") f.at = video.currentTime;
        if (a === "fdel") freezes = freezes.filter((x) => x !== f);
        if (a === "fplay") { seek(Math.max(0, f.at - 1)); video.play().catch(() => {}); break; }
        if (a === "fzoom") { video.pause(); seek(f.at); await new Promise((r) => { video.onseeked = r; setTimeout(r, 1500); });
          const zt = await zoomPick(video, video.videoWidth, video.videoHeight, video.videoWidth / video.videoHeight, f.zoom); if (zt === undefined) break; f.zoom = (Array.isArray(zt) ? zt[0] : zt) ?? undefined; }
        body.innerHTML = ""; commit(); break; }
      case "ofreeze": case "ozoom": {
        const ov = overlays.find((x) => x.id === t.closest<HTMLElement>("[data-o]")?.dataset.o); if (!ov) break;
        if (a === "ofreeze") {
          if (ov.freeze != null) delete ov.freeze;
          else { const d = video.currentTime - ov.start; if (d < 0 || d > ov.end - ov.start) { toast("Placez la tête de lecture pendant l’extrait, au moment à figer.", 3000); break; } ov.freeze = Math.max(0, d); }
        } else { video.pause(); const fr = await overlayFrame(ov); if (!fr || !fr.w) { toast("Image de l’extrait indisponible.", 2500); break; }
          const zt = await zoomPick(fr.src, fr.w, fr.h, ovAspect(ov), ov.zoom, true, ov.path ?? []); if (zt === undefined) break;
          delete ov.zoom; delete ov.path;
          if (Array.isArray(zt)) { ov.path = zt; const need = pathDuration(zt.length); if (ov.end - ov.start < need) { ov.end = Math.min(duration, ov.start + need); toast(`Parcours de ${zt.length} cases : extrait allongé à ${Math.round(ov.end - ov.start)} s.`, 3000); } }
          else if (zt) ov.zoom = zt; }
        body.innerHTML = ""; commit(); break; }
      case "omode": case "ominus": case "oplus": case "ohere": case "odel": {
        const id = t.closest<HTMLElement>("[data-o]")?.dataset.o, ov = overlays.find((x) => x.id === id); if (!ov) break;
        if (a === "omode") { ov.mode = t.closest<HTMLElement>("[data-v]")!.dataset.v as OverlayMode; if (ov.mode === "compare" && !ov.with) { const inp = q<HTMLInputElement>("[data-r=withFile]"); inp.dataset.o = ov.id; inp.click(); }
          if (ov.mode === "page" && !ov.more?.length) { const inp = q<HTMLInputElement>("[data-r=moreFile]"); inp.dataset.o = ov.id; inp.click(); } }
        if (a === "ominus") ov.end = Math.max(ov.start + 0.5, ov.end - 0.5);
        if (a === "oplus") ov.end = Math.min(duration, ov.end + 0.5);
        if (a === "ohere") { const d = ov.end - ov.start; ov.start = video.currentTime; ov.end = Math.min(duration, ov.start + d); }
        if (a === "odel") overlays = overlays.filter((x) => x !== ov);
        body.innerHTML = ""; commit(); break; }
      case "tminus": case "tplus": case "there": case "tdel": {
        const id = t.closest<HTMLElement>("[data-ti]")?.dataset.ti, ti = titles.find((x) => x.id === id); if (!ti) break;
        if (a === "tminus") ti.end = Math.max(ti.start + 1, ti.end - 0.5);
        if (a === "tplus") ti.end = Math.min(duration, ti.end + 0.5);
        if (a === "there") { const d = ti.end - ti.start; ti.start = video.currentTime; ti.end = Math.min(duration, ti.start + d); }
        if (a === "tdel") titles = titles.filter((x) => x !== ti);
        body.innerHTML = ""; commit(); break; }
      case "retx": if (confirm("Refaire la transcription ? Vos coupes sont conservées.")) { words = null; sugs = []; sel = null; body.innerHTML = ""; refresh(); } break;
      case "cutSel": if (sel && words) { session.addCut(wordsToRange(words, sel.a, sel.b)); sel = null; commit(); } break;
      case "keepSel": if (sel && words) { session.restore({ start: sel.a > 0 ? words[sel.a - 1].end : 0, end: sel.b < words.length - 1 ? words[sel.b + 1].start : duration }); sel = null; commit(); } break;
      case "hearSel": if (sel && words) playRange(words[sel.a].start - 0.3, words[sel.b].end + 0.3); break;
      case "clearSel": sel = null; refresh(); break;
      case "cut": if (sg) { session.addCuts(precise([sg])); commit(); } break;
      case "keep": if (sg) { session.restore(sg.range); commit(); } break;
      case "ign": if (sg) { ignored.has(sg.id) ? ignored.delete(sg.id) : ignored.add(sg.id); commit(); } break;
      case "hear": if (sg) playRange(sg.range.start - 1, sg.range.end + 1); break;
      case "safe": { const r = precise(sugs.filter((s) => !ignored.has(s.id) && !covered(s.range) && s.confidence >= SAFE)); if (r.length) { session.addCuts(r); commit(); toast(`${r.length} coupe(s) appliquée(s). ↶ pour annuler.`, 3000); } break; }
      case "clean": cleanAll(); break;
      case "take": bestTake(); break;
      case "verbPref": { const c = (t as HTMLInputElement).checked; try { localStorage.setItem("gs.verbatim", c ? "1" : "0"); } catch { /* */ } break; }
      case "autoPref": { const c = (t as HTMLInputElement).checked; try { localStorage.setItem("gs.autoClean", c ? "1" : "0"); } catch { /* */ } break; }
      case "sil": { const r = sugs.filter((s) => s.type === "long_silence" && !ignored.has(s.id) && !covered(s.range)).map((s) => s.range); if (r.length) { session.addCuts(r); commit(); } break; }
    }
  });
  const onKey = (e: KeyboardEvent) => {
    if ((e.target as HTMLElement).closest("input,select,textarea")) return;
    const mod = e.ctrlKey || e.metaKey;
    if (e.key === " ") { e.preventDefault(); q("[data-a=play]").click(); }
    else if (mod && e.key.toLowerCase() === "z") { e.preventDefault(); if (e.shiftKey ? session.redo() : session.undo()) commit(); }
    else if ((e.key === "Delete" || e.key === "Backspace") && sel) { e.preventDefault(); q<HTMLElement>("[data-a=cutSel]")?.click(); }
    else if (e.key === "Escape") { if (sel) { sel = null; refresh(); } else close(); }
  };
  addEventListener("keydown", onKey);

  refresh(); raf = requestAnimationFrame(tick);
  if (presAdded) { save(); toast(`📖 Planche : ${presAdded} étape(s) de zoom reprises du tournage.`, 3500); }
  if (o.autoClean || o.express) { if (words) (o.express ? express() : cleanAll()); else setTimeout(() => body.querySelector<HTMLElement>("[data-a=transcribe]")?.click(), 50); }
  return { close, session, get words() { return words; } };
}
