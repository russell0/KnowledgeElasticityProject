"use client";

export default function Error({ error, reset }: { error: Error; reset: () => void }) {
  return (
    <article className="max-w-prose space-y-4">
      <h1 className="font-serif text-display leading-none">Something went wrong</h1>
      <p className="text-body">
        We hit an unexpected error. The request ID has been logged. If this persists,
        contact <a href="mailto:hello@knowledge-elasticity.org">hello@knowledge-elasticity.org</a>.
      </p>
      <pre className="card overflow-x-auto p-4 text-caption">{error.message}</pre>
      <button
        type="button"
        onClick={reset}
        className="rounded-sm border border-rule bg-surface px-4 py-2 text-caption hover:bg-paper-deep"
      >
        Try again
      </button>
    </article>
  );
}
