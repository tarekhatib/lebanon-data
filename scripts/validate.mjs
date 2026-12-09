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

const files = readdirSync(join(root, 'data/localities')).filter((f) => f.endsWith('.json'));
const locIds = new Set();
for (const f of files) {
  const file = `data/localities/${f}`;
  const distId = basename(f, '.json');
  if (!distIds.has(distId)) err(file, `file name must match a district id in data/districts.json`);
  const arr = load(file);
  if (arr === null) continue;
  if (!Array.isArray(arr)) { err(file, 'must contain a JSON array'); continue; }
  arr.forEach((l, i) => {
    const w = `entry ${i} (${l.id})`;
    checkCommon(file, w, l, ['id', 'name_en', 'name_ar', 'alt_names', 'district', 'type', 'lat', 'lon', 'source', 'status'], ['id', 'name_en', 'name_ar', 'district', 'type', 'source', 'status']);
    if (l.district !== distId) err(file, `${w}: district must be "${distId}" (the file's district)`);
    if (typeof l.id === 'string' && !l.id.startsWith(`${distId}-`)) err(file, `${w}: id must start with "${distId}-"`);
    if (!LOC_TYPES.has(l.type)) err(file, `${w}: type must be one of ${[...LOC_TYPES].join(', ')}`);
    if ((l.lat === undefined) !== (l.lon === undefined)) err(file, `${w}: give both lat and lon, or neither`);
    if (l.lat !== undefined && !(typeof l.lat === 'number' && l.lat >= 33.0 && l.lat <= 34.8)) err(file, `${w}: lat outside Lebanon (33.0 to 34.8)`);
    if (l.lon !== undefined && !(typeof l.lon === 'number' && l.lon >= 35.0 && l.lon <= 36.7)) err(file, `${w}: lon outside Lebanon (35.0 to 36.7)`);
    if (locIds.has(l.id)) err(file, `${w}: duplicate id across localities`);
    locIds.add(l.id);
  });
}
for (const id of distIds) if (!files.includes(`${id}.json`)) err('data/localities', `missing file ${id}.json for district "${id}"`);

if (errors.length) {
  console.error(`Data validation failed with ${errors.length} problem(s):\n` + errors.map((e) => `  - ${e}`).join('\n'));
  process.exit(1);
}
console.log(`OK: ${govs.length} governorates, ${dists.length} districts, ${locIds.size} localities.`);
