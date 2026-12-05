# ONMedBench website

Quarto website that presents the benchmark and its results. All tables and figures
are computed at render time from the aggregate files in `../results/` (including
`results/baselines/` and `results/posthoc_medication/`, the analyses added after the results), so they
update when the results change. No case, prompt or answer key is read.

## Render

Requirements: [Quarto](https://quarto.org) 1.8 or later and R with the packages
dplyr, tidyr, readr, ggplot2, scales, knitr and rmarkdown.

From the repository root:

```bash
quarto preview website   # live preview while editing
quarto render website    # builds website/_site/
```

`R/write_packages_bib.R` runs before every render and writes `packages.bib`
(citations for R and the R packages at the installed versions).

## Files

| File | Contents |
|---|---|
| `_quarto.yml` | Site settings, navigation, footer, bibliography |
| `index.qmd` | Overview: what the benchmark tests, headline figure and findings |
| `benchmark.qmd` | Task hierarchy, suites, how cases were made, grading, models |
| `results.qmd` | Tables and figures for both splits, baselines, human baseline, stability, paired differences, secondary metrics, cost |
| `related.qmd` | Related work: literature, benchmarks and repositories, and how each relates to ONMedBench |
| `benchcard.qmd` | Bench card and BetterBench checklist |
| `references.qmd` | Software citations and the full reference list |
| `R/helpers.R` | Data loading, display labels, formatting, Wilson intervals, plot theme |
| `assets/theme.scss` | Colours, type and layout |
| `references.bib` | Literature, forms, software (R packages go in the generated `packages.bib`) |

## Design rules

- Printed-form grammar: slate ink for structure, ballpoint blue (`#2346A0`) for data,
  pale green-grey (`#EAF1EF`) for section strips, highlighter only for caveats.
- Raleway for headings and labels, Source Serif 4 for body text. No all-caps labels.
- Never show a variable name: use the label maps in `R/helpers.R`.
- Percentages with one decimal; thousands with commas; every table and figure has a
  caption that explains it without the surrounding text.
- No boxplots.

## Open items

Search for `TODO(team)` in this folder. Main ones:

- Rewrite all prose in the team's own words.
- Contact person; full author names in the footer.
- Decide how the site is published and whether the repository becomes public.
