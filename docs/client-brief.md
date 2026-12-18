# Client brief — GrowMore Capital

## The client

**GrowMore Capital** is an independent investment research firm with ~40 analysts. They sell deep equity research to institutional clients (hedge funds, mutual funds, pension funds) under annual subscriptions ($50K–$500K+ per client), plus custom commissioned research and analyst calls.

They don't manage money themselves. Their product is research and access to their analysts.

## How GrowMore makes money

- Analysts each cover ~15 Indian public companies in a specific industry (IT services, banking, energy, consumer, etc.)
- They produce written research reports, financial models, and stock-level recommendations
- Asset-management clients pay for the reports and for the right to call the analyst with questions
- Reputation is everything — a single bad call dents the franchise

## How they add value

- Their clients (portfolio managers at funds) don't have the bandwidth to read every annual report, quarterly filing, earnings transcript, and industry filing for the companies they invest in
- GrowMore's analysts have already done that reading and turned it into actionable summaries
- The value is *condensation*: turning thousands of pages into a one-page thesis the PM can act on

## The problem

Every GrowMore analyst spends roughly **half of every week** doing source-document intake — opening annual reports, SEBI filings, and exchange disclosures, scanning for the sections they care about (risk factors, MD&A, business segments), copy-pasting passages, comparing year-over-year. Only after that intake work can they produce any original analysis.

The intake work is:

- Boring
- Necessary (you can't analyze what you haven't read)
- Repetitive across analysts (multiple analysts read the same Reliance Industries annual report every May)
- The biggest single drag on analyst output

Hiring more analysts doesn't fix it — the intake bottleneck scales linearly with coverage. They want to fix the bottleneck.

## What they want

An internal chatbot — call it **Document Copilot** — where any GrowMore analyst can:

- Ask questions in plain English about any filing in GrowMore's curated corpus
- Get a sourced answer that cites the specific filing and the specific page
- Trust the answer enough to base downstream analysis on it
- Use it from a browser, logged in with their GrowMore email address
- See their own past conversations

## Example analyst questions

The current sample corpus contains annual reports and exchange filings for Reliance Industries, TCS, HDFC Bank, Infosys, and ITC across fiscal years 2021–2025. The bot should be able to handle questions like these with cited answers and underlying passages:

1. Across Reliance Industries' 2021–2025 annual reports, how did the revenue mix between Reliance Jio, Reliance Retail, O2C (oil-to-chemicals), and Oil & Gas change, and which segment appears to have contributed most to any mix shift?
2. For TCS, compare revenue growth and operating margin across verticals such as BFSI, Retail & CPG, Manufacturing, and Communications/Media/Technology from 2021–2025. In which years did one vertical appear to drag or outperform the others?
3. How did HDFC Bank describe deposit growth, CASA trends, asset quality, and provisioning across fiscal 2021 through fiscal 2025?
4. Across Infosys' 2021–2025 filings, what changed in the way the company describes digital transformation deals, cloud revenue, and large-deal wins?
5. For ITC, how did revenue and segment profitability differ across FMCG (excluding cigarettes), Cigarettes, Paperboards & Packaging, Hotels, and Agri Business across the available annual reports?
6. Which of the five companies added, removed, or materially changed risk-factor language related to data privacy, digital competition, supply chain concentration, ESG regulation, or financial sector regulation between 2021 and 2025?
7. For Reliance Industries and Infosys, what do the filings say about customer concentration or dependence on key clients/partnerships, and did the wording become more or less urgent over time?
8. Compare capital expenditures and investment commitments for Reliance Industries, TCS, HDFC Bank, and Infosys. What do the filings imply about the scale and timing of digital/telecom/banking infrastructure investment?
9. For each company, summarize the most important geographic revenue exposures disclosed in the latest annual report, then identify any year-over-year changes that could matter to an analyst.
10. If an analyst asks whether the filings prove that AI/digital transformation improved margins for any of these companies, what evidence exists in the corpus, and where should the bot refuse to infer beyond the filings?

## What "trust" means here

This is a research firm. Their entire business is being right. The bot must:

- **Never invent facts.** If the answer isn't in the corpus, it says so.
- **Always cite.** Every claim links to the source filing + page.
- **Show the underlying passage** so the analyst can verify in one click.

A wrong but confident answer is worse than no answer. Hallucinations kill the product.

## Constraints

- Corpus: Annual reports, SEBI filings, and exchange disclosures (NSE/BSE) for NSE 500 companies, 2020–2025
- Source: Company investor relations pages, BSE/NSE filings, and SEBI EDGAR-equivalent public disclosures
- Users: ~40 GrowMore analysts, plus a few partners
- Login: GrowMore email addresses (no SSO required)
- Hosting: must run on a small/medium cloud footprint; GrowMore has no infra team

## Out of scope (explicitly)

- Trading recommendations or stock picks
- External data sources (no news, no social, no alternative data)
- Anything generating analysis not grounded in the corpus
- Multi-tenant / multi-client. This is GrowMore-internal only.
- Billing, plans, paywalls
- Mobile app

## Definition of done

The analyst pilot group (5 senior analysts) tries it for a week and reports it saves them at least 3 hours per analyst per week. If yes, GrowMore rolls it out firm-wide.
