export type Status = 'needs-review' | 'verified';

export interface Governorate {
  id: string;
  /** ISO 3166-2:LB code, e.g. "LB-BI" */
  iso: string;
  name_en: string;
  name_ar: string;
  alt_names?: string[];
  source: string;
  status: Status;
}

export interface District {
  id: string;
  governorate: string;
  name_en: string;
  name_ar: string;
  alt_names?: string[];
  source: string;
  status: Status;
}

export interface Locality {
  id: string;
  name_en: string;
  name_ar: string;
  alt_names?: string[];
  district: string;
  type: 'city' | 'town' | 'village' | 'neighbourhood';
  lat?: number;
  lon?: number;
  /** Wikidata item id, e.g. "Q3820" */
  wikidata?: string;
  source: string;
  status: Status;
}

export const governorates: Governorate[];
export const districts: District[];
export const localities: Locality[];

export function getGovernorate(idOrIso: string): Governorate | null;
export function getDistrict(id: string): District | null;
export function getLocality(id: string): Locality | null;
export function localityByWikidata(wikidata: string): Locality | null;
export function districtsOf(governorate: string): District[];
export function localitiesOf(districtId: string): Locality[];

export type SearchType = 'governorate' | 'district' | 'locality';
export interface SearchResult {
  type: SearchType;
  score: number;
  item: Governorate | District | Locality;
}
export function search(query: string, options?: { types?: SearchType[]; limit?: number }): SearchResult[];
export function normalize(input: string): string;

export type PhoneParseResult =
  | { valid: true; type: 'mobile' | 'landline'; e164: string; international: string; national: string }
  | { valid: false; reason: 'not-a-string' | 'invalid-characters' | 'empty' | 'wrong-country-code' | 'unknown-prefix' | 'wrong-length' };
export function parsePhone(input: string | number): PhoneParseResult;
export function isValidPhone(input: string | number): boolean;

export interface LbpFormatOptions {
  symbol?: 'LBP' | 'LL' | 'ل.ل.' | 'none';
  digits?: 'latn' | 'arab';
  position?: 'before' | 'after';
}
export function formatLbp(amount: number, options?: LbpFormatOptions): string;
export function parseLbp(text: string): number;
