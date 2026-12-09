// Text normalisation used for search. Works for English and Arabic.
const TASHKEEL = /[ً-ٰٟـ]/g; // harakat, superscript alef, tatweel

export function normalize(input) {
  return String(input ?? '')
    .normalize('NFKD')
    .replace(/[̀-ͯ]/g, '') // Latin diacritics (Zahlé -> Zahle)
    .replace(TASHKEEL, '')
    .replace(/[أإآٱ]/g, 'ا') // alef variants -> alef
    .replace(/ى/g, 'ي') // alef maqsura -> yaa
    .replace(/ة/g, 'ه') // ta marbuta -> haa
    .toLowerCase()
    .replace(/[^\p{L}\p{N}]+/gu, ' ')
    .trim();
}
