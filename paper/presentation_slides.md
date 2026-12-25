# Research Presentation Slide Deck

## Slide 1: Title
- Educational Attainment, Earnings, and Economic Mobility: An Empirical Analysis of Massachusetts
- Data: U.S. Census ACS 1-Year PUMS (2019, 2021–2024), BLS CPS (2024), FRED

## Slide 2: Motivation — Two Massachusetts Economies
- Statewide BA+ attainment: **48.30%** (2024)
- Needham/Wellesley/Westwood median: **$139,800** vs. Mattapan/Roxbury: **$48,215**
- Core question: How strong are credential premiums—especially for associate degrees—once demographics, hours, and geography are controlled?

## Slide 3: Theoretical Foundations
- Human Capital (Becker 1964; Mincer 1974): schooling raises productivity
- Signaling & Credential-Completion Premiums (Spence 1973): credentials convey discrete signals
- Community College Returns (Kane & Rouse 1995; Belfield & Bailey 2011; Jepsen et al. 2014)

## Slide 4: Data & Reproducible Pipeline
- 364,507 authentic person records across 5 ACS waves (2020 omitted due to non-release)
- 139,569 prime-age (25–64) workers; 28,508 in 2024 (22,821 FTFY)
- Constant 2024 USD via Census `ADJINC` + FRED `CPIAUCSL`

## Slide 5: 2024 Earnings — MA vs. U.S. BLS
- Associate Degree: **$69,037** MA vs. **$57,148** U.S. (**+20.80%**)
- Bachelor's Degree: **$96,449** MA vs. **$80,236** U.S. (**+20.21%**)
- Graduate/Prof: **$111,678** MA vs. **$98,852** U.S. (**+12.97%**)

## Slide 6: Econometric Results (M1–M6)
- M1 Linear Schooling: +12.95%/yr ($R^2 = 0.1490$, AIC = 77,219.3)
- M2 Categorical Indicators: AIC drops **382.2 points** ($R^2 = 0.1606$)
- M3 Extended Controls (WLS + HC3): Associate **+17.69%**, Bachelor's **+62.69%**, Grad **+97.51%** ($R^2 = 0.4285$)

## Slide 7: Diagnostics & Robustness
- Breusch–Pagan LM = 721.90 ($p = 5.13 \times 10^{-140}$) → HC3 SEs essential
- Associate premium holds across OLS (+21.23%), FTFY (+15.27%), trimmed (+17.63%), and hourly (+16.80%)

## Slide 8: Limitations & Next Steps
- Observational associations, NOT causal effects
- Future work: MA administrative transcript-to-wage linkages with field-of-study identifiers and quasi-experimental designs
