"""HTML sources for the three academic publications."""

from __future__ import annotations

from paper.publications.formatters import ci_pct, html_table, num, pct, pp, usd, wrap_html

SITE = "https://wilfred1x.github.io/education-economics-research/"
REPO = "https://github.com/Wilfred1x/education-economics-research"
TITLE = "The Economic Value of Completing an Associate Degree"
DATE = "December 31, 2026"
AUTHOR = "Wilfred Assolloh"
AFFILIATION = "Bunker Hill Community College"
EMAIL = "wilfred.assolloh@bhcc.edu"
DISCLOSURE = (
    "Wilfred Assolloh is the named author and directs the project’s research focus, requested revisions, and release decisions. "
    "AI-assisted tools contributed to programming, debugging, statistical implementation, numerical cross-checks, drafting, and publication preparation. "
    "Massachusetts and New England analyses use ACS PUMS microdata; the National Atlas uses published aggregate data, not individual microdata."
)


def _header(kind: str, subtitle: str) -> str:
    return f"""
<p class="kicker">{kind}</p>
<h1>{TITLE}</h1>
<p class="subtitle">{subtitle}</p>
<p class="meta"><strong>Author:</strong> {AUTHOR}, {AFFILIATION}<br/>
<strong>Contact:</strong> <a href="mailto:{EMAIL}">{EMAIL}</a><br/>
<strong>Date:</strong> {DATE}<br/>
<strong>Status:</strong> Unpublished working paper<br/>
<strong>Empirical release:</strong> Platform v5.2.5; manuscript series based on verified v4.0 estimates</p>
"""


def brief_html(ctx: dict, css_href: str, fig_forest: str, fig_medians: str) -> str:
    m3 = ctx["m3"]
    wk = ctx["weeks"]
    emp = ctx["emp"]
    body = f"""
{_header("Executive Research Brief", "Conditional earnings and employment associations in Massachusetts")}
<p><strong>Research question.</strong> Among working-age adults in Massachusetts, how strongly is completing an associate degree associated with annual earnings and employment probability, relative to attending some college without completing a degree?</p>
<p><strong>Economic relevance.</strong> Many adults have some college credit and no degree. The ACS cross-sectional category captures that current attainment, including both individuals who left college without a credential and some who may be currently enrolled or temporarily paused. Comparing associate-degree completers with workers in this category focuses on the completion margin most relevant for persistence policy. The estimates are conditional associations from observational survey data, not causal returns.</p>
<p><strong>Data and sample.</strong> The primary source is the 2024 ACS 1-Year PUMS for Massachusetts, including 80 official replicate weights. The main earnings sample contains {num(ctx['n_workers'])} employed adults aged 25–64 with known education, real wage earnings of at least $1,000, and positive hours and weeks worked. The employment sample contains {num(ctx['n_emp'])} adults aged 25–64. Descriptive files also cover {num(ctx['n_pooled'])} pooled Massachusetts records from 2019 and 2021–2024.</p>
<p><strong>Principal findings.</strong> In Model M3, associate-degree completion is associated with {pct(m3['aa_vs_sc_hp_pct'])} higher annual earnings than some college without a degree (95% SDR CI {ci_pct(m3['aa_vs_sc_ci95_lo'], m3['aa_vs_sc_ci95_hi'])}). Adding ln(WKWN) yields {pct(wk['aa_vs_sc_hp_pct'])} {ci_pct(wk['aa_vs_sc_ci95_lo'], wk['aa_vs_sc_ci95_hi'])}. Hourly and full-time/full-year associations are {pct(ctx['hourly_sc'])} and {pct(ctx['ftfy_sc'])}. Relative to high school or GED, the M3 association is {pct(ctx['aa_hs'])}. Associate-degree completion is also associated with a {pp(emp['lpm_aa_vs_hs_pp'])} higher employment probability relative to high school or GED (SDR SE = {emp['lpm_aa_vs_hs_sdr_se_pp']:.2f} pp).</p>
<figure>
<img src="{fig_forest}" alt="Forest plot of associate versus some college earnings associations"/>
<figcaption><strong>Figure 1.</strong> Conditional associate-degree versus some-college earnings associations, Massachusetts 2024. The filled circle is the primary M3 estimate. Source: ACS 1-Year PUMS; verified platform v5.2.5 outputs.</figcaption>
</figure>
<figure>
<img src="{fig_medians}" alt="Full-time full-year median earnings by education"/>
<figcaption><strong>Figure 2.</strong> Full-time, full-year median annual earnings by education. These descriptive medians are not regression-adjusted. Source: ACS 1-Year PUMS.</figcaption>
</figure>
<p><strong>Methods.</strong> Survey-weighted log-earnings regressions control for experience, demographics, hours, and region. Standard errors use official Census SDR. Employment uses a weighted linear probability model.</p>
<p><strong>Limitations.</strong> The design is observational and cross-sectional. Unmeasured ability, motivation, and family resources may explain part of the gap. The ACS “some college, no degree” category records current educational attainment and does not establish that every person in the group permanently left college. The ACS does not report graduation dates or specifically identify community college attendance; age-group differences cannot identify earnings trajectories after graduation. WAGP measures wage and salary income, excluding self-employment and other income. Exponentiated log-earnings coefficients describe adjusted conditional geometric mean differences, not arithmetic mean earnings or an individual causal gain. Results describe Massachusetts in 2024. The specification is retrospective rather than externally preregistered.</p>
<p><strong>Conclusion.</strong> Completing an associate degree is associated with higher earnings than some college without a degree. The evidence supports a completion association, not a causal effect or a measure of intergenerational mobility.</p>
<p class="small"><strong>Disclosure.</strong> {DISCLOSURE}</p>
<p class="small"><strong>Further materials.</strong> <a href="{SITE}">Research website</a>. <a href="{SITE}main_working_paper.pdf">Main working paper</a>. <a href="{SITE}technical_appendix.pdf">Technical appendix</a>. <a href="{REPO}">GitHub repository</a>. <a href="{REPO}/releases">Published releases</a>.</p>
"""
    return wrap_html(f"{TITLE}: Executive Research Brief", body, css_href, "brief")


def paper_html(ctx: dict, css_href: str, fig_forest: str) -> str:
    m3 = ctx["m3"]
    wk = ctx["weeks"]
    emp = ctx["emp"]
    rec = ctx["rec"]
    aasc = ctx["aasc"]
    body = f"""
{_header("Academic Working Paper", "Earnings, employment, and the associate-degree completion margin")}

<h2>1. Abstract</h2>
<div class="abstract">
<p>This paper asks how strongly completing an associate degree is associated with labor-market outcomes relative to attending some college without earning a degree. The analysis uses 2024 Massachusetts ACS 1-Year PUMS microdata with official 80-replicate Census weights. The main earnings sample contains {num(ctx['n_workers'])} employed adults aged 25–64. Survey-weighted log-earnings regressions control for potential experience, demographic characteristics, usual hours, and Massachusetts region. In the primary specification, associate-degree completion is associated with {pct(m3['aa_vs_sc_hp_pct'])} higher annual earnings than some college without a degree (95% SDR CI {ci_pct(m3['aa_vs_sc_ci95_lo'], m3['aa_vs_sc_ci95_hi'])}). Companion specifications that add weeks worked, use hourly earnings, or restrict to full-time full-year workers remain positive: {pct(wk['aa_vs_sc_hp_pct'])}, {pct(ctx['hourly_sc'])}, and {pct(ctx['ftfy_sc'])}. Associate-degree completion is also associated with a {pp(emp['lpm_aa_vs_hs_pp'])} higher employment probability relative to high school or GED. These estimates are observational conditional associations, not causal effects. The design cannot separate credential completion from unmeasured differences in ability, motivation, or family resources, and the geographic focus is Massachusetts in a single survey year.</p>
</div>

<h2>2. Introduction</h2>
<p>Education is a central human-capital investment. Labor-market summaries often compare bachelor’s degrees with high school diplomas, but a large group of adults have some college credit and no degree. For community colleges, the relevant margin is frequently completion versus some college without a credential. The ACS some-college category records current educational attainment; it includes both adults who left college without a credential and some who may be currently enrolled or temporarily paused.</p>
<p>Massachusetts is a high-attainment state: {ctx['ba_plus']:.2f}% of adults aged 25 and older hold a bachelor’s degree or higher, and {ctx['aa_share']:.2f}% hold an associate degree. Full-time, full-year associate-degree holders have a weighted median wage of {usd(ctx['aa_ftfy_med'])}, compared with {usd(ctx['sc_ftfy_med'])} for some college without a degree and {usd(ctx['hs_ftfy_med'])} for high school or GED. Those descriptive gaps mix hours, demographics, and local labor markets. Regression adjustment is needed before comparing workers who look similar on observed characteristics.</p>
<p>The central research question is: among working-age Massachusetts workers, how strongly is associate-degree completion associated with earnings and employment relative to some college without a degree, and relative to high school or GED completion? The contribution is a transparent, survey-design-consistent estimate of that completion margin, accompanied by employment, robustness, and regional evidence. The paper does not claim a new causal estimator. Related administrative and experimental studies are discussed in Section 3 and remain the appropriate source for causal interpretation.</p>
<p>Two distinctions organize the remainder of the paper. First, descriptive median gaps are reported separately from regression-adjusted associations. Second, empirical estimates are reported separately from hypothetical net-present-value scenarios. A reader who needs only the headline comparison can begin with Table 3 and Figure 1; the technical appendix supplies the complete coefficient tables and robustness evidence.</p>

<h2>3. Literature Review</h2>
<p>Human-capital theory treats schooling as an investment that raises productivity and earnings (Becker, 1964; Mincer, 1974). Signaling models emphasize that credentials may also convey information about worker attributes (Spence, 1973). Card (1999) reviews the difficulty of recovering causal returns to schooling from observational wage equations. Autor, Katz, and Kearney (2008) and Goldin and Katz (2008) document how technological change and the supply of educated workers shape wage inequality.</p>
<p>A separate literature studies community colleges and sub-baccalaureate credentials. Kane and Rouse (1995) estimate labor-market returns to two-year and four-year college. Belfield and Bailey (2011) review evidence on the benefits of attending community college. Jepsen, Troske, and Coomes (2014) estimate returns to community-college degrees, diplomas, and certificates using administrative records. Scott-Clayton and Wen (2019) compare survey and administrative estimates of returns to college attainment. Minaya and Scott-Clayton (2022) trace earnings trajectories after certificates and associate degrees. More recent CCRC and MDRC reports examine degree completion at CUNY community colleges, long-run ASAP effects, and related accountability metrics (Minaya, Scott-Clayton, and Thomas, 2026; Weiss et al., 2026; Minaya and Scott-Clayton, 2016; Scott-Clayton et al., 2024). Wu and Liu (2026) study educational attainment and wage growth in New England using administrative wage records.</p>
<p>This study differs from those designs. It uses publicly available ACS PUMS microdata rather than linked transcripts or wage records, and it reports conditional associations rather than quasi-experimental or experimental effects. Its narrower contribution is to document the Massachusetts associate-degree versus some-college margin with official replicate-weight inference, explicit robustness checks, and a clear separation between empirical estimates and hypothetical financial projections.</p>
<p>The comparison group matters for interpretation. A contrast between associate-degree holders and high school graduates mixes college attendance with credential completion. A contrast between associate-degree holders and workers with some college but no degree holds college attendance more nearly constant, although it still does not hold constant the reasons students complete a credential, remain enrolled, pause, or leave without a degree. That is why the paper treats the some-college comparison as the primary result and the high-school comparison as a secondary benchmark.</p>

<h2>4. Data and Sample Construction</h2>
<p>The primary microdata are U.S. Census Bureau ACS 1-Year PUMS files for Massachusetts. The 2024 file contains {num(ctx['n_raw'])} person records and includes person weights PWGTP and replicate weights PWGTP1–PWGTP80. Pooled descriptive files cover 2019 and 2021–2024 ({num(ctx['n_pooled'])} records). The Census Bureau did not release a standard 2020 1-Year PUMS file.</p>
<p>The earnings universe is restricted to adults aged 25–64 who are employed (ESR in {{1, 2, 4, 5}}), have real annual wage earnings of at least $1,000, have known educational attainment, and report positive usual weekly hours (WKHP) and weeks worked (WKWN). That restriction produces the main regression sample of {num(ctx['n_workers'])} workers. Full-time, full-year workers, defined as WKHP ≥ 35 and WKWN ≥ 50, number {num(ctx['n_ftfy'])}. The employment analysis uses all {num(ctx['n_emp'])} Massachusetts adults aged 25–64 with known education, including adults who are not employed.</p>
<p>Education is coded from SCHL into six tiers: less than high school, high school or GED, some college without a degree, associate degree, bachelor’s degree, and graduate or professional degree. Potential experience equals age minus years of schooling minus 6, clipped at zero. Race and ethnicity are coded into five mutually exclusive groups. Massachusetts regions follow six PUMA aggregations, with Suffolk/Boston Metro as the omitted region. Within 2024, Census ADJINC = 1,015,250 converts reported wages to constant 2024 dollars (factor 1.015250). Cross-year descriptive series also use CPI-U.</p>
{html_table(
    ["Stage", "Unweighted N", "Role"],
    [
        ["Massachusetts ACS person records, 2024", num(ctx['n_raw']), "Raw PUMS file"],
        ["Adults aged 25–64 with known education", num(ctx['n_emp']), "Employment universe"],
        ["Working-age employed workers, real wages ≥ $1,000", num(ctx['n_workers']), "Main earnings sample"],
        ["Full-time, full-year workers", num(ctx['n_ftfy']), "FTFY robustness sample"],
        ["Pooled MA person records, 2019 and 2021–2024", num(ctx['n_pooled']), "Descriptive trends"],
        ["Pooled working-age workers, 2019 and 2021–2024", num(ctx['n_pooled_workers']), "Multi-year descriptive sample"],
    ],
    numeric_cols={1},
    caption="Table 1. Sample construction, Massachusetts ACS PUMS",
    note="Source: U.S. Census Bureau ACS 1-Year PUMS; verified sample counts in platform_data_v4.json and platform_data_v3.json. The $1,000 cutoff is applied to wagp_real2024; WKHP and WKWN must both be positive.",
)}
<p>Person weights PWGTP are used in descriptive statistics and in the weighted regressions. Standard errors for the primary Massachusetts models use the official 80-replicate successive difference replication estimator described in Section 5. Complete variable definitions appear in Appendix A and in <em>docs/data_dictionary.md</em>.</p>
{html_table(
    ["Education tier", "Working-age N", "FTFY N", "FTFY median", "Working-age median"],
    [
        ["Less than high school", num(ctx['desc']['Less than High School']['prime_n']), num(ctx['desc']['Less than High School']['ftfy_n']), usd(ctx['desc']['Less than High School']['ftfy_median']), usd(ctx['desc']['Less than High School']['prime_median'])],
        ["High school / GED", num(ctx['desc']['High School / GED']['prime_n']), num(ctx['desc']['High School / GED']['ftfy_n']), usd(ctx['hs_ftfy_med']), usd(ctx['desc']['High School / GED']['prime_median'])],
        ["Some college, no degree", num(ctx['desc']['Some College, No Degree']['prime_n']), num(ctx['desc']['Some College, No Degree']['ftfy_n']), usd(ctx['sc_ftfy_med']), usd(ctx['desc']['Some College, No Degree']['prime_median'])],
        ["Associate degree", num(ctx['desc']['Associate Degree']['prime_n']), num(ctx['desc']['Associate Degree']['ftfy_n']), usd(ctx['aa_ftfy_med']), usd(ctx['desc']['Associate Degree']['prime_median'])],
        ["Bachelor's degree", num(ctx['desc']["Bachelor's Degree"]['prime_n']), num(ctx['desc']["Bachelor's Degree"]['ftfy_n']), usd(ctx['desc']["Bachelor's Degree"]['ftfy_median']), usd(ctx['desc']["Bachelor's Degree"]['prime_median'])],
        ["Graduate / professional", num(ctx['desc']['Graduate / Professional']['prime_n']), num(ctx['desc']['Graduate / Professional']['ftfy_n']), usd(ctx['desc']['Graduate / Professional']['ftfy_median']), usd(ctx['desc']['Graduate / Professional']['prime_median'])],
    ],
    numeric_cols={1, 2, 3, 4},
    caption="Table 2. Descriptive earnings by education, Massachusetts 2024",
    note="Medians are survey-weighted. Full-time, full-year status requires WKHP ≥ 35 and WKWN ≥ 50. Source: data/processed/v3/ma_2024_descriptive_sdr.csv. These descriptive gaps are not the regression-adjusted associations in Table 3.",
)}
<p>The descriptive full-time/full-year medians already show a completion gap: {usd(ctx['aa_ftfy_med'])} for associate-degree holders versus {usd(ctx['sc_ftfy_med'])} for some college without a degree. Regression adjustment is still required because the groups differ in hours, experience, demographics, and region.</p>

<h2>5. Empirical Methodology</h2>
<p>The baseline earnings equation is a survey-weighted log-earnings regression. Let <em>W<sub>i</sub></em> denote real annual wage earnings. Model M3 is</p>
<p class="eq">ln(<em>W<sub>i</sub></em>) = β<sub>0</sub> + Σ<sub>k</sub> γ<sub>k</sub> <em>D<sub>ik</sub></em> + β<sub>1</sub> <em>E<sub>i</sub></em> + β<sub>2</sub> <em>E<sub>i</sub></em><sup>2</sup> + <strong>X</strong><sub>i</sub>′θ + δ ln(WKHP<sub>i</sub>) + Σ<sub>r</sub> ρ<sub>r</sub> <em>R<sub>ir</sub></em> + ε<sub>i</sub>.</p>
<p class="eq-note">Education indicators <em>D<sub>ik</sub></em> use high school or GED as the omitted category. <em>E<sub>i</sub></em> is potential experience. <strong>X</strong><sub>i</sub> includes female, married, native-born, and race/ethnicity indicators. WKHP is usual hours worked per week. <em>R<sub>ir</sub></em> are Massachusetts region indicators.</p>
<p>The coefficient of interest for this paper is the contrast between the associate-degree indicator and the some-college indicator, γ<sub>AA</sub> − γ<sub>SC</sub>. Because the dependent variable is logarithmic, percentage associations use the Halvorsen–Palmquist transformation, (exp(β) − 1) × 100. A coefficient of 0.094781 therefore corresponds to a {pct(m3['aa_vs_sc_hp_pct'])} earnings association.</p>
<p>The weeks-worked specification adds ln(WKWN<sub>i</sub>) to M3, where WKWN is weeks worked in the past 12 months. The hourly specification replaces annual earnings with ln(hourly wage), defined as real wages divided by WKHP × WKWN, and omits the hours control because hours already enter the dependent variable. The full-time/full-year specification re-estimates M3 on workers with WKHP ≥ 35 and WKWN ≥ 50.</p>
<p>Employment is estimated on the age 25–64 universe with a weighted linear probability model:</p>
<p class="eq">Employed<sub>i</sub> = α<sub>0</sub> + Σ<sub>k</sub> π<sub>k</sub> <em>D<sub>ik</sub></em> + α<sub>1</sub> Age<sub>i</sub> + α<sub>2</sub> Age<sub>i</sub><sup>2</sup> + <strong>Z</strong><sub>i</sub>′φ + u<sub>i</sub>.</p>
<p class="eq-note">The employment model uses PWGTP weights and 80-replicate SDR standard errors. A companion logit is estimated by unweighted maximum likelihood and is reported only as an odds ratio.</p>
<p>Primary Massachusetts standard errors use official Census successive difference replication:</p>
<p class="eq">SE<sub>SDR</sub>(θ̂) = √[(4/80) Σ<sub>r=1</sub><sup>80</sup> (θ̂<sub>r</sub> − θ̂<sub>0</sub>)<sup>2</sup>].</p>
<p>Weighted models use PWGTP. Unweighted ordinary least squares is reported only as a robustness check (Appendix C, Table C1, specification R3). HC3 heteroskedasticity-robust intervals are reported where the verified robustness matrix uses HC3 rather than SDR. The reported 95% intervals use the large-sample normal multiplier 1.96 (before exponentiation); primary and subgroup coefficient p-values use a conservative t reference with 80 degrees of freedom. Paired between-subgroup Wald tests use the normal reference. These conventions can differ slightly near the 5% boundary. All estimates remain conditional associations.</p>
<p>Two simpler earnings models provide context but are not the headline specification. Model M1 is a Mincer equation in years of schooling, potential experience, and experience squared. Model M2 replaces years of schooling with education-tier indicators. Model M3 adds the demographic, hours, and region controls used for the primary contrast. Appendix B reports the complete M3 coefficient table. The employment logit is unweighted and is not used for the headline employment association.</p>
<p>Survey weights matter because the ACS is a complex sample. An unweighted regression describes the sample of respondents; a PWGTP-weighted regression describes the Massachusetts resident population represented by those respondents. Official SDR standard errors then account for the survey design. HC3 intervals are a useful robustness check, but they do not replace replicate-weight inference for the headline Massachusetts estimates. Percentage associations and percentage-point employment associations are different units and are never treated as interchangeable.</p>

<h2>6. Main Results</h2>
<p>The primary comparison is associate-degree completion versus some college without a degree. In Model M3, that contrast equals {pct(m3['aa_vs_sc_hp_pct'])} (β = {m3['aa_vs_sc_beta']:.5f}, SDR SE = {m3['aa_vs_sc_sdr_se']:.5f}, 95% CI {ci_pct(m3['aa_vs_sc_ci95_lo'], m3['aa_vs_sc_ci95_hi'])}, <em>p</em> = {aasc['p_sdr_fmt']}, <em>N</em> = {num(m3['n_obs'])}, <em>R</em><sup>2</sup> = {m3['r2']:.4f}). Relative to high school or GED, the associate-degree association is {pct(ctx['aa_hs'])} (95% SDR CI {ci_pct(ctx['aa_hs_lo'], ctx['aa_hs_hi'])}).</p>
<p>Adding ln(WKWN) produces {pct(wk['aa_vs_sc_hp_pct'])} versus some college (95% SDR CI {ci_pct(wk['aa_vs_sc_ci95_lo'], wk['aa_vs_sc_ci95_hi'])}; <em>R</em><sup>2</sup> = {wk['r2']:.4f}). The hourly-earnings association is {pct(ctx['hourly_sc'])} {ci_pct(ctx['hourly_sc_lo'], ctx['hourly_sc_hi'])}. Restricting to full-time, full-year workers produces {pct(ctx['ftfy_sc'])} {ci_pct(ctx['ftfy_sc_lo'], ctx['ftfy_sc_hi'])}. The smaller full-time/full-year estimate is consistent with part of the annual gap reflecting hours and weeks, but the remaining association is still positive and statistically distinguishable from zero.</p>
{html_table(
    ["Specification", "AA vs. some college", "95% CI", "N", "SE method"],
    [
        ["Annual earnings, M3 (primary)", pct(m3['aa_vs_sc_hp_pct']), ci_pct(m3['aa_vs_sc_ci95_lo'], m3['aa_vs_sc_ci95_hi']), num(m3['n_obs']), "SDR-80"],
        ["M3 + ln(WKWN)", pct(wk['aa_vs_sc_hp_pct']), ci_pct(wk['aa_vs_sc_ci95_lo'], wk['aa_vs_sc_ci95_hi']), num(wk['n_obs']), "SDR-80"],
        ["Hourly earnings", pct(ctx['hourly_sc']), ci_pct(ctx['hourly_sc_lo'], ctx['hourly_sc_hi']), num(ctx['n_workers']), "SDR-80"],
        ["Full-time, full-year only", pct(ctx['ftfy_sc']), ci_pct(ctx['ftfy_sc_lo'], ctx['ftfy_sc_hi']), num(ctx['n_ftfy']), "SDR-80"],
        ["Harmonized, no region FE", pct(rec['ne_harmonized_no_region_fe']['aa_vs_sc_hp_pct']), ci_pct(rec['ne_harmonized_no_region_fe']['aa_vs_sc_ci95_lo'], rec['ne_harmonized_no_region_fe']['aa_vs_sc_ci95_hi']), num(m3['n_obs']), "SDR-80"],
    ],
    numeric_cols={1, 2, 3},
    caption="Table 3. Associate degree versus some college, no degree: verified earnings associations",
    note="Percentage associations use the Halvorsen–Palmquist transformation. Source: verified v4.0/v5.2 outputs. These are conditional associations, not causal effects.",
)}
<figure>
<img src="{fig_forest}" alt="Forest plot of main earnings specifications"/>
<figcaption><strong>Figure 1.</strong> Associate-degree versus some-college earnings associations across the primary and companion specifications. The filled circle is the primary M3 estimate. Source: ACS 1-Year PUMS, Massachusetts 2024; verified repository outputs.</figcaption>
</figure>
<p>The Massachusetts M3 estimate of {pct(m3['aa_vs_sc_hp_pct'])} differs from the harmonized New England specification estimate of {pct(rec['ne_harmonized_no_region_fe']['aa_vs_sc_hp_pct'])} by {rec['delta_pp']:.2f} percentage points. The verified reconciliation attributes that difference solely to the inclusion of Massachusetts region indicators in M3. Sample, weights, dependent variable, and other controls are otherwise identical.</p>
<p>Employment results use the broader age 25–64 universe. The {pp(emp['lpm_aa_vs_hs_pp'])} employment association compares associate-degree completion with high school or GED, not with some college (SDR SE = {emp['lpm_aa_vs_hs_sdr_se_pp']:.2f} pp). Some college without a degree is associated with {pp(emp['lpm_sc_vs_hs_pp'])} (SDR SE = {emp['lpm_sc_vs_hs_sdr_se_pp']:.2f} pp). The unweighted logit odds ratio for associate versus high school is {emp['logit_or_aa_vs_hs']:.3f}. Descriptive employment rates are {ctx['emp_aa']:.2f}% for associate-degree holders, {ctx['emp_sc']:.2f}% for some college, and {ctx['emp_hs']:.2f}% for high school or GED. These employment figures describe a higher probability of employment in the cross section. They do not measure employment stability over time. Appendix I reports the full employment-rate table.</p>
<p>The adjusted earnings associations are smaller than some unadjusted comparisons and larger than others, which is expected once hours, demographics, and region are held constant. The primary {pct(m3['aa_vs_sc_hp_pct'])} estimate should therefore be read as a conditional association among employed workers who meet the sample restrictions, not as the raw median gap in Table 2 and not as a causal return.</p>
<p>A 95% confidence interval that excludes zero indicates that the estimated association is statistically distinguishable from no difference under the stated sampling model. It does not indicate that every associate-degree holder earns 9.94% more than a matched non-completer, and it does not convert the estimate into a predicted gain for a particular student. The weeks-worked, hourly, and full-time/full-year intervals likewise exclude zero, which is why the paper treats the positive completion association as robust in sign even though the point estimates are not identical.</p>

<h2>7. Robustness and Sensitivity</h2>
<p>Appendix C reports the nine verified robustness specifications R1–R9 and the additional weeks-worked specification. Across those checks, the associate-versus-some-college association remains positive. Point estimates range from {pct(ctx['ftfy_sc'])} in the full-time/full-year sample to {pct(ctx['unweighted_sc'])} in the unweighted model. HC3 intervals are wider than SDR intervals for the same M3 point estimate, but they still exclude zero for the primary contrast: {ci_pct(ctx['hc3_sc_lo'], ctx['hc3_sc_hi'])}.</p>
<p>The main conclusion is therefore stable in sign: after the reported controls, associate-degree completion remains associated with higher earnings than some college without a degree. Magnitudes vary with weighting, sample restrictions, and the earnings concept. The unweighted estimate is larger than the weighted estimate, which is why the paper treats the survey-weighted M3 result as primary. Subgroup estimates are more mixed. After Benjamini–Hochberg control across {len(ctx["subgroups"])} tests, {sum(r["q_bh_fdr"] < .05 for r in ctx["subgroups"])} associations remain significant at <em>q</em> &lt; 0.05, {sum(r["q_bh_fdr"] >= .05 and r["p_raw"] < .05 for r in ctx["subgroups"])} are nominally significant but fail FDR control, and {sum(r["p_raw"] >= .05 for r in ctx["subgroups"])} are inconclusive (Appendix D, Table D1 and Figure D1). Healthcare occupations and several regional cells show larger associations; several office, management, and Boston-area cells are inconclusive. New England comparisons appear in Appendix E. Quantile and percentile results appear in Appendix H. Cinelli–Hazlett sensitivity values and top-coding checks are summarized in Appendix L.</p>

<h2>8. Economic Interpretation</h2>
<p>The estimates indicate that, in the 2024 Massachusetts cross section, workers who completed an associate degree earn more, on average, than observationally similar workers who attended college without completing a degree. Possible mechanisms include skill accumulation, occupational sorting, and credential signaling. The ACS design used here does not identify which mechanism is operating, and it does not identify a causal completion effect.</p>
<p>A separate hypothetical simulator on the accompanying platform illustrates net present value under stated assumptions. Those projections are not empirical findings and are not statistical confidence intervals. The published baseline scenario compares an associate-degree pathway with high school or GED completion over a 35-year horizon and reports a simulated net advantage of {usd(ctx['npv_base'])}. That hypothetical NPV is not the primary earnings comparison, which is associate degree versus some college. Conservative and optimistic presets use different horizons and assumptions—30 years and 40 years—and report {usd(ctx['npv_cons'])} and {usd(ctx['npv_opt'])}. Appendix K records tuition, grant, growth, inflation, and discount assumptions. The simulator uses 2024 full-time/full-year median wages, counts opportunity cost during school years, and applies exact Fisher real discounting. It omits taxes, unemployment spells, and debt-service paths, and it does not convert the regression associations in Table 3 into lifetime returns.</p>
<p>College Scorecard figures provide institutional context rather than worker-level estimates. Among 16 Massachusetts public associate-degree institutions, median completer debt is {usd(9000)} and median in-state tuition is {usd(6105)}. Those institutional medians help explain why a completion pathway can be inexpensive relative to bachelor’s programs, but they do not identify the earnings association in Table 3. Appendix J reports the sector medians.</p>
<p>National BLS benchmarks are contextual only. In 2024, the annualized U.S. median for full-time associate-degree workers is $57,148, while the Massachusetts full-time/full-year associate-degree median is {usd(ctx['aa_ftfy_med'])}. That comparison describes a high-wage state labor market. It is not a harmonized ACS-to-CPS treatment effect and is not used as a regression outcome.</p>
<p>The New England comparison is also supplementary. Using the harmonized specification without Massachusetts region indicators, the Massachusetts associate-versus-some-college association is {pct(ctx['rec']['ne_harmonized_no_region_fe']['aa_vs_sc_hp_pct'])}. Appendix E reports the other five New England states. Those estimates use smaller samples and wider intervals; Rhode Island’s reported interval crosses zero.</p>

<h2>9. Limitations</h2>
<ul>
<li>The research design is observational and cross-sectional. It cannot support causal claims about the effect of completing an associate degree.</li>
<li>The ACS “some college, no degree” category records current educational attainment. It includes both adults who left college without a credential and some who may be currently enrolled or temporarily paused. The category does not establish that every person in the group permanently abandoned college.</li>
<li>Selection bias and omitted variables remain. Completers and workers with some college but no degree may differ in prior ability, motivation, health, and socioeconomic circumstances.</li>
<li>Earnings models condition on employment, known education, positive weekly hours and weeks worked, and real wages of at least $1,000. Employment selection is examined separately, but the earnings contrast is not an unconditional population gap.</li>
<li>ACS education, hours, and earnings are survey reports. The Census 2024 Massachusetts WAGP top-code threshold is $485,000 and the published replacement is $740,000. These are nominal amounts; the sample sensitivity drops records at the replacement value, not a general wage cap. Field of study is not available for associate degrees.</li>
<li>The ACS does not observe the date of associate-degree completion; age groups cannot substitute for time since graduation.</li>
<li>The primary estimates describe Massachusetts in 2024. New England and national atlas results are supplementary and use different samples or household-income concepts.</li>
<li>The analysis specification is retrospective. It was not externally preregistered before the 2019–2024 ACS files were inspected.</li>
<li>Hypothetical financial projections depend on assumed horizons, wage growth, discount rates, tuition, and grants. They are scenario illustrations, not estimated treatment effects.</li>
</ul>

<h2>10. Conclusion</h2>
<p>In verified 2024 Massachusetts ACS estimates, completing an associate degree is associated with higher earnings than some college without a degree and with a higher probability of employment than high school completion. Companion specifications that account for weeks worked, hourly pay, or full-time full-year status remain positive. The evidence supports a completion association in this cross section. It does not establish that finishing an associate degree would raise earnings for a randomly selected non-completer, and it does not measure intergenerational mobility. Causal interpretation requires designs that observe students before enrollment and follow them into the labor market.</p>

<h2>11. Author Contributions &amp; Disclosure</h2>
<p>{DISCLOSURE}</p>

<h2>12. References</h2>
<div class="refs">
<p>Autor, David H., Lawrence F. Katz, and Melissa S. Kearney. 2008. “Trends in U.S. Wage Inequality: Revising the Revisionists.” <em>Review of Economics and Statistics</em> 90 (2): 300–323.</p>
<p>Becker, Gary S. 1964. <em>Human Capital: A Theoretical and Empirical Analysis, with Special Reference to Education</em>. New York: National Bureau of Economic Research.</p>
<p>Belfield, Clive R., and Thomas Bailey. 2011. “The Benefits of Attending Community College: A Review of the Evidence.” <em>Community College Review</em> 39 (1): 46–68.</p>
<p>Card, David. 1999. “The Causal Effect of Education on Earnings.” In <em>Handbook of Labor Economics</em>, vol. 3, 1801–1863. Amsterdam: Elsevier.</p>
<p>Cinelli, Carlos, and Chad Hazlett. 2020. “Making Sense of Sensitivity: Extending Omitted Variable Bias.” <em>Journal of the Royal Statistical Society: Series B</em> 82 (1): 39–67.</p>
<p>Goldin, Claudia, and Lawrence F. Katz. 2008. <em>The Race between Education and Technology</em>. Cambridge, MA: Harvard University Press.</p>
<p>Halvorsen, Robert, and Raymond Palmquist. 1980. “The Interpretation of Dummy Variables in Semilogarithmic Equations.” <em>American Economic Review</em> 70 (3): 474–475.</p>
<p>Jepsen, Christopher, Kenneth Troske, and Paul Coomes. 2014. “The Labor-Market Returns to Community College Degrees, Diplomas, and Certificates.” <em>Journal of Labor Economics</em> 32 (1): 95–121.</p>
<p>Kane, Thomas J., and Cecilia Elena Rouse. 1995. “Labor-Market Returns to Two- and Four-Year College.” <em>American Economic Review</em> 85 (3): 600–614.</p>
<p>Minaya, Veronica, and Judith Scott-Clayton. 2016. “Labor Market Outcomes and Postsecondary Accountability: Are Imperfect Metrics Better than None?” NBER Working Paper 22880.</p>
<p>Minaya, Veronica, and Judith Scott-Clayton. 2022. “Labor Market Trajectories for Community College Graduates: How Returns to Certificates and Associate’s Degrees Evolve Over Time.” <em>Education Finance and Policy</em> 17 (1): 53–80.</p>
<p>Minaya, Veronica, Judith Scott-Clayton, and Joshua K. R. Thomas. 2026. “The Returns to Degree Completion at CUNY’s Community Colleges.” Community College Research Center, Teachers College, Columbia University.</p>
<p>Mincer, Jacob. 1974. <em>Schooling, Experience, and Earnings</em>. New York: National Bureau of Economic Research.</p>
<p>Scott-Clayton, Judith, and Qiao Wen. 2019. “Estimating Returns to College Attainment: Comparing Survey and State Administrative Data Based Estimates.” <em>Evaluation Review</em> 43 (5): 266–306.</p>
<p>Scott-Clayton, Judith, Irwin Garfinkel, Elizabeth Ananat, Sophie Collyer, Robert Paul Hartley, Anastasia Koutavas, Buyi Wang, and Christopher Wimer. 2024. “The Net Benefits of Raising Bachelor’s Degree Completion Through CUNY’s ACE Program.” Community College Research Center.</p>
<p>Spence, Michael. 1973. “Job Market Signaling.” <em>Quarterly Journal of Economics</em> 87 (3): 355–374.</p>
<p>U.S. Bureau of Labor Statistics. 2025. “Education Pays, 2024.” Career Outlook.</p>
<p>U.S. Bureau of Labor Statistics. 2026. “Median Weekly Earnings of Full-Time Wage and Salary Workers by Educational Attainment,” Table 37b.</p>
<p>U.S. Census Bureau. 2025. <em>2024 ACS 1-Year Public Use Microdata Sample</em>.</p>
<p>Weiss, Michael J., Colin Hill, Kayla Warner, Veronica Minaya, Judith Scott-Clayton, Christine Brongniart, Zineta Kolenovic, and Sarah Truelsch. 2026. “The 14-Year Effects of CUNY ASAP on Educational and Labor Market Outcomes.” MDRC.</p>
<p>Wu, Pinghui, and Annie Liu. 2026. “Educational Attainment and Wage Growth in New England: Evidence from Four Decades of Administrative Wage Records.” Federal Reserve Bank of Boston, New England Public Policy Center Research Report 26-1.</p>
</div>
<p>Complete technical evidence is reported in the Technical and Statistical Appendix. Cross-references in this paper use the appendix numbering defined there.</p>
"""
    return wrap_html(f"{TITLE}: Academic Working Paper", body, css_href)


def appendix_html(ctx: dict, css_href: str, figs: dict[str, str]) -> str:
    wald_tests = ctx.get("wald_tests", [])
    if wald_tests and all(w.get("method") == "paired_sdr_80" for w in wald_tests):
        wald_note = "; ".join(
            f"{w['contrast']}: z = {w['z']:.3f}, p = {w['p_fmt'].replace('<', '&lt;')}"
            for w in wald_tests
        )
        wald_note = "Paired 80-replicate SDR difference tests: " + wald_note + "."
    else:
        wald_note = (
            "The previously reported difference tests assumed zero covariance between the "
            "subgroup estimates. Their p-values are provisional and are withdrawn pending "
            "regeneration with paired Census replicates. Group-level estimates and their "
            "individual confidence intervals remain unchanged."
        )
    m3_rows = []
    for coef in ctx["m3_coefs"]:
        hp = "" if coef.get("hp_pct") in (None, "") else pct(coef["hp_pct"])
        m3_rows.append(
            [
                coef["term"].replace("C(edu_cat)[T.", "").replace("C(race_cat)[T.", "").replace("C(reg_cat)[T.", "").replace("]", ""),
                f"{coef['beta']:.5f}",
                f"{coef['sdr_se']:.5f}",
                hp,
                coef.get("p_sdr_fmt", ""),
            ]
        )
    robust_rows = []
    for row in ctx["robust"]:
        robust_rows.append(
            [
                row["spec_id"],
                row["label"],
                num(row["n_obs"]),
                row["se_type"],
                pct(row["aa_vs_sc_hp"]),
                ci_pct(row["aa_vs_sc_ci"][0], row["aa_vs_sc_ci"][1]),
                f"{row['r2']:.4f}",
            ]
        )
    wk = ctx["weeks"]
    robust_rows.append(
        [
            "W1",
            "M3 + ln(WKWN)",
            num(wk["n_obs"]),
            "SDR-80",
            pct(wk["aa_vs_sc_hp_pct"]),
            ci_pct(wk["aa_vs_sc_ci95_lo"], wk["aa_vs_sc_ci95_hi"]),
            f"{wk['r2']:.4f}",
        ]
    )
    sub_rows = []
    for row in ctx["subgroups"]:
        status = (
            "FDR sig."
            if row["q_bh_fdr"] < 0.05
            else ("Nominal" if row["p_raw"] < 0.05 else "Inconcl.")
        )
        dim = {
            "Age Group": "Age",
            "MA Region": "Region",
            "Race/Ethnicity": "Race",
            "Occupation": "Occ.",
            "Industry": "Ind.",
        }.get(row["dimension"], row["dimension"])
        sub_rows.append(
            [
                dim,
                row["subgroup"],
                num(row["n_aa_sc"]),
                pct(row["hp_pct"]),
                ci_pct(row["hp_ci95_lo"], row["hp_ci95_hi"]),
                row["p_raw_fmt"],
                row["q_bh_fmt"],
                status,
            ]
        )
    ne_rows = []
    for row in ctx["ne"]:
        ne_rows.append(
            [
                row["state"],
                num(row["prime_worker_n"]),
                usd(row["aa_ftfy_med"]),
                usd(row["sc_ftfy_med"]),
                pct(row["aa_vs_sc_cond_hp_pct"]),
                ci_pct(row["aa_vs_sc_ci95_lo"], row["aa_vs_sc_ci95_hi"]),
                f"{row['r2']:.4f}",
            ]
        )
    atlas_rows = []
    for row in sorted(ctx["atlas"], key=lambda r: r["hh_rank_rpp"])[:15]:
        atlas_rows.append(
            [
                str(row["hh_rank_rpp"]),
                f"{row['name']} ({row['abbr']})",
                usd(row["median_hh_income_nom_2024"]),
                f"{row['rpp_2024']:.3f}",
                usd(row["median_hh_income_rpp_2024"]),
            ]
        )
    region_rows = []
    for row in ctx["regions"]:
        region_rows.append(
            [
                row["ma_region"],
                num(row["worker_n"]),
                f"{row['ba_plus_share_pct']:.2f}%",
                usd(row["median_earnings"]),
                usd(row["median_aa"]),
            ]
        )
    q_rows = []
    for row in ctx["quantiles"]:
        if row["edu_tier"] in {"Associate Degree", "Some College, No Degree"}:
            q_rows.append(
                [
                    f"{row['quantile']:.2f}",
                    row["edu_tier"],
                    pct(row["hp_pct"]),
                    ci_pct(row["hp_ci95_lo"], row["hp_ci95_hi"]),
                    row["p_val_fmt"],
                ]
            )
    emp_rows = []
    for row in ctx["emp_by_edu"]:
        emp_rows.append(
            [
                row["edu_tier"],
                num(row["n_2564"]),
                f"{row['lf_rate_pct']:.2f}%",
                f"{row['emp_rate_pct']:.2f}%",
            ]
        )
    sc_rows = []
    for row in ctx["scorecard"]:
        sc_rows.append(
            [
                row["sector"],
                num(row["n_schools"]),
                usd(row["median_earnings_10yr"]),
                usd(row["median_debt_completers"]),
                "—" if float(row["median_tuition_in_state"]) == 0.0 else usd(row["median_tuition_in_state"]),
                "—" if float(row["median_completion_pct"]) == 0.0 else f"{row['median_completion_pct']:.1f}%",
            ]
        )
    pct_rows = []
    for row in ctx["percentiles"]:
        pct_rows.append(
            [
                f"{row['quantile']:.2f}",
                usd(row["aa_usd"]),
                usd(row["sc_usd"]),
                pct(row["aa_vs_sc_pct"]),
                f"{row['aa_vs_sc_sdr_se']:.2f}",
            ]
        )

    body = f"""
{_header("Technical and Statistical Appendix", "Complete specifications, robustness evidence, and reproducibility notes")}
<p>This appendix reports the verified technical evidence that accompanies the working paper. All statistics are taken from committed repository outputs. The statistical pipeline was rerun from original Census microdata for this revision; the paired subgroup inference and industry classification were corrected without adding model specifications.</p>

<h2>Appendix A. Model Specifications and Variable Definitions</h2>
<p>Table A1 lists the specifications used in the working paper. Reference categories are high school or GED, White non-Hispanic, and Suffolk/Boston Metro unless a specification omits region indicators.</p>
{html_table(
    ["ID", "Specification", "Outcome", "Distinctive feature"],
    [
        ["M3 / R1", "Primary earnings model", "ln(annual wages)", "Region indicators; SDR-80"],
        ["W1", "Weeks-worked companion", "ln(annual wages)", "Adds ln(WKWN) to M3"],
        ["R5", "Full-time, full-year", "ln(annual wages)", "WKHP ≥ 35 and WKWN ≥ 50"],
        ["R6", "Hourly earnings", "ln(hourly wage)", "Hourly wage = wages / (WKHP × WKWN)"],
        ["R4", "Harmonized New England", "ln(annual wages)", "Omits Massachusetts region indicators"],
        ["LPM", "Employment probability", "Employed indicator", "Age 25–64 universe; SDR-80"],
        ["Logit", "Employment odds", "Employed indicator", "Unweighted maximum likelihood"],
    ],
    caption="Table A1. Definitions of reported model specifications",
    note="Source: docs/pre_analysis_plan.md, scripts/09_replicate_weights_and_ne.py, scripts/12_build_v4_pipeline.py, and verified v4 outputs.",
    allow_break=True,
)}
<p>Potential experience equals age minus years of schooling minus 6, clipped at zero. Real 2024 wages equal nominal WAGP multiplied by ADJINC/1,000,000. Full-time, full-year status requires at least 35 usual weekly hours and 50 weeks worked.</p>

<h2>Appendix B. Complete Primary Regression Table</h2>
<p>Table B1 reports Model M3 coefficients with official SDR standard errors. Education contrasts versus high school or GED are also expressed as Halvorsen–Palmquist percentages where those transformations are stored in the verified output.</p>
{html_table(
    ["Term", "β", "SDR SE", "HP %", "p (SDR)"],
    m3_rows,
    numeric_cols={1, 2, 3, 4},
    caption="Table B1. Model M3, Massachusetts 2024 (N = 28,508)",
    note="Source: data/processed/v3/ma_2024_m1_m3_sdr_comparison.csv and platform_data_v4.json. The associate-versus-some-college contrast is estimated separately as β = 0.094781.",
    allow_break=True,
)}

<h2>Appendix C. Robustness Specifications</h2>
<p>Table C1 reports the nine existing robustness specifications and the additional weeks-worked specification. Figure C1 plots the associate-versus-some-college intervals.</p>
{html_table(
    ["ID", "Specification", "N", "SE", "AA vs. SC", "95% CI", "R²"],
    robust_rows,
    numeric_cols={2, 4, 5, 6},
    caption="Table C1. Robustness matrix for associate versus some college",
    note="R2, R3, R7, R8, and R9 use HC3 intervals in the verified matrix. R8 (winsorized 99th percentile) alters 0 observations because 1.301% of records sit at the Census top-code replacement ($751,285 real 2024 USD) and provides no additional robustness evidence beyond R2. R1, R4, R5, R6, and W1 use SDR-80. Source: data/processed/v4/robustness_matrix_v4.csv and ma_2024_m3_weeks_worked_sdr.csv.",
    allow_break=True,
    compact=True,
)}
<figure>
<img src="{figs['robust']}" alt="Robustness forest plot"/>
<figcaption><strong>Figure C1.</strong> Associate-versus-some-college associations across robustness specifications R1–R9. Source: verified robustness matrix.</figcaption>
</figure>
<p>The weeks-worked companion yields {pct(wk['aa_vs_sc_hp_pct'])} versus some college {ci_pct(wk['aa_vs_sc_ci95_lo'], wk['aa_vs_sc_ci95_hi'])} and {pct(wk['aa_vs_hs_hp_pct'])} versus high school {ci_pct(wk['aa_vs_hs_ci95_lo'], wk['aa_vs_hs_ci95_hi'])}. The ln(WKWN) coefficient is {wk['ln_wkwn_beta']:.6f}.</p>

<h2>Appendix D. Twenty-Seven Subgroup Associations and Multiple Testing</h2>
<p>Table D1 reports all {len(ctx["subgroups"])} subgroup estimates with unadjusted confidence intervals. Status follows the three-way rule used in the v5.2 release: Significant if BH-FDR <em>q</em> &lt; 0.05; Nominal only if <em>p</em> &lt; 0.05 but <em>q</em> ≥ 0.05; otherwise Inconclusive. Subgroup regressions use only associate and some-college workers, controlling for potential experience and its square, usual weekly hours, and sex (except in sex-specific models). They do not reproduce the full M3 control set. The ACS does not report degree-completion dates; age-group differences cannot identify earnings trajectories after graduation. {wald_note}</p>
{html_table(
    ["Dimension", "Subgroup", "N AA+SC", "HP %", "95% CI", "p", "q BH", "Status"],
    sub_rows,
    numeric_cols={2, 3, 4, 5, 6},
    caption="Table D1. Associate versus some college by subgroup, SDR-80",
    note="Source: platform_data_v4.json, ma_sdr_subgroups. Counts are unweighted associate plus some-college workers in the subgroup regression. FDR sig. = BH-FDR q &lt; 0.05; Nominal = p &lt; 0.05 but q ≥ 0.05; Inconcl. = otherwise.",
    allow_break=True,
    compact=True,
)}
<figure>
<img src="{figs['subgroups']}" alt="Subgroup forest plot"/>
<figcaption><strong>Figure D1.</strong> Subgroup forest plot. Filled circles are FDR-significant; open diamonds are nominal only; open squares are inconclusive. Source: 2024 Census PUMS SDR estimates; intervals are not adjusted for multiple testing.</figcaption>
</figure>

<h2>Appendix E. New England State Comparisons</h2>
<p>Table E1 applies the harmonized specification without Massachusetts-specific region indicators. Intervals in this table use heteroskedasticity-robust HC3 standard errors, matching <em>scripts/09_replicate_weights_and_ne.py</em> and the website New England comparison. For Massachusetts, that table reports {pct(9.52)} with HC3 interval {ci_pct(4.27, 15.03)}. The SDR interval for the same harmonized point estimate is {ci_pct(4.99, 14.25)} and is the interval used in the working-paper reconciliation.</p>
{html_table(
    ["State", "Working-age N", "AA FTFY median", "SC FTFY median", "AA vs. SC", "95% CI", "R²"],
    ne_rows,
    numeric_cols={1, 2, 3, 4, 5, 6},
    caption="Table E1. Harmonized New England comparison, 2024",
    note="Source: data/processed/v3/new_england_comparison_2024.csv. All Table E1 intervals use HC3 standard errors. Rhode Island’s reported interval crosses zero.",
    allow_break=True,
)}
<figure>
<img src="{figs['ne']}" alt="New England forest plot"/>
<figcaption><strong>Figure E1.</strong> Harmonized associate-versus-some-college associations in six New England states. Source: verified New England comparison table.</figcaption>
</figure>

<h2>Appendix F. National Purchasing-Power Atlas</h2>
<p>The atlas reports real median household income from Census CPS ASEC series MEHOINUS&#123;ST&#125;A672N, retrieved through FRED in constant 2025 C-CPI-U dollars. These household-income figures are distinct from the individual worker earnings used in the Massachusetts regressions. Regional price parities are BEA 2024 all-items indexes, U.S. = 100. Massachusetts ranks first both before and after RPP adjustment: household income {usd(115000)} before adjustment and {usd(108762)} after adjustment, with RPP = 105.735.</p>
{html_table(
    ["RPP rank", "Jurisdiction", "HH income", "2024 RPP", "RPP-adjusted HH income"],
    atlas_rows,
    numeric_cols={0, 2, 3, 4},
    caption="Table F1. Top 15 jurisdictions by RPP-adjusted real median household income",
    note="Source: data/processed/v4/national_atlas_51_states_2024.csv. The complete 51-jurisdiction file is committed in the repository.",
    allow_break=True,
)}

<h2>Appendix G. Massachusetts Regional Descriptive Patterns</h2>
<p>Table G1 reports descriptive regional worker counts and medians. These figures are not the subgroup regression estimates in Appendix D.</p>
{html_table(
    ["Region", "Worker N", "BA+ share", "Median earnings", "AA median"],
    region_rows,
    numeric_cols={1, 2, 3, 4},
    caption="Table G1. Massachusetts regional descriptive statistics, working-age workers, 2024",
    note="Source: data/processed/ma_region_analysis_2024.csv.",
)}

<h2>Appendix H. Quantile and Percentile Evidence</h2>
<p>Unweighted quantile regressions compare education tiers with high school or GED. Table H1 reports the associate-degree and some-college rows. Survey-weighted percentile gaps in Table H2 compare associate-degree and some-college earnings at selected quantiles and include SDR standard errors for the percentage gap.</p>
{html_table(
    ["Quantile", "Education tier", "HP % vs. HS", "95% CI", "p"],
    q_rows,
    numeric_cols={0, 2, 3, 4},
    caption="Table H1. Unweighted quantile regressions versus high school or GED",
    note="Source: data/processed/v3/ma_2024_quantile_5pct.csv. Quantile models are unweighted diagnostics.",
    allow_break=True,
)}
{html_table(
    ["Quantile", "AA earnings", "SC earnings", "AA vs. SC", "SDR SE"],
    pct_rows,
    numeric_cols={0, 1, 2, 3, 4},
    caption="Table H2. Survey-weighted percentile earnings and associate-versus-some-college gaps",
    note="Source: platform_data_v4.json, weighted_percentile_gaps.",
)}
<figure class="compact">
<img src="{figs['percentiles']}" alt="Weighted percentile gaps"/>
<figcaption><strong>Figure H1.</strong> Survey-weighted associate-versus-some-college percentile gaps with approximate 95% SDR intervals. Source: verified weighted percentile gaps.</figcaption>
</figure>

<h2>Appendix I. Employment Selection Diagnostics</h2>
<p>Table I1 reports labor-force and employment rates for adults aged 25–64. The weighted linear probability model associates associate-degree completion with {pp(ctx['emp']['lpm_aa_vs_hs_pp'])} employment relative to high school or GED (SDR SE = {ctx['emp']['lpm_aa_vs_hs_sdr_se_pp']:.2f} pp) and some college with {pp(ctx['emp']['lpm_sc_vs_hs_pp'])} (SDR SE = {ctx['emp']['lpm_sc_vs_hs_sdr_se_pp']:.2f} pp). Unweighted logit odds ratios are {ctx['emp']['logit_or_aa_vs_hs']:.3f} for associate versus high school and {ctx['emp']['logit_or_sc_vs_hs']:.3f} for some college versus high school.</p>
{html_table(
    ["Education", "N aged 25–64", "Labor-force rate", "Employment rate"],
    emp_rows,
    numeric_cols={1, 2, 3},
    caption="Table I1. Labor-force and employment rates, Massachusetts adults aged 25–64",
    note="Source: data/processed/v3/ma_2024_employment_selection.csv.",
)}

<h2>Appendix J. College Scorecard Context</h2>
<p>College Scorecard figures describe institutions, not the ACS worker sample. Among 16 Massachusetts public associate-degree institutions, median completer debt is {usd(9000)}, median in-state tuition is {usd(6105)}, and median 10-year earnings are {usd(49012)}. Scorecard missingness is documented in the repository tests: tuition is missing for 47 of 140 institutions, and completer debt is missing for 26.</p>
{html_table(
    ["Sector", "N schools", "10-year earnings", "Median debt", "In-state tuition", "Completion"],
    sc_rows,
    numeric_cols={1, 2, 3, 4, 5},
    caption="Table J1. Massachusetts College Scorecard sector medians",
    note="Source: platform_data_v4.json, scorecard_debt, checked against data/raw/v4/ma_college_scorecard_debt_v4.json. An em dash marks a sector field that is suppressed or missing for every institution in that sector, including Private Nonprofit Associate completion and certificate-sector in-state tuition.",
    allow_break=True,
)}

<h2>Appendix K. Simulator Assumptions</h2>
<p>The platform simulator is a hypothetical cash-flow illustration. It is not an empirical result. Baseline wages are the 2024 Massachusetts full-time/full-year medians. Associate-degree tuition is the public-college median of {usd(6105)}. Opportunity cost is the forgone wage during years in school. Real wage growth and the real discount rate use the exact Fisher formula. Monte Carlo bands use 200 seeded draws with seed 4219. The simulator does not double-count debt: net tuition is charged during school years, and loan principal is not deducted again later.</p>
{html_table(
    ["Preset", "Horizon", "Grant", "Nominal growth", "Inflation", "Discount rate", "Simulated AA vs. HS NPV"],
    [
        ["Conservative", "30 years", usd(0), "2.5%", "3.0%", "5.5%", usd(ctx['npv_cons'])],
        ["Baseline", "35 years", usd(2500), "3.5%", "2.5%", "4.0%", usd(ctx['npv_base'])],
        ["Optimistic", "40 years", usd(5000), "4.5%", "2.0%", "3.5%", usd(ctx['npv_opt'])],
    ],
    numeric_cols={1, 2, 6},
    caption="Table K1. Published simulator presets and associate-versus-high-school NPV illustrations",
    note="NPV figures were reproduced from the published simulator arithmetic and match the platform values. Different presets use different horizons and assumptions; the three NPV figures are not a confidence interval.",
)}

<h2>Appendix L. Regeneration, Verification, Tests, and Dependencies</h2>
<p>Raw Census files are omitted from git because of size. Download and preparation instructions are in <em>docs/reproducibility.md</em>. After the prepared files are in place, regeneration follows scripts 02, 03, 04, 09, and 12, then <em>scripts/verify_independent.py</em>. The independent pure-NumPy check reproduced the primary M3 contrast, the weeks-worked contrast, and the employment LPM within 10<sup>−6</sup>:</p>
<p class="small">M3 AA vs. SC: diff = 0.094781, SDR SE = 0.021788, HP = +9.94%.<br/>
M3 + ln(WKWN) AA vs. SC: diff = 0.093420, SDR SE = 0.019933, HP = +9.79%.<br/>
Employment LPM AA vs. HS: +11.11 pp, SDR SE = 0.96 pp, N = 37,349.</p>
<p>Pinned regeneration versions recorded on 25 December 2026 include pandas 3.1.2, NumPy 2.5.5, SciPy 1.18.1, statsmodels 0.15.0, scikit-learn 1.10.0, matplotlib 3.11.2, pypdf 7.4.2, WeasyPrint 70.0, pytest 9.2.0, and ruff 0.17.8. The repository test suite checks sample totals, replicate-weight code, the $1,000 real-wage cutoff, the weeks-worked estimates, three-state subgroup labeling, atlas arithmetic, Scorecard missingness, retrospective-specification wording, and privacy constraints.</p>
<p>Cinelli–Hazlett (2020) sensitivity values are computed as conventional WLS approximations using consistent <em>t</em>-statistics and residual degrees of freedom (<em>df</em> = {num(ctx["aasc"]["sensitivity_aa_vs_sc"]["df_resid"])}) from the same M3 regression, clearly distinguished from the official 80-replicate Census SDR inference used for all primary earnings estimates. Under this conventional WLS approximation (which ignores complex ACS survey design), RV<sub><em>q</em>=1</sub> = {ctx["aasc"]["sensitivity_aa_vs_sc"]["rv_pct"]:.2f}% (RV<sub><em>q</em>=1,<em>α</em>=0.05</sub> = {ctx["aasc"]["sensitivity_aa_vs_sc"]["rv_q1_a05_pct"]:.2f}%, <em>t</em><sub>WLS</sub> = {ctx["aasc"]["sensitivity_aa_vs_sc"]["wls_t"]:.3f}, partial <em>R</em><sup>2</sup> = {ctx["aasc"]["sensitivity_aa_vs_sc"]["partial_r2"]:.6f}) for associate versus some college, and RV<sub><em>q</em>=1</sub> = {ctx["aasc"]["sensitivity_aa_vs_hs"]["rv_pct"]:.2f}% (RV<sub><em>q</em>=1,<em>α</em>=0.05</sub> = {ctx["aasc"]["sensitivity_aa_vs_hs"]["rv_q1_a05_pct"]:.2f}%, <em>t</em><sub>WLS</sub> = {ctx["aasc"]["sensitivity_aa_vs_hs"]["wls_t"]:.3f}, partial <em>R</em><sup>2</sup> = {ctx["aasc"]["sensitivity_aa_vs_hs"]["partial_r2"]:.6f}) for associate versus high school. These values replace an earlier mixed-inference calculation that combined SDR standard errors with conventional residual degrees of freedom; they reinforce that the findings are observational associations rather than causal proof. Five-fold cross-validation for M3 reports mean RMSE 0.6889 and mean <em>R</em><sup>2</sup> 0.4265. The official Census Massachusetts WAGP threshold is $485,000 and the replacement value is $740,000 nominal ($751,285 real 2024 USD; 2024 PUMS Top &amp; Bottom Coded Values, WAGTPCT and T_WAG). In this sample, {num(ctx["v3"]["topcoding_audit"]["n_at_max"])} records ({ctx["v3"]["topcoding_audit"]["pct_at_max"]:.3f}% unweighted; {ctx["v3"]["topcoding_audit"]["pct_at_max_weighted"]:.3f}% weighted) have the replacement value. Because more than 1% of observations sit at the top-code replacement, both the unweighted and weighted 99th percentiles equal the maximum observed wage ($751,285); 99th-percentile winsorization alters <strong>{ctx["v3"]["topcoding_audit"]["n_winsorized_99"]} observations</strong> and provides no additional robustness evidence beyond the full-sample regression. Excluding all {num(ctx["v3"]["topcoding_audit"]["n_at_max"])} top-coded records (<em>N</em> = {num(ctx["v3"]["topcoding_audit"]["n_excl_top"])}) leaves the associate-versus-high-school M3 association at {pct(ctx["v3"]["topcoding_audit"]["m3_aa_excl_top_hp"])}.</p>

<h2>Appendix M. Supplementary Figure Notes</h2>
<p>Figures C1, D1, E1, and H1 are regenerated for print and grayscale readability from the verified tables in this appendix. Earlier dashboard-style figures remain in <em>paper/figures/</em> for provenance. Descriptive median earnings by education also appear in the executive brief as Figure 2.</p>
<figure>
<img src="{figs['medians']}" alt="Median earnings by education"/>
<figcaption><strong>Figure M1.</strong> Full-time, full-year median annual earnings by education, Massachusetts 2024. Source: verified descriptive SDR table.</figcaption>
</figure>
<p class="small"><strong>Disclosure.</strong> {DISCLOSURE}</p>
"""
    return wrap_html(f"{TITLE}: Technical Appendix", body, css_href, "appendix")
