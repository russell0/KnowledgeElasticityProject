import { strings } from "@/lib/i18n/en";

export function SyntheticBanner() {
  return (
    <div
      role="status"
      aria-live="polite"
      className="border-b border-rule bg-paper-deep text-ink"
    >
      <div className="mx-auto max-w-wide px-6 py-2 text-caption">
        <span className="eyebrow mr-2">Preview build</span>
        {strings.banner.synthetic}
      </div>
    </div>
  );
}
