export function fmtNumber(n: number, decimals = 2): string {
  return new Intl.NumberFormat("en-US", {
    maximumFractionDigits: decimals,
    minimumFractionDigits: decimals,
  }).format(n);
}

export function fmtCount(n: number): string {
  return new Intl.NumberFormat("en-US").format(n);
}

export function fmtCI(lo: number | null, hi: number | null, decimals = 2): string {
  if (lo == null || hi == null) return "";
  return `[${fmtNumber(lo, decimals)}, ${fmtNumber(hi, decimals)}]`;
}

export function fmtDate(iso: string | null | undefined): string {
  if (!iso) return "";
  return new Date(iso).toLocaleDateString("en-US", {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

export function fmtMonth(iso: string): string {
  const d = new Date(iso);
  return d.toLocaleDateString("en-US", { year: "numeric", month: "short" });
}
