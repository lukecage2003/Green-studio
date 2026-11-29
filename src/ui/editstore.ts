/** Sauvegarde des montages. Le localStorage (≈ 5 Mo pour tout le site) reste l'emplacement habituel ; quand il est plein,
 *  le projet passe dans IndexedDB (bien plus grand) au lieu d'être perdu en silence. Une seule copie à la fois :
 *  écrire à un endroit efface l'autre, donc la lecture ne trouve jamais de version périmée. */
const db = () => new Promise<IDBDatabase>((res, rej) => {
  const r = indexedDB.open("gs-edits", 1);
  r.onupgradeneeded = () => r.result.createObjectStore("edits");
  r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error);
});
async function tx<T>(mode: IDBTransactionMode, f: (s: IDBObjectStore) => IDBRequest<T> | void): Promise<T> {
  const d = await db();
  return new Promise((res, rej) => {
    const t = d.transaction("edits", mode), q = f(t.objectStore("edits"));
    t.oncomplete = () => { d.close(); res(q ? (q as IDBRequest<T>).result : (undefined as T)); };
    t.onerror = () => { d.close(); rej(t.error); }; t.onabort = () => { d.close(); rej(t.error); };
  });
}
const lsGet = (k: string) => { try { return localStorage.getItem(k); } catch { return null; } };
const lsDel = (k: string) => { try { localStorage.removeItem(k); } catch { /* */ } };

/** Montage enregistré (localStorage d'abord, sinon IndexedDB), ou null. */
export async function editGet<T>(key: string): Promise<T | null> {
  const s = lsGet(key);
  if (s) { try { return JSON.parse(s) as T; } catch { /* illisible : on regarde IndexedDB */ } }
  try { const v = await tx<string | undefined>("readonly", (st) => st.get(key)); return v ? (JSON.parse(v) as T) : null; } catch { return null; }
}

// Écritures en file : la dernière sauvegarde demandée est toujours la dernière écrite.
let chain: Promise<unknown> = Promise.resolve();
/** Enregistre ; résout false si rien n'a pu être écrit (ni localStorage, ni IndexedDB). */
export function editPut(key: string, value: unknown): Promise<boolean> {
  const json = JSON.stringify(value);
  const p = chain.then(async () => {
    try { localStorage.setItem(key, json); tx("readwrite", (st) => { st.delete(key); }).catch(() => {}); return true; }
    catch { /* localStorage plein ou indisponible */ }
    try { await tx("readwrite", (st) => { st.put(json, key); }); lsDel(key); return true; } catch { return false; }
  });
  chain = p.catch(() => {}); return p;
}

export async function editDel(key: string) {
  lsDel(key); await tx("readwrite", (st) => { st.delete(key); }).catch(() => {});
}

/** Les montages de prises gardées seulement en mémoire (clé « mem-… ») ne peuvent plus servir après un rechargement. */
export async function editPurgeMem() {
  const pre = "gs.qe.mem-";
  try { for (const k of Object.keys(localStorage)) if (k.startsWith(pre)) localStorage.removeItem(k); } catch { /* */ }
  await tx("readwrite", (st) => { st.delete(IDBKeyRange.bound(pre, pre + "￿")); }).catch(() => {});
}
