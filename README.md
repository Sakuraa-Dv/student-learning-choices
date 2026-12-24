# Student learning choices

[![Survey replication](https://github.com/Sakuraa-Dv/student-learning-choices/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Sakuraa-Dv/student-learning-choices/actions/workflows/ci.yml)

**University of Sydney · DATA2002 · 2026**  
[R and Quarto report](report.qmd) · [Python replication](analysis.py) · [Data quality tests](test_analysis.py) · [Eason Wang](https://github.com/Sakuraa-Dv)

Students who chose a recorded revision lecture reported a **10.02-minute longer mean one-way commute** than those who attended on campus. The teaching team could use this finding to inform scheduling and retain a recording option. The survey did not measure whether recording lectures improves learning.

![Mean commutes of 44.01 minutes for recordings and 33.99 for campus, with learning pathway distributions by multitasking](findings.png)

## My role

I set up the shared report template, wrote the introduction, and worked on survey cleaning in R. I integrated teammates’ analyses into a Quarto report, drafted the conclusion, edited references and the AI disclosure, and standardised the presentation of the statistical tests. My project log documents five commits on my working branch. The research results below belong to the team.

## What we found

| Question | Responses | Evidence |
| --- | ---: | --- |
| Did commutes differ by revision format? | 576 | Recording (425) vs campus (151). Welch’s two-sided test gave a mean difference of 10.02 minutes, 95% CI 5.03 to 15.00, p < 0.001. |
| Did learning pathways differ by reported multitasking? | 664 | Pearson χ²(4) = 15.49, p = 0.0038. Pathway 5 accounted for 18.8% of multitaskers and 11.0% of non-multitaskers. |
| Was paid work associated with revision format? | 658 | Pearson χ² = 20.72. A 10,000-draw fixed-margin check gave p ≈ 0.014. The association was small (Cramér’s V = 0.102). |

The R report shuffles delivery labels. The Python replication samples contingency tables with the same margins, so its Monte Carlo p-value can differ slightly. Findings apply to this voluntary, self-reported sample. Selection effects and unmeasured differences between groups limit interpretation.

## Why the sample sizes differ

The supplied survey contained **673 responses and 24 columns**. The team used five fields. For the commute and employment analyses, we excluded five trips over 300 minutes, nine responses outside the five named pathways and one work week over 84 hours, in that order. This retained **658 responses (97.77%)**. Comparing recordings with campus attendance narrowed the first analysis to 576.

The multitasking question only required pathway and multitasking responses. Starting from the original survey retained six additional records that would otherwise have been excluded for unrelated travel or employment values.

## Run a synthetic example

The original coursework used R and Quarto. This portfolio adds an AI-assisted Python replication, seven automated tests and a new aggregate chart. The demo generates 800 fictional records in memory. Its results will differ from the class findings.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python analysis.py
```

### What the seven tests verify

[Three cleaning tests](test_analysis.py) check inclusive cutoffs, category validation and sample selection. [Four regression tests](test_replication.py) check negative inputs, question-specific missing values, CSV column selection and statistical output. A missing work-hours response, for example, should not remove an otherwise valid answer from the multitasking analysis.

[GitHub Actions](.github/workflows/ci.yml) runs these tests and the synthetic demo on Python 3.12 for pushes to main and pull requests. With the pinned dependencies, the fictional cohort produces **326, 676 and 674** observations for Q1, Q2 and Q3 respectively. The tests check the mean difference, confidence interval, chi-square statistics and effect size against this baseline. The workflow never needs the private survey.

## Authorised local analysis

Keep the original CSV outside this repository. Only users who already have permission to use the survey can reproduce the class results. With R, Quarto, tidyverse, ggdist, scales and knitr installed, set the local path before rendering.

```sh
export SURVEY_CSV="/absolute/path/to/private/survey.csv"
python analysis.py --survey "$SURVEY_CSV"
quarto render report.qmd
```

The Quarto source preserves the team's analysis and original AI disclosure. This edition replaces student IDs with a team credit, removes conversation links and uses an external data path. The raw survey, original Git history and rendered coursework are excluded. Keep locally rendered files private because some original plots show individual observations.
