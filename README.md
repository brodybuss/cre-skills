# CRE Skills

Claude skills for commercial real estate acquisitions work, by [Brody Buss](https://github.com/brodybuss).

A skill is a set of written instructions that teaches Claude how to do one kind of job well. Install these and Claude runs the job the same disciplined way every time, instead of improvising.

## What's included

### Deal Analyzer

Hand Claude an offering memorandum, a rent roll or a T-12 and say "analyze this deal". It works through seven phases and stops to ask you questions between them:

| Phase | What you get |
|---|---|
| 1. Intake and parsing | A deal folder, and every number pulled from your documents into one record |
| 2. 100-point score | Five categories of 20 points: pricing, tenancy and income, location and market, financial structure, risk and upside. Verdict: BUY, WATCH, HOLD / NEGOTIATE or PASS |
| 3. Financial analysis | Cap rate, DSCR, cash-on-cash, debt yield, a three-scenario IRR range, and a lease-by-lease rent roll by year in Excel |
| 4. Owner and property research | Seller entity, assessor records, permits, comps, from public records, with a list of what needs a paid service |
| 5. Refinement | Claude asks what it could not know (your real financing, tenant intel, your target) and re-runs the numbers |
| 6. Diligence checklist | Standard items plus the ones this deal's risks call for |
| 7. Export | An interactive HTML report and a Word document |

The cap rate is always derived from NOI and price, never taken from the broker's stated figure. Returns are always shown as a range, never a single number. If a comp or a market figure cannot be found, the skill says so instead of making one up.

See [examples/sample-scorecard.md](examples/sample-scorecard.md) for a worked example on a made-up property, with every number shown.

## Install

**Claude Code**

```
claude plugin marketplace add brodybuss/cre-skills
claude plugin install brodybuss-cre@brodybuss
```

**Claude apps (claude.ai, desktop)**

Download this repository as a zip (the green Code button, then Download ZIP) and add the `skills/deal-analyzer` folder as a skill in your Claude settings.

## Use

Attach your documents and say one of:

- "New deal. Here's the OM and rent roll."
- "Analyze this deal. My target is a 14% IRR on a 5-year hold."
- "Screen this property."

Tips:

- Give it your real financing terms as soon as you have them. Until then it uses placeholder terms and labels them as defaults.
- Lease abstracts beat the OM's rent roll. If you have them, attach them.
- It works best with a connected folder, so the deal folder and exports are saved where you can find them.

## What it does not do

- It is not investment, legal or tax advice. It organizes and checks a deal; the decision is yours.
- It does not replace diligence. Title, environmental, survey, estoppels and inspections are on the checklist because someone still has to do them.
- Owner research uses public business and property records only.

## Works with

Claude's built-in spreadsheet, Word and PDF skills, when available. Without them it writes the same content as Markdown and CSV.

## Repository layout

```
.claude-plugin/
  plugin.json          plugin name, version, author
  marketplace.json     lets people install by name
skills/
  deal-analyzer/
    SKILL.md           the skill itself
examples/
  sample-scorecard.md  worked example on a made-up property
CHANGELOG.md
CONTRIBUTING.md
PRIVACY.md
LICENSE
```

## Privacy

The plugin is instructions only. It has no server and sends nothing to its author. See [PRIVACY.md](PRIVACY.md).

## Contributing

Corrections, better thresholds and new skills are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Never post a real OM, rent roll or anything confidential in an issue.

## License

[MIT](LICENSE). Use it, change it, build on it.
