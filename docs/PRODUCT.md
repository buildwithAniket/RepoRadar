# Product

<!-- impeccable:product-schema 1 -->

How the system works lives in the [README](../README.md), its vocabulary in [GLOSSARY.md](../GLOSSARY.md), and its settings in [config.yaml](../config.yaml). This file covers what the product is for and how it should feel.

## Platform
web

## Users
- **Aniket**, who uses it to find GitHub repositories relevant to AI agents, developer tooling, workflow automation and financial systems.
- **People judging the work**, such as recruiters and engineers, who meet it as a portfolio piece through the README and the live archive.

## Product Purpose
Turn GitHub Trending from a popularity feed into a short, reasoned daily read: which repositories matter to a personal profile, why, and what to do with them. Each day's result is emailed, committed as a report, and added to a browsable 3D archive.

## Positioning
Trending scrapers list everything; LLM summarizers pay to re-read everything. RepoRadar uses deterministic rules to decide what deserves judgment, and a model only for the judgment itself.

## Brand Commitments
- Name: RepoRadar, without a version number
- Voice: technical, precise, plain
- Personality: reliable, efficient, insightful
- Metaphor: a film archive of vinyl discs, as defined in the glossary

## Product Principles
1. Deterministic first: scraping, diffing and state stay strictly separate from LLM judgment.
2. Never fabricate: if judging fails, the run fails and no digest goes out. Suggestions and email are best-effort; when they fail, the failure is logged and the digest is still published.
3. Grounded suggestions: a use case that cannot be traced to the README is dropped, not shown.
4. Original over copying: prefer novel engineering and transparent design to imitation.
5. Lively interfaces: motion, tactile feedback and a distinctive look that reward engagement.

## Accessibility & Inclusion
- The web archive targets WCAG 2.1 AA: contrast, keyboard navigation and screen-reader support.
- It already announces navigation and theme changes and respects `prefers-reduced-motion`; `e2e/tests/a11y.spec.js` covers this.
- Reports and emails are plain Markdown.
