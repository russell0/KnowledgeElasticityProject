import { CalibrationSlider } from "@/components/methodology/CalibrationSlider";
import { Eyebrow } from "@/components/primitives/Eyebrow";
import { strings } from "@/lib/i18n/en";
import { api } from "@/lib/api";

export default async function MethodologyPage() {
  const domains = await api.listDomains().catch(() => []);
  const swe = domains.find((d) => d.domain_id === "swe");
  const exampleBeta = swe?.epsilon_hat != null ? swe.epsilon_hat * -1.0 : -0.83;

  return (
    <article className="space-y-10">
      <header className="border-b border-rule pb-6">
        <Eyebrow>methodology</Eyebrow>
        <h1 className="mt-2 font-serif text-display leading-none">{strings.methodology.title}</h1>
        <p className="mt-3 max-w-prose text-body-lg text-ink-90">{strings.methodology.lede}</p>
      </header>

      <section className="grid grid-cols-1 gap-10 md:grid-cols-3">
        <nav aria-label="Methodology sections" className="md:col-span-1">
          <ol className="sticky top-6 space-y-2 text-caption text-mute">
            <li><a href="#model" className="no-underline hover:text-accent">1. The model we test</a></li>
            <li><a href="#equation" className="no-underline hover:text-accent">2. From FOC to estimating equation</a></li>
            <li><a href="#effort" className="no-underline hover:text-accent">3. Effort proxies</a></li>
            <li><a href="#capability" className="no-underline hover:text-accent">4. AI capability index</a></li>
            <li><a href="#identification" className="no-underline hover:text-accent">5. Identification</a></li>
            <li><a href="#robustness" className="no-underline hover:text-accent">6. Robustness</a></li>
            <li><a href="#calibration" className="no-underline hover:text-accent">7. Calibration sensitivity</a></li>
            <li><a href="#threats" className="no-underline hover:text-accent">8. Threats to validity</a></li>
            <li><a href="#prereg" className="no-underline hover:text-accent">9. Pre-registration</a></li>
          </ol>
        </nav>
        <div className="space-y-12 md:col-span-2">
          <section id="model" className="space-y-3">
            <Eyebrow>1</Eyebrow>
            <h2 className="font-serif text-h2">The model we are testing</h2>
            <p className="text-body">
              Acemoglu, Kong, and Ozdaglar (NBER WP 34910, 2026) develop a dynamic Bayesian model
              in which short-lived agents choose costly learning effort e at convex cost (1/α)·eᵅ
              with α &gt; 1. Agentic AI provides a context-specific signal s^A about the
              idiosyncratic state θᵢ with precision τ_A. Setting marginal benefit equal to
              marginal cost yields the effort first-order condition.
            </p>
            <p className="text-body">
              The paper&apos;s Lemma 2 establishes that the knowledge-collapse steady state is
              <em> locally stable</em> if and only if α − 1 &lt; ¼, equivalently effort
              elasticity ε = 1/(α − 1) &gt; 4.
            </p>
          </section>

          <section id="equation" className="space-y-3">
            <Eyebrow>2</Eyebrow>
            <h2 className="font-serif text-h2">From the first-order condition to the estimating equation</h2>
            <p className="text-body">
              Setting MB(e) = MC(e) and taking logs gives
              <span className="ml-2 font-mono">log(e) = ε · log(MB) + const</span>.
              Estimating ε therefore requires (i) a measurable proxy for log(e), (ii) exogenous
              variation in log(MB), and (iii) an identification strategy that isolates that
              variation.
            </p>
          </section>

          <section id="effort" className="space-y-3">
            <Eyebrow>3</Eyebrow>
            <h2 className="font-serif text-h2">Effort proxies</h2>
            <p className="text-body">
              We construct three classes of proxies per domain — public-good knowledge
              contributions, documentation, and novel problem-solving — and combine them
              into a single primary proxy with two secondary proxies for robustness. See
              <code className="mx-1 font-mono">PRE_REGISTRATION.md §3</code> for the binding list.
            </p>
          </section>

          <section id="capability" className="space-y-3">
            <Eyebrow>4</Eyebrow>
            <h2 className="font-serif text-h2">AI capability index κ</h2>
            <p className="text-body">
              The composite κ ∈ [0, 1] is the unweighted mean of three components: frontier
              benchmark performance, adoption indicators from public surveys, and a quarterly
              expert-assessment median. Sensitivity analyses report estimates with each
              component used individually.
            </p>
          </section>

          <section id="identification" className="space-y-3">
            <Eyebrow>5</Eyebrow>
            <h2 className="font-serif text-h2">Identification</h2>
            <p className="text-body">
              We exploit AI rollouts (Copilot Jun 2022, ChatGPT Nov 2022, GPT-4 Mar 2023, Code
              Interpreter Jul 2023, Claude 3.5 Jun 2024, o1 Nov 2024, Claude 4 Aug 2025) as
              exogenous shocks to the marginal return to effort. The primary specification is
              a per-domain reduced-form DiD with calendar-month FEs and a linear time trend.
              The secondary IV specification instruments adoption with frontier capability.
            </p>
          </section>

          <section id="robustness" className="space-y-3">
            <Eyebrow>6</Eyebrow>
            <h2 className="font-serif text-h2">Robustness</h2>
            <p className="text-body">
              Eight pre-registered checks: pre-AI placebo (1,000 random treatment dates),
              alternative effort proxies, alternative capability components, donut DiD
              (drop ±6 months around the ChatGPT shock), pre-trend tests, calibration
              sensitivity, leave-one-out, and aggregation-level comparison.
            </p>
          </section>

          <section id="calibration" className="space-y-3">
            <Eyebrow>7</Eyebrow>
            <h2 className="font-serif text-h2">{strings.methodology.sliderHeading}</h2>
            <p className="text-body">{strings.methodology.sliderHelp}</p>
            <CalibrationSlider betaHat={exampleBeta} />
          </section>

          <section id="threats" className="space-y-3">
            <Eyebrow>8</Eyebrow>
            <h2 className="font-serif text-h2">Threats to validity</h2>
            <ul className="ml-6 list-disc text-body">
              <li>Platform substitution (e.g., Stack Overflow → Discord) confounds raw counts.</li>
              <li>AI as a productivity enhancement (less effort per task, not less output).</li>
              <li>Selection in adoption — skilled workers adopt AI first.</li>
              <li>Aggregation level mismatch — ε is individual; data is aggregated.</li>
            </ul>
            <p className="text-body">Each is addressed in <code className="font-mono">PRE_REGISTRATION.md §5</code>.</p>
          </section>

          <section id="prereg" className="space-y-3">
            <Eyebrow>9</Eyebrow>
            <h2 className="font-serif text-h2">Pre-registration and amendments</h2>
            <p className="text-body">
              The full pre-registration document lives in
              <code className="mx-1 font-mono">PRE_REGISTRATION.md</code> at the repo root and on
              the OSF (DOI pending). Amendments are public, dated, and signed.
            </p>
          </section>
        </div>
      </section>
    </article>
  );
}
