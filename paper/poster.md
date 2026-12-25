# Research Conference Poster Content

**Title:** Educational Attainment, Earnings, and Economic Mobility: An Empirical Analysis of Massachusetts  
**Data:** U.S. Census ACS 1-Year PUMS (2019, 2021–2024; $N = 364,507$), BLS CPS 2024, FRED  

## Panel 1: Research Question & Motivation
- Do associate degrees confer a statistically significant earnings premium over high school diplomas and incomplete college in Massachusetts?
- How do MA earnings compare with U.S. national benchmarks and vary across 54 Massachusetts PUMAs?

## Panel 2: Headline Results (2024 Real USD)
- **MA FTFY Median Earnings:** Less than HS $50,763 | HS/GED $57,869 | Some College $60,915 | **Associate $69,037** | Bachelor's $96,449 | Graduate $111,678
- **MA vs. U.S. BLS:** +20.80% (Associate), +20.21% (Bachelor's), +12.97% (Graduate)
- **M3 WLS + HC3 Conditional Associate Premium:** **+17.69%** ($\beta = 0.16288$, SE $= 0.02276$, $p = 8.22 \times 10^{-13}$, $R^2 = 0.4285$)

## Panel 3: Distributional & Spatial Stratification
- **Quantile Regression (q25 → q75):** Bachelor's +64.40% → +99.04%; Associate +20.00% → +27.18%
- **54 MA PUMAs:** Needham/Wellesley/Westwood $139,800 (82.27% BA+) vs. Mattapan/Roxbury $48,215 (25.25% BA+) — a **2.9× gap**

## Panel 4: Key Diagnostics & Caveat
- Breusch–Pagan LM = 721.90 ($p = 5.13 \times 10^{-140}$) → HC3 robust SEs required
- Max non-polynomial VIF = 2.55 → no harmful multicollinearity
- **Caveat:** Observational associations, not causal treatment effects; no field-of-study code for associate degrees in ACS PUMS.
