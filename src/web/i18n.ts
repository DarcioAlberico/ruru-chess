/**
 * Multi-language UI helper (`L(el, en)`).
 * Greek and English are built-in (0 KB extra); additional languages load lazily from JSON dictionaries
 * keyed by the English string, falling back cleanly to English when a key is not translated yet.
 * A key with numbered placeholders ("Removed {0} games") also translates the English text a template
 * literal built from it (L(el, `Removed ${n} games`)): each {n} carries the text found in its place.
 */
import { intlLocale, normalizeLang, type AppLang } from '../core/lang.ts';

let lang: AppLang = 'en';
const cache = new Map<AppLang, Record<string, string>>();
let activeDict: Record<string, string> | null = null;
let reqSeq = 0;

interface Template {
  re: RegExp;
  /** longest fixed piece of the key: a cheap test before the regex */
  hint: string;
  out: string;
  fixed: number;
}
const PLACEHOLDER = /\{(\d+)\}/g;
const compiled = new WeakMap<Record<string, string>, Template[]>();
let templates: Template[] = [];
let templateHits = new Map<string, string>();

function compileTemplates(dict: Record<string, string>): Template[] {
  const done = compiled.get(dict);
  if (done) return done;
  const list: Template[] = [];
  for (const [key, out] of Object.entries(dict)) {
    if (!out || !/\{\d+\}/.test(key)) continue;
    const parts = key.split(/\{\d+\}/);
    const slots = [...key.matchAll(PLACEHOLDER)].map((m) => m[1]);
    const esc = parts.map((p) => p.replace(/[.*+?^${}()|[\]\\]/g, (c) => `\\${c}`));
    const body = esc.map((p, i) => (i ? `(?<p${slots[i - 1]}>[\\s\\S]*?)` : '') + p).join('');
    let re: RegExp;
    try {
      re = new RegExp(`^${body}$`);
    } catch {
      continue; // e.g. the same {n} twice in one key
    }
    const hint = parts.reduce((a, b) => (b.length > a.length ? b : a), '');
    list.push({ re, hint, out, fixed: parts.join('').length });
  }
  // the most specific key wins ("Removed {0} games" before "{0} games")
  list.sort((a, b) => b.fixed - a.fixed);
  compiled.set(dict, list);
  return list;
}

function useDict(dict: Record<string, string> | null): void {
  activeDict = dict;
  templates = dict ? compileTemplates(dict) : [];
  templateHits = new Map();
}

function fromTemplate(en: string): string {
  const hit = templateHits.get(en);
  if (hit !== undefined) return hit;
  let res = en;
  for (const t of templates) {
    if (!en.includes(t.hint)) continue;
    const g = t.re.exec(en)?.groups;
    if (!g) continue;
    res = t.out.replace(PLACEHOLDER, (_, n: string) => g[`p${n}`] ?? '');
    break;
  }
  if (templateHits.size >= 5000) templateHits.clear();
  templateHits.set(en, res);
  return res;
}

export function setLocaleDict(l: AppLang, dict: Record<string, string>): void {
  const next = normalizeLang(l);
  cache.set(next, dict);
  if (lang === next && next !== 'en' && next !== 'el') useDict(dict);
}

export function setLanguage(l: AppLang): void {
  const next = normalizeLang(l);
  lang = next;
  useDict(next === 'en' || next === 'el' ? null : (cache.get(next) ?? null));
  if (typeof document !== 'undefined') document.documentElement.lang = next;
}

export async function loadLanguage(l: AppLang): Promise<void> {
  const next = normalizeLang(l);
  const seq = ++reqSeq;
  if (next === 'en' || next === 'el') {
    setLanguage(next);
    return;
  }
  let dict = cache.get(next);
  if (!dict) {
    let mod: { default: Record<string, string> } | null = null;
    switch (next) {
      case 'fr':
        mod = await import('./locales/fr.json');
        break;
      case 'de':
        mod = await import('./locales/de.json');
        break;
      case 'es':
        mod = await import('./locales/es.json');
        break;
      case 'ru':
        mod = await import('./locales/ru.json');
        break;
      case 'uk':
        mod = await import('./locales/uk.json');
        break;
      case 'tr':
        mod = await import('./locales/tr.json');
        break;
      case 'uz':
        mod = await import('./locales/uz.json');
        break;
      case 'pt':
        mod = await import('./locales/pt.json');
        break;
      case 'zh':
        mod = await import('./locales/zh.json');
        break;
    }
    dict = mod?.default ?? {};
    cache.set(next, dict);
  }
  if (seq !== reqSeq) return;
  lang = next;
  useDict(dict);
  if (typeof document !== 'undefined') document.documentElement.lang = next;
}

export function language(): AppLang {
  return lang;
}

export function L(el: string, en: string): string {
  if (lang === 'el') return el;
  if (lang === 'en') return en;
  const tr = activeDict?.[en];
  if (tr !== undefined && tr !== '') return tr;
  return templates.length ? fromTemplate(en) : en;
}

/** Long-form text kept in the data itself ({ el, en } and, when translated there, { pt, … }). */
export type Texts = { el: string; en: string } & Partial<Record<AppLang, string>>;

/** The data's own text in the current language, else L(el, en). */
export function Lt(t: Texts): string {
  const own = t[lang];
  return typeof own === 'string' && own !== '' ? own : L(t.el, t.en);
}

const nf = () => new Intl.NumberFormat([intlLocale(lang), 'en']);

export function fmtNum(n: number): string {
  return nf().format(n);
}

/** The current language's decimal separator ('.' in English, ',' in Greek or Portuguese). */
export function decimalSep(): string {
  return nf().formatToParts(1.5).find((p) => p.type === 'decimal')?.value ?? '.';
}

export function fmtBytes(n: number): string {
  if (n < 1024) return `${n} B`;
  if (n < 1024 * 1024) return `${(n / 1024).toFixed(0)} KB`;
  if (n < 1024 * 1024 * 1024) return `${(n / 1024 / 1024).toFixed(1)} MB`;
  return `${(n / 1024 / 1024 / 1024).toFixed(2)} GB`;
}

/** 20040500 -> "2004.05.??" */
export function fmtDate(d: number): string {
  if (!d) return '';
  const y = Math.floor(d / 10000);
  const m = Math.floor(d / 100) % 100;
  const day = d % 100;
  if (!m) return String(y);
  if (!day) return `${y}.${String(m).padStart(2, '0')}`;
  return `${y}.${String(m).padStart(2, '0')}.${String(day).padStart(2, '0')}`;
}

export const RESULTS = ['*', '1-0', '½-½', '0-1'];

export function resultText(r: number): string {
  return RESULTS[r] ?? '*';
}
