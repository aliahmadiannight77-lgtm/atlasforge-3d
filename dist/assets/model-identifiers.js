// Catalog reference numbers: metadata only, independent of visual assets.
export function numericQuery(value) {
  const q = String(value ?? "").trim()
    .replace(/[۰-۹]/g, c => String("۰۱۲۳۴۵۶۷۸۹".indexOf(c)))
    .replace(/[٠-٩]/g, c => String("٠١٢٣٤٥٦٧٨٩".indexOf(c)));
  return /^#?\d+$/.test(q) ? Number(q.replace("#", "")) : null;
}
export const modelIdLabel = m => "ID #" + m.numericId;
export const modelIdBadge = m => `<span class="modelIdBadge" title="Permanent model identifier">${modelIdLabel(m)}</span>`;
