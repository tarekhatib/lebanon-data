// Zero-dependency data validator. Run: node scripts/validate.mjs
// Mirrors data/schema/*.json so contributors need no `npm install`.
import { readFileSync, readdirSync } from 'node:fs';
import { join, dirname, basename } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const errors = [];
const err = (file, msg) => errors.push(`${file}: ${msg}`);

const KEBAB = /^[a-z0-9]+(-[a-z0-9]+)*$/;
const ARABIC = /[؀-ۿ]/;
const STATUS = new Set(['needs-review', 'verified']);
const LOC_TYPES = new Set(['city', 'town', 'village', 'neighbourhood']);

function load(rel) {
  try {
    return JSON.parse(readFileSync(join(root, rel), 'utf8'));
  } catch (e) {
    err(rel, `cannot read or parse JSON (${e.message})`);
    return null;
  }
}

function checkCommon(file, where, o, allowed, required) {
  for (const k of Object.keys(o)) if (!allowed.includes(k)) err(file, `${where}: unknown field "${k}"`);
  for (const k of required) if (o[k] === undefined || o[k] === '') err(file, `${where}: missing "${k}"`);
  if (typeof o.id !== 'string' || !KEBAB.test(o.id)) err(file, `${where}: id must be kebab-case`);
  if (typeof o.name_en !== 'string' || !o.name_en.trim()) err(file, `${where}: name_en required`);
  if (typeof o.name_ar !== 'string' || !ARABIC.test(o.name_ar)) err(file, `${where}: name_ar must contain Arabic script`);
  if (typeof o.source !== 'string' || o.source.trim().length < 3) err(file, `${where}: source required`);
  if (!STATUS.has(o.status)) err(file, `${where}: status must be needs-review or verified`);
  if (o.alt_names !== undefined && (!Array.isArray(o.alt_names) || o.alt_names.some((a) => typeof a !== 'string' || !a.trim())))
    err(file, `${where}: alt_names must be an array of non-empty strings`);
}

const govs = load('data/governorates.json') ?? [];
const dists = load('data/districts.json') ?? [];
const govIds = new Set();
const isoSet = new Set();
govs.forEach((g, i) => {
  const w = `entry ${i} (${g.id})`;
  checkCommon('data/governorates.json', w, g, ['id', 'iso', 'name_en', 'name_ar', 'alt_names', 'source', 'status'], ['id', 'iso', 'name_en', 'name_ar', 'source', 'status']);
  if (!/^LB-[A-Z]{2}$/.test(g.iso ?? '')) err('data/governorates.json', `${w}: iso must look like LB-BA`);
  if (govIds.has(g.id)) err('data/governorates.json', `${w}: duplicate id`);
  if (isoSet.has(g.iso)) err('data/governorates.json', `${w}: duplicate iso`);
  govIds.add(g.id);
  isoSet.add(g.iso);
});

const distIds = new Set();
dists.forEach((d, i) => {
  const w = `entry ${i} (${d.id})`;
  checkCommon('data/districts.json', w, d, ['id', 'governorate', 'name_en', 'name_ar', 'alt_names', 'source', 'status'], ['id', 'governorate', 'name_en', 'name_ar', 'source', 'status']);
  if (!govIds.has(d.governorate)) err('data/districts.json', `${w}: unknown governorate "${d.governorate}"`);
  if (distIds.has(d.id)) err('data/districts.json', `${w}: duplicate id`);
  distIds.add(d.id);
});

// Localities: one file per town in data/localities/<id>.json, so many people can
// edit at once without merge conflicts. A town may wait for its district
// (district: null) while it is still needs-review.
const LOC_FIELDS = ['id', 'name_en', 'name_ar', 'name_fr', 'alt_names', 'governorate', 'district', 'type', 'lat', 'lon', 'wikidata', 'source', 'status'];
const distGov = new Map(dists.map((d) => [d.id, d.governorate]));
const files = readdirSync(join(root, 'data/localities')).filter((f) => f.endsWith('.json')).sort();
const locIds = new Set();
const wikidataIds = new Map();
const namesByDistrict = new Map();
for (const f of files) {
  const file = `data/localities/${f}`;
  let text;
  try { text = readFileSync(join(root, file), 'utf8'); } catch (e) { err(file, `cannot read (${e.message})`); continue; }
  let l;
  try { l = JSON.parse(text); } catch (e) { err(file, `not valid JSON (${e.message})`); continue; }
  if (l === null || typeof l !== 'object' || Array.isArray(l)) { err(file, 'must contain one JSON object (one town per file)'); continue; }
  const w = l.name_en ? `"${l.name_en}"` : '(record)';
  for (const k of Object.keys(l)) if (!LOC_FIELDS.includes(k)) err(file, `${w}: unknown field "${k}"`);
  for (const k of ['id', 'name_en', 'name_ar', 'governorate', 'district', 'type', 'source', 'status']) if (l[k] === undefined || l[k] === '') err(file, `${w}: missing "${k}" (use null if not known yet)`);
  if (typeof l.id !== 'string' || !KEBAB.test(l.id)) err(file, `${w}: id must be lowercase letters, digits and dashes`);
  else if (basename(f, '.json') !== l.id) err(file, `${w}: file name must be the id ("${l.id}.json")`);
  if (locIds.has(l.id)) err(file, `${w}: duplicate id`);
  locIds.add(l.id);
  if (typeof l.name_en !== 'string' || !l.name_en.trim()) err(file, `${w}: name_en required`);
  if (l.name_ar !== null && (typeof l.name_ar !== 'string' || !/^[\u0600-\u06FF\s\-()]+$/.test(l.name_ar))) err(file, `${w}: name_ar must be written in Arabic letters only (or null if unknown)`);
  if (l.name_fr !== undefined && (typeof l.name_fr !== 'string' || !l.name_fr.trim())) err(file, `${w}: name_fr must be a non-empty string`);
  if (l.alt_names !== undefined && (!Array.isArray(l.alt_names) || l.alt_names.some((a) => typeof a !== 'string' || !a.trim()))) err(file, `${w}: alt_names must be an array of non-empty strings`);
  if (l.governorate !== null && !govIds.has(l.governorate)) err(file, `${w}: unknown governorate "${l.governorate}" (see data/governorates.json)`);
  if (l.district !== null && l.governorate === null) err(file, `${w}: set the governorate when you set the district`);
  else if (l.district !== null) {
    if (!distGov.has(l.district)) err(file, `${w}: unknown district "${l.district}" (see data/districts.json)`);
    else if (distGov.get(l.district) !== l.governorate) err(file, `${w}: district "${l.district}" is in ${distGov.get(l.district)}, but governorate is ${l.governorate}`);
  }
  if (l.type !== null && !LOC_TYPES.has(l.type)) err(file, `${w}: type must be one of ${[...LOC_TYPES].join(', ')}, or null`);
  if ((l.lat === undefined) !== (l.lon === undefined)) err(file, `${w}: give both lat and lon, or neither`);
  if (l.lat !== undefined && !(typeof l.lat === 'number' && l.lat >= 33.0 && l.lat <= 34.8)) err(file, `${w}: lat outside Lebanon (33.0 to 34.8)`);
  if (l.lon !== undefined && !(typeof l.lon === 'number' && l.lon >= 35.0 && l.lon <= 36.7)) err(file, `${w}: lon outside Lebanon (35.0 to 36.7)`);
  if (l.wikidata !== undefined) {
    if (!/^Q[1-9][0-9]*$/.test(l.wikidata ?? '')) err(file, `${w}: wikidata must look like Q12345`);
    else if (wikidataIds.has(l.wikidata)) err(file, `${w}: same Wikidata item as ${wikidataIds.get(l.wikidata)}`);
    else wikidataIds.set(l.wikidata, file);
  }
  if (typeof l.source !== 'string' || l.source.trim().length < 3) err(file, `${w}: source required`);
  if (!STATUS.has(l.status)) err(file, `${w}: status must be needs-review or verified`);
  if (l.status === 'verified' && (l.district === null || l.name_ar === null || l.governorate === null)) err(file, `${w}: a verified town needs a governorate, a district and an Arabic name`);
  if (l.district) {
    const key = `${l.district}|${l.name_en.toLowerCase()}`;
    if (namesByDistrict.has(key)) err(file, `${w}: same name as ${namesByDistrict.get(key)} in district "${l.district}". Add a qualifier or merge them.`);
    else namesByDistrict.set(key, file);
  }
  const order = Object.keys(l);
  const expected = LOC_FIELDS.filter((k) => k in l);
  if (order.join() !== expected.join() || text !== JSON.stringify(l, null, 2) + '\n')
    err(file, `${w}: formatting. Keep fields in this order: ${expected.join(', ')}, with 2-space indent (node scripts/format.mjs fixes it)`);
}

if (errors.length) {
  console.error(`Data validation failed with ${errors.length} problem(s):\n` + errors.map((e) => `  - ${e}`).join('\n'));
  process.exit(1);
}
console.log(`OK: ${govs.length} governorates, ${dists.length} districts, ${locIds.size} localities (${namesByDistrict.size} with a district).`);
