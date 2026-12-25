# Educational Attainment, Earnings, and Economic Mobility: An Empirical Analysis of Massachusetts

**Author:** Wilfred  
**Version:** Archival v1.0 Baseline (superseded by Working Paper v4.0 / v5.2 Disclosures — December 25, 2026)  
**Current Working Paper PDF (v4.2, v5.2 disclosures):** https://drive.google.com/file/d/1I3bmBHKlpW4YteNvFhGIuHJFM00oS4Pt/view?usp=drivesdk  
**Current Research Brief 1 PDF (v5.2 disclosures):** https://drive.google.com/file/d/1aV80WAGuzXUkZu5jM47PF6diA7qKhAuK/view?usp=drivesdk  
**Data Sources:** U.S. Census Bureau ACS 1-Year PUMS (Massachusetts, 2019 & 2021–2024; 80 official SDR replicate weights `PWGTP1`–`PWGTP80` in v3/v4); New England 6-state 2024 ACS 1-Year PUMS; U.S. BLS CPS (2024); FRED (`MEHOINUS{ST}A672N` CPS ASEC real median HH income in 2025 C-CPI-U $, LAUS unemployment/LFP, BEA 2024 RPP); U.S. Dept. of Education College Scorecard (`latest.*` snapshot)  
**JEL Classifications:** I24, I26, J24, J31, R12

> **Version & Disclosure Sync Note (v5.2.0):** The body below preserves the original **v1.0** Massachusetts baseline draft (2019–2024 HC3 estimates). For the current **v4.0 / v5.2** release, see the regenerated Working Paper PDF linked above and the live platform. Key v5.2 updates include: exact sample cutoff `wagp_real2024 >= $1,000` (not nominal `WAGP`); MA `+9.52%` no-region-FE reconciliation (`[+4.99%, +14.25%]` SDR-80 vs. `[+4.27%, +15.03%]` HC3); employment Logit (`OR = 1.993`) estimated via **unweighted MLE** (LPM `+11.11 pp` uses `PWGTP` + 80-rep SDR); **higher probability of employment** (cross-sectional, not employment stability over time); 3-state BH-FDR subgroup reporting (`12` Significant, `3` Nominal only, `12` Inconclusive); National Atlas `CPS ASEC` / `2025 C-CPI-U $` via FRED labeling; and **Retrospective Analysis Specification** (`docs/pre_analysis_plan.md`, not externally preregistered).

## Abstract

Massachusetts operates one of the most heavily credentialed labor markets in the United States. Nearly half (48.30%) of residents aged 25 and older hold at least a bachelor's degree in 2024. That headline obscures two questions that matter directly for students, community colleges, and state policymakers: how much do associate degrees earn relative to incomplete college coursework and high school diplomas, and how evenly do earnings premiums spread across Massachusetts communities? Using 364,507 person-level microdata records from five waves of the U.S. Census Bureau American Community Survey (ACS) 1-Year Public Use Microdata Sample (PUMS) for Massachusetts (2019, 2021–2024)—deflated to constant 2024 dollars via Census `ADJINC` and FRED `CPIAUCSL`—this study estimates survey-weighted descriptive benchmarks, Welch hypothesis tests, six Mincer-style log-earnings regressions with HC3 heteroskedasticity-robust standard errors, quantile regressions, and robustness checks across all 54 2020-vintage Public Use Microdata Areas (PUMAs). In 2024, full-time, full-year (FTFY) associate degree holders earned a weighted median of $69,037—19.30% above high school graduates ($57,869), 13.33% above workers with some college and no degree ($60,915), and 20.80% above annualized U.S. BLS median weekly earnings for associate holders ($57,148). In extended weighted least squares models controlling for potential experience, sex, marital status, nativity, race/ethnicity, weekly hours, and region ($N = 28,508$, $R^2 = 0.4285$), an associate degree is associated with +17.69% higher annual wage earnings ($\beta = 0.16288$, HC3 SE $= 0.02276$, $p = 8.22 \times 10^{-13}$), while bachelor's (+62.69%) and graduate/professional degrees (+97.51%) widen sharply at the upper tail of the conditional earnings distribution. Across PUMAs, median prime-age earnings span a 2.9-fold gap—from $139,800 in Needham, Wellesley, and Westwood (82.27% BA+) to $48,215 in Mattapan and Roxbury (25.25% BA+). Because these estimates derive from observational cross-sections lacking quasi-experimental instruments, they quantify conditional labor-market associations rather than causal returns.

## 1. Introduction

Between Needham and Mattapan lies roughly ten miles of commuter rail and a $91,585 chasm in median prime-age earnings. That contrast captures the central tension of the modern Massachusetts economy. On statewide averages, the Commonwealth looks like an unmatched human-capital engine: high educational attainment, deep life-sciences and higher-education clusters, and median wages well above national benchmarks. Yet aggregate averages conceal sharp non-linearities between degree tiers, persistent disparities across demographic groups, and steep geographic stratification between knowledge-economy suburbs and post-industrial Gateway Cities.

This project investigates three linked empirical questions:

1. **Primary Research Question:** How do conditional earnings premiums across educational attainment tiers—particularly associate degrees relative to high school diplomas and incomplete college—behave in Massachusetts' labor market, and how do Massachusetts earnings levels compare with U.S. national benchmarks?
2. **Distributional Question:** Do conditional returns to associate, bachelor's, and graduate degrees stay constant across low, median, and high earners, or do they widen at the upper tail?
3. **Spatial Question:** How closely does sub-state educational attainment align with local median earnings across Massachusetts' 54 official 2020-vintage PUMAs?

Our empirical strategy deliberately pairs canonical human-capital theory with modern diagnostic discipline. Rather than running a single unverified regression, we assemble a reproducible five-wave microdata pipeline, audit data quality and top-coding, deflate all nominal values to constant 2024 dollars, test for heteroskedasticity and non-normality, and evaluate stability across unweighted, FTFY-only, outlier-trimmed, and hourly-wage specifications.

## 2. Literature Review

### 2.1 Human Capital Theory and the Mincer Earnings Function

Becker (1964) formalized schooling and on-the-job training as productive investments analogous to physical capital: workers incur direct tuition and forgone earnings today to acquire skills that raise marginal productivity tomorrow. Mincer (1974) translated Becker's framework into the workhorse log-linear earnings equation linking log wages linearly to years of schooling and quadratically to labor-market experience. The quadratic term captures diminishing marginal returns to experience and produces the familiar concave age-earnings profile.

### 2.2 Signaling and Sheepskin Effects

Spence (1973) challenged pure human-capital interpretations by demonstrating that credentials can convey information about pre-existing productivity even without teaching directly marketable skills. If schooling is less costly for high-ability individuals, diplomas serve as separating signals in an asymmetric-information labor market. Empirically, pure Mincer linearity implies that every year of schooling yields the same percentage return. By contrast, signaling or "sheepskin" effects predict discrete jumps upon completing a credential—meaning an associate degree should earn noticeably more than the same time spent in college without a degree.

### 2.3 Causal Identification and Omitted-Variable Bias

Card (1999) synthesized instrumental-variables, twin-study, and institutional-change literatures to assess how severely ordinary least squares (OLS) Mincer estimates suffer from ability bias. Card found that identical-twin studies suggest a modest upward ability bias (on the order of 10%), while IV estimates exploiting compulsory schooling laws or college proximity often exceed OLS by 20–40%—likely reflecting higher marginal returns for credit-constrained students and measurement error attenuation. Crucially for observational studies like ours, Card's survey underscores why cross-sectional regression coefficients must never be labeled causal without an exogenous identification strategy.

### 2.4 Skill-Biased Technical Change and Wage Polarization

Goldin and Katz (2008) framed twentieth-century U.S. inequality as a race between educational supply and skill-biased technological demand. When high school and college expansion outpaced technology, inequality compressed; when attainment growth slowed after 1980, college wage premiums surged. Autor, Katz, and Kearney (2008) documented that post-1987 wage dispersion polarized, with upper-tail (90/50) inequality rising steadily while lower-tail (50/10) dispersion slowed or reversed.

### 2.5 Community College and Associate Degree Returns

Kane and Rouse (1995) used National Longitudinal Study of the High School Class of 1972 transcript data to estimate labor-market returns to two- and four-year college credits and credentials, finding meaningful wage gains per credit as well as positive credential premiums. Belfield and Bailey (2011) reviewed the empirical community college literature and documented consistent positive earnings returns to completing an associate degree relative to a high school diploma, alongside wide heterogeneity by field of study and gender. Using administrative data, Jepsen, Troske, and Coomes (2014) confirmed substantial returns to associate degrees and diplomas, with particularly pronounced variation across technical, healthcare, and humanities fields and positive employment effects for women.

### 2.6 Massachusetts and New England Regional Context

Wu and Liu (2026), in a Federal Reserve Bank of Boston New England Public Policy Center report drawing on four decades of administrative wage records (1980–2024), showed that New England posted the largest per capita personal income growth among U.S. census divisions alongside rapid gains in bachelor's and advanced degree attainment. They also documented steeper experience-wage growth for more educated workers and potential local wage spillovers. This paper complements that macro-regional work with recent microdata disaggregation across associate degrees, incomplete college, occupational groups, and all 54 Massachusetts PUMAs.

## 3. Hypotheses

Grounded in the literature above, we pre-specify four testable hypotheses:

- **H1 (Credential / Sheepskin Hypothesis):** Holding experience and demographic covariates constant, associate degree holders earn statistically significantly more than both high school graduates and workers with "some college, no degree," rejecting a purely linear years-of-schooling specification ($AIC_{M2} < AIC_{M1}$).
- **H2 (Regional Level Premium Hypothesis):** Full-time, full-year Massachusetts workers earn higher real median wages than U.S. national BLS CPS medians across every major credential tier.
- **H3 (Upper-Tail Widening Hypothesis):** Conditional log-earnings premiums for bachelor's and graduate degrees are larger at the 75th percentile ($q = 0.75$) than at the 25th percentile ($q = 0.25$) in quantile regression.
- **H4 (Spatial Stratification Hypothesis):** Median earnings across Massachusetts PUMAs exhibit wide dispersion closely aligned with local bachelor's-or-higher attainment shares.

## 4. Data and Sample Construction

### 4.1 Primary Microdata and Macroeconomic Sources

1. **U.S. Census Bureau ACS 1-Year PUMS (Massachusetts, FIPS 25):** Five person-level waves—2019 ($n = 70,579$), 2021 ($n = 73,108$), 2022 ($n = 73,077$), 2023 ($n = 73,126$), and 2024 ($n = 74,617$)—totaling **364,507** raw person records. Files were retrieved directly from `www2.census.gov/programs-surveys/acs/data/pums/` on December 24, 2026 (SHA-256 hashes logged in `data/raw/acquisition_manifest.json`). Note: the Census Bureau did not release a standard 2020 1-Year ACS PUMS file due to COVID-19 response disruptions; 2020 is intentionally excluded from trend panels.
2. **Official 2020 Census PUMA Names (Massachusetts):** All 54 2020-vintage PUMA titles extracted from `www2.census.gov/geo/pdfs/reference/puma2020/2020_PUMA_Names.pdf`.
3. **Federal Reserve Economic Data (FRED):** 20 public CSV series including `CPIAUCSL` (CPI-U, 1947–2026), `MAUR` / `UNRATE` (MA vs. U.S. unemployment), `MEHOINUSMAA672N` / `MEHOINUSA672N` (real median household income), `MANA` / `PAYEMS` (total nonfarm employment), and national weekly earnings/unemployment series by education.
4. **U.S. Bureau of Labor Statistics (BLS) CPS Benchmarks (2024):** Official 2024 annual average median usual weekly earnings for full-time wage and salary workers aged 25+ (`bls.gov/careeroutlook/2025/data-on-display/education-pays.htm` and Table 37b, `cpsaat37b.htm`), annualized by multiplying weekly medians by 52 weeks for scale comparison with MA FTFY annual wages.

### 4.2 Inflation Adjustment and Analytic Samples

Every nominal wage (`WAGP`) and personal income (`PINCP`) observation is adjusted into **constant 2024 U.S. dollars** in two steps:

$$W_{i,t}^{\text{real 2024}} = W_{i,t}^{\text{nominal}} \times \left(\frac{\text{ADJINC}_{i,t}}{1{,}000{,}000}\right) \times \left(\frac{\overline{\text{CPI-U}}_{2024}}{\overline{\text{CPI-U}}_{t}}\right)$$

No duplicate `(ACS_YEAR, SERIALNO, SPORDER)` records were detected in any wave. Our primary regression sample restricts to **prime-age (25–64) employed wage earners** with real annual wage earnings $\ge \$1,000$ and valid educational attainment ($N = 28,508$ in 2024, weighted $2,892,638$; $N = 139,569$ pooled 2019–2024). A **full-time, full-year (FTFY)** subsample (`WKHP >= 35` and `WKWN >= 50`; $N = 22,821$ in 2024) supports apples-to-apples comparisons against BLS full-time benchmarks and robustness checks.

## 5. Econometric Methodology

### 5.1 Core Specifications

Let $y_i = \ln(W_i^{\text{real 2024}})$ denote log real annual wage earnings and $E_i = \max(0, \min(60, \text{Age}_i - S_i - 6))$ denote Mincer potential labor-market experience. All main models are estimated by survey-weighted least squares (WLS) using normalized person weights $w_i = \text{PWGTP}_i / \overline{\text{PWGTP}}$ and **HC3 heteroskedasticity-robust standard errors**:

- **M1 (Baseline Mincer):** $y_i = \beta_0 + \beta_1 S_i + \beta_2 E_i + \beta_3 E_i^2 + \varepsilon_i$
- **M2 (Categorical / Sheepskin):** $y_i = \beta_0 + \sum_{k} \gamma_k D_{ik} + \beta_2 E_i + \beta_3 E_i^2 + \varepsilon_i$, with reference group High School / GED.
- **M3 (Extended Demographics & Region):** Adds female, married, native-born indicators, race/ethnicity dummies, $\ln(\text{WKHP}_i)$, and 5 Massachusetts regional dummies (reference: Suffolk / Boston Metro).
- **M4 (Full Structural):** Adds broad occupation (SOC) and industry (NAICS) fixed effects.
- **M5 (Interaction Model):** Adds $D_{ik} \times \text{Female}_i$ and $D_{ik} \times E_i$ interactions to test heterogeneity across sex and experience.
- **M6 (Pooled 2019–2024 Panel):** Estimates M3's core demographic/hours specification on $N = 139,569$ pooled prime-age workers with ACS year fixed effects (reference: 2019).

For any indicator coefficient $\hat{\gamma}_k$, the **exact percentage difference** relative to the reference group is computed via Halvorsen–Palmquist transformation:

$$\%\Delta_k = \left(\exp(\hat{\gamma}_k) - 1\right) \times 100\%$$

### 5.2 Quantile Regression and Diagnostic Suite

To examine distributional heterogeneity beyond the conditional mean, we estimate unweighted Koenker–Bassett quantile regressions at $q \in \{0.25, 0.50, 0.75\}$ (noting explicitly that `statsmodels.QuantReg` does not accept analytic survey weights). On the unweighted OLS equivalent of M3, we test:

- **Heteroskedasticity:** Breusch–Pagan LM test
- **Residual Normality:** Jarque–Bera test
- **Multicollinearity:** Variance Inflation Factors (VIF)

## 6. Empirical Results

### 6.1 Descriptive Benchmarks: Massachusetts vs. U.S. (2024)

In 2024, Massachusetts adults aged 25+ ($5,076,428$ weighted) show **48.30%** bachelor's-or-higher attainment and **7.16%** associate degree attainment. Table 1 compares weighted MA FTFY median annual wages against annualized U.S. BLS weekly medians.

| Educational Attainment | MA FTFY $n$ | MA FTFY Median (2024 USD) | Premium vs. HS (MA) | U.S. BLS Annualized | MA vs. U.S. (%) |
|---|---:|---:|---:|---:|---:|
| Less than High School | 805 | $50,763 | -12.28% | $38,376 | +32.28% |
| High School / GED | 3,494 | $57,869 | 0.00% | $48,360 | +19.66% |
| Some College, No Degree | 2,459 | $60,915 | +5.26% | $53,040 | +14.85% |
| **Associate Degree** | **1,515** | **$69,037** | **+19.30%** | **$57,148** | **+20.80%** |
| Bachelor's Degree | 7,483 | $96,449 | +66.67% | $80,236 | +20.21% |
| Graduate / Professional | 7,065 | $111,678 | +92.98% | $98,852* | +12.97% |

*Note: The U.S. BLS benchmark of $98,852/yr ($1,901/wk × 52) is the official combined **Advanced degree** median (19,911k workers) published in BLS CPS Table 37b (`https://www.bls.gov/cps/cpsaat37b.htm`). By sub-tier in BLS Education Pays (2024) (`https://www.bls.gov/careeroutlook/2025/data-on-display/education-pays.htm`), weekly medians are: Master's $1,840/wk ($95,680/yr), Professional $2,363/wk ($122,876/yr), and Doctoral $2,278/wk ($118,456/yr). Both BLS tables were transcribed from official published HTML pages.*

Massachusetts exceeds U.S. national benchmarks across all six tiers, supporting **H2**. Notably, the **associate degree premium over incomplete college** is $8,122 (+13.33%) among FTFY workers—almost triple the gap between some college and a high school diploma ($3,046).

### 6.2 Welch Hypothesis Tests (2024 Prime-Age Workers)

Unconditional two-sample Welch $t$-tests on log real wage earnings reject equality of means across every adjacent credential boundary:

- Associate vs. High School / GED: $\Delta_{\text{mean}} = +\$11,698$, $\Delta_{\ln} = +0.2065$ (+22.94%), $t = 9.699$, $p = 5.45 \times 10^{-22}$.
- Associate vs. Some College, No Degree: $\Delta_{\text{mean}} = +\$6,814$, $\Delta_{\ln} = +0.1381$ (+14.81%), $t = 6.001$, $p = 2.12 \times 10^{-9}$.
- Bachelor's vs. Associate: $\Delta_{\text{mean}} = +\$40,219$, $\Delta_{\ln} = +0.3613$ (+43.52%), $t = 18.185$, $p = 2.63 \times 10^{-70}$.
- Graduate / Professional vs. Bachelor's: $\Delta_{\text{mean}} = +\$28,160$, $\Delta_{\ln} = +0.2297$ (+25.82%), $t = 17.474$, $p = 8.53 \times 10^{-68}$.

### 6.3 Econometric Model Comparison (M1–M6)

| Model | Specification | $N$ | $R^2$ | Adj. $R^2$ | AIC | BIC | RMSE |
|---|---|---:|---:|---:|---:|---:|---:|
| M1 | Baseline Mincer (Linear Schooling) | 28,508 | 0.1490 | 0.1489 | 77,219.3 | 77,252.3 | 0.8395 |
| M2 | Categorical Education (Sheepskin) | 28,508 | 0.1606 | 0.1604 | 76,837.1 | 76,903.2 | 0.8338 |
| M3 | Extended Demographics & Region | 28,508 | 0.4285 | 0.4281 | 65,904.7 | 66,078.1 | 0.6881 |
| M4 | Full Controls (+ Occ & Industry FE) | 28,508 | 0.4904 | 0.4897 | 62,678.3 | 63,025.1 | 0.6501 |
| M5 | Interactions (Edu × Sex & Edu × Exp) | 28,508 | 0.4291 | 0.4285 | 65,891.4 | 66,147.4 | 0.6879 |
| M6 | Pooled 2019–2024 Panel (+ Year FE) | 139,569 | 0.4220 | 0.4219 | 325,540.4 | 325,737.3 | 0.7017 |

In **M1**, each additional year of schooling is associated with +12.95% higher wage earnings ($\hat{\beta}_1 = 0.12176$, SE $= 0.00251$), with experience peaking near 31.7 years ($\hat{\beta}_2 = 0.03616$, $\hat{\beta}_3 = -0.00057$). Replacing linear schooling with categorical indicators (**M2**) cuts AIC by **382.2 points**, confirming strong credential non-linearity (**H1**). In **M3**, the associate degree coefficient stays tightly anchored at $\hat{\gamma}_{AA} = 0.16288$ (**+17.69%**, SE $= 0.02276$, $p = 8.22 \times 10^{-13}$), while bachelor's is **+62.69%** and graduate/professional is **+97.51%**.

### 6.4 Distributional Heterogeneity (Quantile Regression)

Conditional premiums relative to high school / GED expand across the earnings distribution, confirming **H3**:

- **Associate Degree:** +20.00% ($q = 0.25$) $\to$ +26.76% ($q = 0.50$) $\to$ +27.18% ($q = 0.75$).
- **Bachelor's Degree:** +64.40% ($q = 0.25$) $\to$ +85.28% ($q = 0.50$) $\to$ +99.04% ($q = 0.75$).
- **Graduate / Professional:** +107.43% ($q = 0.25$) $\to$ +125.46% ($q = 0.50$) $\to$ +140.66% ($q = 0.75$).

### 6.5 Spatial Stratification Across Massachusetts Regions and PUMAs

Across the six economic regions (2024), median prime-age earnings track BA+ concentration closely (**H4**):

- **Middlesex / MetroWest:** $86,296 median (60.39% BA+, 5.13% AA)
- **Norfolk & Plymouth / South Shore:** $81,220 median (52.99% BA+, 6.78% AA)
- **Suffolk / Boston Metro:** $71,068 median (51.52% BA+, 4.72% AA)
- **Essex / North Shore:** $65,991 median (43.75% BA+, 7.72% AA)
- **Bristol & Cape/Islands:** $62,946 median (38.57% BA+, 9.68% AA)
- **Central & Western MA:** $62,946 median (38.60% BA+, 8.99% AA)

At the PUMA level, the highest-earning area—**Norfolk County NW (Needham, Wellesley & Westwood)**—posts an $139,800 median (82.27% BA+), whereas **Boston City (Mattapan & Roxbury)** records $48,215 (25.25% BA+), a 2.9× ratio. Notably, associate degrees represent nearly twice the workforce share in Bristol/Cape (9.68%) and Central/Western MA (8.99%) as in Suffolk (4.72%).

### 6.6 Diagnostics and Robustness Checks

On M3's unweighted OLS diagnostic model ($N = 28,508$):
- **Breusch–Pagan LM = 721.90 ($p = 5.13 \times 10^{-140}$):** Strongly rejects homoskedasticity, justifying HC3 robust SEs.
- **Jarque–Bera = 19,462.45 ($p < 10^{-300}$):** Residuals exhibit heavy tails and non-normality, motivating quantile regression alongside asymptotic inference.
- **VIF:** Maximum non-polynomial VIF is **2.55** (no harmful multicollinearity outside expected `pot_exp`/`pot_exp_sq` correlation).

Across five robustness checks, the conditional **associate degree** premium remains tightly bounded:
- Main M3 (WLS, Prime-Age 25–64): **+17.69%** ($N = 28,508$)
- Unweighted OLS: **+21.23%** ($N = 28,508$)
- FTFY Only: **+15.27%** ($N = 22,821$)
- Trimmed Outliers (0.5%–99.5%): **+17.63%** ($N = 28,365$)
- Hourly Wage DV: **+16.80%** ($N = 28,169$)

## 7. Limitations and Non-Causal Interpretation

1. **No Causal Identification:** ACS PUMS lacks cognitive test scores, parental income, high school quality, or random assignment. Estimated coefficients reflect *conditional earnings associations* that blend human capital, signaling, selection, and family background.
2. **Missing Field of Study for Sub-Baccalaureate Degrees:** Census `FOD1P` records bachelor's majors only. Community college returns vary dramatically across healthcare, IT, skilled trades, and liberal arts (Jepsen et al., 2014).
3. **Top-Coding & Missing 2020 Wave:** Census top-codes extreme wages ($751,285 in 2024 constant dollars), slightly compressing upper-tail variances. Standard 2020 1-Year ACS PUMS was not released.
4. **PUMA Vintage Shift:** Geographic boundaries shifted from 2010 to 2020 Census definitions starting in the 2022 ACS; cross-year PUMA mapping is avoided by restricting PUMA tables to 2024.
5. **MA vs. U.S. Data Source Asymmetry:** MA medians come from ACS annual wage microdata (`WAGP`), whereas U.S. benchmarks come from BLS CPS usual weekly earnings multiplied by 52. Differences in sampling frames and top-coding warrant cautious comparison.

## 8. Conclusion

Massachusetts rewards completed credentials steeply—and unequally. An associate degree does not match a bachelor's degree on average, yet it clears a meaningful, statistically robust bar above both high school graduation (+17.69% conditional in M3) and incomplete college coursework ($69,037 vs. $60,915 FTFY median). For students outside the Greater Boston innovation corridor, where associate credentials constitute nearly one in ten workers, community college completion offers an accessible economic step. Future work should link longitudinal Massachusetts Department of Higher Education transcripts with UI wage records and deploy quasi-experimental designs to separate causal skill acquisition from selection.

## References

- Autor, D. H., Katz, L. F., & Kearney, M. S. (2008). Trends in U.S. Wage Inequality: Revising the Revisionists. *The Review of Economics and Statistics*, 90(2), 300–323.
- Becker, G. S. (1964). *Human Capital: A Theoretical and Empirical Analysis, with Special Reference to Education* (1st ed.). National Bureau of Economic Research.
- Belfield, C. R., & Bailey, T. (2011). The Benefits of Attending Community College: A Review of the Evidence. *Community College Review*, 39(1), 46–68. https://doi.org/10.1177/0091552110395575
- Card, D. (1999). The Causal Effect of Education on Earnings. In *Handbook of Labor Economics* (Vol. 3, pp. 1801–1863). Elsevier.
- Goldin, C., & Katz, L. F. (2008). *The Race between Education and Technology*. Harvard University Press.
- Jepsen, C., Troske, K., & Coomes, P. (2014). The Labor-Market Returns to Community College Degrees, Diplomas, and Certificates. *Journal of Labor Economics*, 32(1), 95–121. https://doi.org/10.1086/671809
- Kane, T. J., & Rouse, C. E. (1995). Labor-Market Returns to Two- and Four-Year College. *American Economic Review*, 85(3), 600–614.
- Mincer, J. A. (1974). *Schooling, Experience, and Earnings*. National Bureau of Economic Research.
- Spence, M. (1973). Job Market Signaling. *The Quarterly Journal of Economics*, 87(3), 355–374. https://doi.org/10.2307/1882010
- U.S. Bureau of Labor Statistics. (2025). *Education Pays, 2024: Career Outlook Data on Display*. https://www.bls.gov/careeroutlook/2025/data-on-display/education-pays.htm
- U.S. Bureau of Labor Statistics. (2026). *Median Weekly Earnings of Full-Time Wage and Salary Workers 25 Years and Over by Sex and Educational Attainment (Table 37b)*. https://www.bls.gov/cps/cpsaat37b.htm
- Wu, P., & Liu, A. (2026). *Educational Attainment and Wage Growth in New England: Evidence from Four Decades of Administrative Wage Records* (New England Public Policy Center Research Report 26-1). Federal Reserve Bank of Boston.
