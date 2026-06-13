# BRFSS Diabetes Risk Factor Analysis

## Background

This project is a statistical analysis of BRFSS 2015 health survey data to examine factors associated with binary diabetes status. It is designed as a clean portfolio project for data analysis roles.

This project is for statistical analysis and educational portfolio purposes only. It does not provide medical advice, clinical diagnosis, or causal evidence.

## Research Questions

1. How do respondents with and without diabetes differ in health conditions, health behaviors, and demographic characteristics?
2. Are HighBP, HighChol, BMI, PhysActivity, Smoker, Sex, Age, Education, and Income statistically associated with diabetes status?
3. After controlling for multiple variables, which factors are associated with higher or lower diabetes odds?
4. Which statistically significant variables may have relatively small practical effects?

## Dataset

The analysis uses the BRFSS 2015 diabetes binary health indicators dataset.

Current full-data run:

- Sample size: 253,680
- Diabetes group: 35,346
- No diabetes group: 218,334
- Diabetes proportion: 13.93%

The full CSV is not intended to be uploaded to GitHub. To reproduce the full analysis locally, place it at:

```text
data/diabetes_binary_health_indicators_BRFSS2015.csv
```

A small sample file is included only for demo/testing:

```text
data/sample_diabetes_binary_health_indicators_BRFSS2015.csv
```

## Methodology

- Loaded either the full dataset or the demo sample using `pandas`
- Generated data overview and grouped descriptive statistics
- Compared diabetes vs no diabetes groups across health and demographic variables
- Fitted a multivariable logistic regression model using `statsmodels`
- Reported coefficients, odds ratios, 95% confidence intervals, and p-values
- Created simple `matplotlib` figures for group comparisons and odds ratios

Model outcome:

```text
Diabetes_binary
```

Model predictors:

```text
HighBP + HighChol + BMI + PhysActivity + Smoker + Sex + Age + Education + Income
```

## Key Findings

Based on the full-data outputs:

- Diabetes prevalence in the dataset was 13.93%.
- The diabetes group had higher HighBP prevalence than the no diabetes group: 75.27% vs 37.66%.
- The diabetes group had higher HighChol prevalence: 67.01% vs 38.43%.
- Mean BMI was higher in the diabetes group: 31.94 vs 27.81.
- Physical activity was lower in the diabetes group: 63.05% vs 77.69%.
- In the adjusted logistic regression, HighBP was associated with higher diabetes odds: OR = 2.54, 95% CI [2.47, 2.62].
- HighChol was associated with higher diabetes odds: OR = 2.00, 95% CI [1.94, 2.05].
- BMI was positively associated with diabetes odds: OR = 1.07 per BMI unit, 95% CI [1.07, 1.07].
- Physical activity was associated with lower diabetes odds: OR = 0.78, 95% CI [0.76, 0.80].
- Smoking was statistically significant but had a relatively small adjusted effect size: OR = 1.06, 95% CI [1.03, 1.09].
- Higher education and income were associated with lower diabetes odds after adjustment.

These are associations, not proof of causality.

## How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the analysis:

```bash
python src/analysis.py
```

Generated outputs are saved under:

```text
outputs/tables/
outputs/figures/
```

## Project Structure

```text
brfss-diabetes-risk-factor-analysis-clean/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── README.md
│   └── sample_diabetes_binary_health_indicators_BRFSS2015.csv
├── src/
│   └── analysis.py
├── outputs/
│   ├── figures/
│   └── tables/
├── docs/
│   ├── interview_notes.md
│   └── project_summary.md
└── references/
    ├── original_main_analysis.R
    └── variable_dictionary.md
```

## Limitations

- The analysis is observational, so it cannot establish causality.
- Variables are self-reported survey indicators and may contain reporting bias.
- Age, education, and income are encoded as ordinal categories, not exact numeric values.
- The logistic regression is intended for statistical interpretation, not clinical prediction.
- Very small p-values can occur with large samples, so effect size and confidence intervals should be interpreted together.

## What I Learned

- How to turn a course project into a clean, reproducible portfolio project
- How to compare groups using descriptive statistics
- How to fit and interpret logistic regression for a binary outcome
- How to explain odds ratios, confidence intervals, and p-values in practical language
- How to avoid overstating statistical associations as causal or clinical claims
