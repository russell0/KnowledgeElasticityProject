export const strings = {
  meta: {
    title: "Knowledge Elasticity Observatory",
    description:
      "Across eight knowledge domains we estimate effort elasticity ε and test whether the Acemoglu–Kong–Ozdaglar collapse threshold (ε > 4) is reached anywhere in the empirical record.",
    siteName: "Knowledge Elasticity Observatory",
  },
  banner: {
    synthetic:
      "SYNTHETIC PREVIEW DATA — All numbers are illustrative. Real ingestion goes live with Phase 1 of the proposal.",
  },
  nav: {
    domains: "Domains",
    methodology: "Methodology",
    data: "Data sources",
    compare: "Compare",
    about: "About",
    cite: "Cite",
    api: "API",
  },
  landing: {
    eyebrow: "Research program · v2026.04",
    title: "The Knowledge Elasticity Observatory",
    lede: "Across {n} knowledge domains, we estimate effort elasticity ε. The Acemoglu–Kong–Ozdaglar collapse threshold is ε > 4. As of {date}, {k} domains exceed this threshold.",
    questionHeading: "Why this project exists",
    questionBody: [
      "In NBER WP 34910 (February 2026), Acemoglu, Kong, and Ozdaglar develop a formal model in which agentic AI substitutes for human learning effort, eroding the public-knowledge externalities that human cognitive work generates as a byproduct. Under specific parametric conditions — most importantly, an effort elasticity ε > 4 — their model predicts the existence of a stable knowledge-collapse steady state.",
      "The original paper does not estimate ε in any domain. We do. We measure effort proxies and AI capability across eight knowledge domains using staggered AI rollouts as natural experiments, and we publish the results — point estimates, confidence intervals, robustness checks, and full reproducibility metadata — on this dashboard.",
    ],
    headlineEyebrow: "Domain overview",
    headlineHeading: "Effort elasticity by domain",
    headlineCaption:
      "Each row shows a per-domain estimate of ε with its 95% confidence interval. The dashed line marks the Acemoglu–Kong–Ozdaglar collapse threshold at ε = 4.",
    methodologyEyebrow: "How we estimate ε",
    methodologyTeaser:
      "From the model's first-order condition we derive log(e) = ε · log(MB) + const. Estimating ε requires (i) a measurable proxy for learning effort, (ii) exogenous variation in the marginal return to effort, and (iii) an identification strategy that isolates this variation from confounding factors. We exploit AI rollouts (Copilot, ChatGPT, GPT-4, Claude) as exogenous shocks to MB.",
  },
  domain: {
    summaryEyebrow: "Domain detail",
    summaryThresholdLabel: "Distance from threshold",
    effortHeading: "Effort proxy over time",
    capabilityHeading: "AI capability index over time",
    specsHeading: "Specifications",
    caveatsHeading: "Known limitations and confounders",
    reproduceHeading: "Reproduce these results",
  },
  methodology: {
    title: "Identification strategy",
    lede: "How we go from the AKO model to a defensible empirical estimate of ε in each domain.",
    sliderHeading: "Calibration sensitivity (interactive)",
    sliderHelp:
      "The structural step from β̂ to ε̂ depends on a calibration of the agent's prior precision σ⁻² + λ_I·e. Move the slider to see how ε̂ shifts as that calibration changes.",
  },
  about: {
    title: "About",
    body: [
      "The Knowledge Elasticity Observatory is a small, open research instrument. It exists to put empirical numbers behind a theoretical claim that has rapidly entered the AI-policy discourse: Acemoglu, Kong, and Ozdaglar's 2026 model of knowledge collapse.",
      "The project is run by Russell Hanson with advisory support from collaborators in econometrics, AI capabilities measurement, and information design. We engage collegially with the original AKO authors per the courtesies set out in our pre-registration.",
    ],
  },
  cite: {
    title: "Cite this site",
    apa: "Hanson, R. (2026). Knowledge Elasticity Observatory. https://knowledge-elasticity.org",
    bibtex: `@misc{keo2026,
  author = {Hanson, Russell},
  title  = {Knowledge Elasticity Observatory},
  year   = {2026},
  url    = {https://knowledge-elasticity.org}
}`,
  },
  data: {
    title: "Data sources",
    lede: "Every number on this site traces back to one of these sources. Each entry documents license, cadence, and our extraction logic.",
  },
  compare: {
    title: "Cross-domain comparison",
    lede: "Effort change against AI-capability change across domains. The slope of the regression line through the points is the pooled elasticity estimate.",
  },
  footer: {
    project: "About",
    data: "Data",
    cite: "Cite",
    contact: "hello@knowledge-elasticity.org",
    osf: "Pre-registration on OSF",
    rss: "Updates RSS",
  },
} as const;
