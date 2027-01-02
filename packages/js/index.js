import data from './data.js';
import { normalize } from './normalize.js';

export { parsePhone, isValidPhone } from './phone.js';
export { formatLbp, parseLbp } from './lbp.js';
export { normalize } from './normalize.js';

export const governorates = data.governorates;
export const districts = data.districts;
export const localities = data.localities;

const byId = (list) => new Map(list.map((x) => [x.id, x]));
const govById = byId(governorates);
const govByIso = new Map(governorates.map((g) => [g.iso, g]));
const distById = byId(districts);
const locById = byId(localities);
const locByWikidata = new Map(localities.filter((l) => l.wikidata).map((l) => [l.wikidata, l]));

/** Find a governorate by id ("beqaa") or ISO 3166-2 code ("LB-BI"). */
export function getGovernorate(idOrIso) {
  return govById.get(idOrIso) ?? govByIso.get(idOrIso) ?? null;
}

export function getDistrict(id) {
  return distById.get(id) ?? null;
}

/** Find a locality by its id (e.g. "q3820"). Returns null when not found. */
export function getLocality(id) {
  if (typeof id !== 'string') return null;
  return locById.get(id) ?? null;
}

/** Find a locality by Wikidata item id (e.g. "Q3820", lowercase "q" accepted). Returns null when not found. */
export function localityByWikidata(wikidata) {
  if (typeof wikidata !== 'string') return null;
  const qid = wikidata.replace(/^[ \t\n\r]+|[ \t\n\r]+$/g, '');
  const key = qid.startsWith('q') ? `Q${qid.slice(1)}` : qid;
  return locByWikidata.get(key) ?? null;
}

/** Districts of a governorate (id or ISO code). */
export function districtsOf(governorate) {
  const g = getGovernorate(governorate);
  return g ? districts.filter((d) => d.governorate === g.id) : [];
}

export function localitiesOf(districtId) {
  return localities.filter((l) => l.district === districtId);
}

const TYPE_LISTS = { governorate: governorates, district: districts, locality: localities };

/**
 * Search names in English and Arabic, ignoring case, accents and Arabic spelling variants.
 * @param {string} query
 * @param {{ types?: Array<'governorate'|'district'|'locality'>, limit?: number }} [options]
 * @returns {Array<{ type: string, score: number, item: object }>} best matches first
 */
export function search(query, options = {}) {
  const q = normalize(query);
  if (!q) return [];
  const { types = ['governorate', 'district', 'locality'], limit = 20 } = options;
  const results = [];
  for (const type of types) {
    for (const item of TYPE_LISTS[type] ?? []) {
      let best = 0;
      for (const name of [item.name_en, item.name_ar, item.name_fr, ...(item.alt_names ?? [])]) {
        if (!name) continue;
        const n = normalize(name);
        if (n === q) best = Math.max(best, 3);
        else if (n.startsWith(q)) best = Math.max(best, 2);
        else if (n.includes(q)) best = Math.max(best, 1);
      }
      if (best) results.push({ type, score: best, item });
    }
  }
  return results.sort((a, b) => b.score - a.score || a.item.name_en.localeCompare(b.item.name_en)).slice(0, limit);
}
