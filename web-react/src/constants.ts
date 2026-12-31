import platformData from './data/platform_data.json'

export type RouteId =
  | 'overview'
  | 'findings'
  | 'explorer'
  | 'methodology'
  | 'publications'
  | 'about'

export const ROUTES: { id: RouteId; label: string; description: string }[] = [
  { id: 'overview', label: 'Overview', description: 'Key findings in 60 seconds' },
  { id: 'findings', label: 'Findings', description: 'Earnings, subgroups, model stability, and New England' },
  { id: 'explorer', label: 'Data Explorer', description: 'National Atlas, Pathway Simulator, and Learning Lab' },
  { id: 'methodology', label: 'Methodology', description: 'Data, equations, reconciliation, and limitations' },
  { id: 'publications', label: 'Publications', description: 'Research brief, working paper, appendix, and citations' },
  { id: 'about', label: 'About', description: 'Author background and research focus' },
]

export const PLATFORM_VERSION = '5.2.5'
export const MANUSCRIPT_VERSION = '4.0.0'
export const REPO_URL = platformData.links.repo
export const REPRODUCIBILITY_GUIDE_URL = `${REPO_URL}/blob/main/docs/reproducibility.md`
export const AUTHOR_EMAIL = 'wilfred.assolloh@bhcc.edu'

export const BRIEF_PDF_PATH = './executive_research_brief.pdf'
export const PAPER_PDF_PATH = './main_working_paper.pdf'
export const APPENDIX_PDF_PATH = './technical_appendix.pdf'

export const BRIEF_DRIVE_URL = 'https://drive.google.com/file/d/1aV80WAGuzXUkZu5jM47PF6diA7qKhAuK/view?usp=drivesdk'
export const PAPER_DRIVE_URL = 'https://drive.google.com/file/d/1I3bmBHKlpW4YteNvFhGIuHJFM00oS4Pt/view?usp=drivesdk'
export const APPENDIX_DRIVE_URL = 'https://drive.google.com/file/d/1-jSSy4VcnY1_rRp_crkiHti8hOOSu7iY/view?usp=drivesdk'

export interface SpecMeta {
  id: string
  shortName: string
  purpose: string
  equation: string
  seNote: string
}

export const SPEC_META: Record<string, SpecMeta> = {
  R1: {
    id: 'R1',
    shortName: 'Main Model (Region Controls + Survey SEs)',
    purpose: 'Primary headline specification. Adjusts for Massachusetts sub-state regions and uses 80 official Census replicate weights for standard errors.',
    equation: 'ln(wage) ~ C(edu_cat) + pot_exp + pot_exp² + female + married + native_born + C(race_cat) + ln(hours) + C(reg_cat)',
    seNote: 'SDR-80 (official Census replicate weights)',
  },
  R2: {
    id: 'R2',
    shortName: 'Main Model (Robust HC3 SEs)',
    purpose: 'Checks whether confidence intervals change when using MacKinnon-White HC3 heteroskedasticity-consistent standard errors instead of Census replicate weights.',
    equation: 'ln(wage) ~ C(edu_cat) + pot_exp + pot_exp² + female + married + native_born + C(race_cat) + ln(hours) + C(reg_cat)',
    seNote: 'HC3 (heteroskedasticity-consistent)',
  },
  R3: {
    id: 'R3',
    shortName: 'Unweighted Regression',
    purpose: 'Shows how point estimates shift if ACS person weights (PWGTP) are omitted. Unweighted results tend to overstate average gaps relative to population-weighted estimates.',
    equation: 'ln(wage) ~ C(edu_cat) + pot_exp + pot_exp² + female + married + native_born + C(race_cat) + ln(hours) + C(reg_cat) [unweighted]',
    seNote: 'HC3 (unweighted sample)',
  },
  R4: {
    id: 'R4',
    shortName: 'Cross-State Harmonized (No MA Region FE)',
    purpose: 'Removes Massachusetts-specific sub-state region controls so Massachusetts can be compared directly to the other five New England states on an identical formula.',
    equation: 'ln(wage) ~ C(edu_cat) + pot_exp + pot_exp² + female + married + native_born + C(race_cat) + ln(hours)',
    seNote: 'SDR-80 (official Census replicate weights)',
  },
  R5: {
    id: 'R5',
    shortName: 'Full-Time, Full-Year Workers Only',
    purpose: 'Restricts the sample to workers employed at least 50 weeks per year and 35+ hours per week to isolate earnings differences among full-time, full-year jobs.',
    equation: 'ln(wage) ~ C(edu_cat) + pot_exp + pot_exp² + female + married + native_born + C(race_cat) + ln(hours) + C(reg_cat) [FTFY]',
    seNote: 'SDR-80 (official Census replicate weights)',
  },
  R6: {
    id: 'R6',
    shortName: 'Hourly Wage Outcome',
    purpose: 'Uses estimated hourly wage (annual wages divided by annual hours) instead of annual earnings, testing whether differences reflect pay rates or hours worked.',
    equation: 'ln(hourly_wage) ~ C(edu_cat) + pot_exp + pot_exp² + female + married + native_born + C(race_cat) + C(reg_cat)',
    seNote: 'SDR-80 (official Census replicate weights)',
  },
  R7: {
    id: 'R7',
    shortName: 'Excluding Top-Coded Earners',
    purpose: 'Drops the 371 observations at the published 2024 Massachusetts WAGP replacement ($740,000; the threshold is $485,000) to confirm headline estimates are not distorted by top-coding.',
    equation: 'ln(wage) ~ C(edu_cat) + pot_exp + pot_exp² + female + married + native_born + C(race_cat) + ln(hours) + C(reg_cat) [excl. top-coded]',
    seNote: 'HC3 (heteroskedasticity-consistent)',
  },
  R8: {
    id: 'R8',
    shortName: 'Winsorized at 99th Percentile',
    purpose: 'Retained for completeness, but alters 0 observations because 1.301% of records (371 workers) sit at the Census top-code replacement ($740,000 nominal / $751,285 real 2024 dollars), making the 99th percentile equal the maximum observed wage. Provides no additional robustness evidence beyond R2; see R7 for the active top-code exclusion check.',
    equation: 'ln(wage_w99) ~ C(edu_cat) + pot_exp + pot_exp² + female + married + native_born + C(race_cat) + ln(hours) + C(reg_cat)',
    seNote: 'HC3 (heteroskedasticity-consistent)',
  },
  R9: {
    id: 'R9',
    shortName: 'Core Working Age (25–54 Only)',
    purpose: 'Excludes adults aged 55–64 to test whether early-retirement transitions influence the estimated associate degree earnings difference.',
    equation: 'ln(wage) ~ C(edu_cat) + pot_exp + pot_exp² + female + married + native_born + C(race_cat) + ln(hours) + C(reg_cat) [age 25–54]',
    seNote: 'HC3 (heteroskedasticity-consistent)',
  },
}

export const TERM_GLOSSARY: Record<string, { short: string; detail: string; category: 'Beginner' | 'Intermediate' | 'Advanced' }> = {
  'Median earnings': {
    short: 'Middle value of earnings',
    detail: 'Half of workers earn above the median and half earn below it. Unlike an average (mean), a median is not pulled sharply upward by very high earners.',
    category: 'Beginner',
  },
  'Percentage vs. percentage points': {
    short: 'Relative change vs. arithmetic gap',
    detail: 'Moving from 70% to 80% employment is an increase of 10 percentage points (80 − 70), not 10%. Earnings differences are reported as relative percentages (%).',
    category: 'Beginner',
  },
  'Adjusted earnings difference': {
    short: 'Regression comparison holding other factors constant',
    detail: 'Compares workers with different degrees who have similar observed age/experience, sex, marital status, nativity, race/ethnicity, hours worked, and region. Still observational, not causal.',
    category: 'Intermediate',
  },
  '95% confidence interval': {
    short: 'Range of plausible values under repeated sampling',
    detail: 'If the same survey were repeated many times, roughly 95% of intervals built this way would contain the true population parameter. Intervals crossing 0 mean the estimate is statistically inconclusive.',
    category: 'Intermediate',
  },
  SDR: {
    short: 'Successive Difference Replication (80 Census weights)',
    detail: 'The U.S. Census Bureau provides 80 replicate weights (PWGTP1–PWGTP80) so researchers can estimate survey-design standard errors using SE = sqrt((4/80) × sum((theta_r − theta_0)²)).',
    category: 'Advanced',
  },
  HC3: {
    short: 'Heteroskedasticity-consistent standard error',
    detail: 'MacKinnon-White HC3 adjusts OLS/WLS standard errors when the spread of errors varies across earnings levels or groups, scaling squared residuals by 1/(1 − h_ii)².',
    category: 'Advanced',
  },
  HP: {
    short: 'Halvorsen-Palmquist exact percentage conversion',
    detail: 'In a log-earnings regression, a dummy coefficient β converts to an exact percentage difference using (exp(β) − 1) × 100%.',
    category: 'Intermediate',
  },
  FDR: {
    short: 'Benjamini-Hochberg False Discovery Rate (q_BH)',
    detail: 'When running 27 separate subgroup tests at once, some appear significant by chance. Under independent or appropriately positively dependent tests, BH-FDR controls the expected proportion of false discoveries among rejected hypotheses (defined as zero when none are rejected).',
    category: 'Advanced',
  },
  RPP: {
    short: 'Regional Price Parity (BEA 2024, U.S. = 100)',
    detail: 'Adjusts real median household income in constant 2025 dollars, before regional price adjustment, for cost-of-living differences. A state with RPP = 105.7 (like Massachusetts) has prices roughly 5.7% above the U.S. average.',
    category: 'Beginner',
  },
  'Opportunity cost': {
    short: 'Forgone earnings while studying',
    detail: 'The wages a student gives up while attending college full-time instead of working. In the pathway simulator, opportunity cost is counted alongside tuition and grants.',
    category: 'Beginner',
  },
  NPV: {
    short: 'Net Present Value',
    detail: 'Adds up future earnings minus school costs over a career horizon, discounting later dollars because a dollar received today is worth more than a dollar received decades from now.',
    category: 'Intermediate',
  },
}

export const STATE_ABBR_BY_FIPS: Record<string, string> = {
  '01': 'AL', '02': 'AK', '04': 'AZ', '05': 'AR', '06': 'CA',
  '08': 'CO', '09': 'CT', '10': 'DE', '11': 'DC', '12': 'FL',
  '13': 'GA', '15': 'HI', '16': 'ID', '17': 'IL', '18': 'IN',
  '19': 'IA', '20': 'KS', '21': 'KY', '22': 'LA', '23': 'ME',
  '24': 'MD', '25': 'MA', '26': 'MI', '27': 'MN', '28': 'MS',
  '29': 'MO', '30': 'MT', '31': 'NE', '32': 'NV', '33': 'NH',
  '34': 'NJ', '35': 'NM', '36': 'NY', '37': 'NC', '38': 'ND',
  '39': 'OH', '40': 'OK', '41': 'OR', '42': 'PA', '44': 'RI',
  '45': 'SC', '46': 'SD', '47': 'TN', '48': 'TX', '49': 'UT',
  '50': 'VT', '51': 'VA', '53': 'WA', '54': 'WV', '55': 'WI',
  '56': 'WY',
}

export const V5_CHANGELOG = [{ version: '5.2.5', date: '2026-12-31', notes: 'Correction-only maintenance: accessible inference labels, retrospective specification and executive summary, author/AI disclosures, real-income and simulator CSV exports, FDR definition, and publication metadata. Verified statistical estimates unchanged.' }, { version: '5.2.4', date: '2026-12-31', notes: 'Maintenance audit: corrected Cinelli-Hazlett robustness values to use consistent conventional WLS t and residual df (clearly distinguished from SDR-80 primary inference), disclosed that 99th-percentile winsorization alters 0 observations due to Census top-coding, updated CITATION.cff and test counts, and regenerated publications.' }, { version: '5.2.3', date: '2026-12-31', notes: 'Academic audit: paired SDR contrasts, corrected utilities and top-code terminology, synchronized outputs and publications.' }, { version: '5.2.2', date: '2026-12-27', notes: 'Patch release: public contact email is wilfred.assolloh@bhcc.edu. Verified v4.0 statistical estimates, sole authorship, and the AI-assisted tools disclosure are unchanged.' },
  { version: '5.2.1', date: '2026-12-26', notes: 'Final pre-outreach release: author attribution, Learning Lab classification, companion-sample wording, some-college limitation language, publication metadata, clickable brief links, and one-click README access. Verified v4.0 statistical estimates are unchanged.' },
  { version: '5.2.0', date: '2026-12-25', notes: 'Final checklist release: centered Overview on the single research question and 3 headline findings (earnings, employment probability, simulated net economic value), added Conservative/Baseline/Optimistic NPV simulator presets with no debt double-counting, presented annual/hourly/FTFY earnings side by side with contextual BLS labeling, labeled 27 subgroups as Appendix and secondary models/New England as Supplementary, fixed legacy outlier flag scoping, replaced sheepskin phrasing with observed credential-completion premium, archived v1.0 manuscript.md into paper/archive/, and synchronized version 5.2.0 across package.json, pyproject.toml, CITATION.cff, CHANGELOG.md, and website constants.' },
  {
    version: '5.1.0',
    date: '2026-12-25',
    notes: 'Final corrections release: explicitly labeled SE methods for both Massachusetts +9.52% confidence intervals (SDR-80 [+4.99%, +14.25%] vs. New England table [+4.27%, +15.03%]), distinguished p_raw < 0.05 (15/27) from Benjamini-Hochberg q_BH < 0.05 (12/27) on subgroup views, added 6 verified CCRC/MDRC/NBER/journal citations to Literature DB and references.bib with a comparative methodology note, separated working paper v4.0 and brief 1 PDF links, clarified National Atlas household income vs. individual earnings scope, and explicitly labeled Simulator nominal-vs-real Fisher and Monte Carlo assumptions.',
  },
  {
    version: '5.0.0',
    date: '2026-12-25',
    notes: 'Presentation and usability redesign as a public-facing academic publication: new navy/teal design system and typography scale, 6-item hash-routed navigation with mobile menu, 60-second Overview, interactive U.S. choropleth map for all 50 states + D.C., coefficient forest plots with 95% CIs, side-by-side model comparator, enhanced pathway simulator with cumulative earnings chart, and 3-level Learning Lab with persistent progress.',
  },
]
