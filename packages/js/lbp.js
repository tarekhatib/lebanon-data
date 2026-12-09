// Lebanese pound (LBP) formatting and parsing. The piastre is not used in practice,
// so amounts are rounded to whole pounds.

const ARABIC_INDIC = ['٠', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩'];
const SYMBOLS = { LBP: 'LBP', LL: 'LL', 'ل.ل.': 'ل.ل.', none: '' };

/**
 * @param {number} amount
 * @param {{ symbol?: 'LBP'|'LL'|'ل.ل.'|'none', digits?: 'latn'|'arab', position?: 'before'|'after' }} [options]
 *   Defaults: symbol "LBP", Latin digits, symbol after the number.
 */
export function formatLbp(amount, options = {}) {
  if (typeof amount !== 'number' || !Number.isFinite(amount)) throw new TypeError('amount must be a finite number');
  const { symbol = 'LBP', digits = 'latn', position = 'after' } = options;
  if (!(symbol in SYMBOLS)) throw new RangeError(`unknown symbol "${symbol}"`);
  const rounded = Math.round(Math.abs(amount));
  const sep = digits === 'arab' ? '٬' : ',';
  let body = String(rounded).replace(/\B(?=(\d{3})+(?!\d))/g, sep);
  if (digits === 'arab') body = body.replace(/\d/g, (d) => ARABIC_INDIC[Number(d)]);
  const sign = amount < 0 && rounded !== 0 ? '-' : '';
  const sym = SYMBOLS[symbol];
  if (!sym) return `${sign}${body}`;
  return position === 'before' ? `${sign}${sym} ${body}` : `${sign}${body} ${sym}`;
}

/** Parse "1,500,000 LBP", "LL 1.500.000", "١٬٥٠٠٬٠٠٠ ل.ل." into a number. Returns NaN if it cannot. */
export function parseLbp(text) {
  if (typeof text !== 'string') return NaN;
  const t = text
    .replace(/[٠-٩]/g, (d) => String(d.charCodeAt(0) - 0x0660))
    .replace(/LBP|LL|ل\.ل\.|لل/gi, '')
    .trim();
  const neg = /^-/.test(t);
  const digits = t.replace(/[^\d]/g, '');
  if (!digits || /[^\d\s,.٬\-]/.test(t)) return NaN;
  const n = Number(digits);
  return neg ? -n : n;
}
