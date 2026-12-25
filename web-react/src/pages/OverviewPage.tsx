import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Cell, LabelList } from 'recharts'
import { ArrowRight, FileText } from 'lucide-react'
import v4 from '../data/platform_data_v4.json'
import { V4_PDF_URL, type RouteId } from '../constants'
import { Callout } from '../components/ui'
import { fmtInt, fmtUsd } from '../utils'

export function OverviewPage({ onNavigate }: { onNavigate: (route: RouteId, sub?: string) => void }) {
  const medianRow = v4.weighted_percentile_gaps.find((g) => g.quantile === 0.5) ?? v4.weighted_percentile_gaps[2]

  const descriptiveMedianData = [
    {
      group: 'Some college, no degree',
      median: Math.round(medianRow.sc_usd),
      fill: '#64748B',
    },
    {
      group: 'Associate degree',
      median: Math.round(medianRow.aa_usd),
      fill: '#2DA89E',
    },
  ]

  const dollarGap = Math.round(medianRow.aa_usd - medianRow.sc_usd)

  return (
    <div className="space-y-8 sm:space-y-10">
      <section className="rounded-2xl bg-[#1C222B] border border-[#2D3543] p-6 sm:p-10 shadow-none">
        <p className="text-[14px] font-medium text-[#A3B0C2] mb-2">
          Wilfred · Massachusetts · Unpublished working paper
        </p>
        <h1 className="text-[32px] sm:text-[42px] font-bold tracking-tight text-[#E6E9EF] leading-[1.15] max-w-3xl">
          The Economic Value of Completing an Associate Degree
        </h1>
        <p className="mt-4 text-[17px] text-[#A3B0C2] leading-relaxed prose-measure">
          How much more do adults with an associate degree earn compared to those who attended college without finishing—or stopped after high school? This study examines Massachusetts, New England, and all 50 states plus D.C. using 2019–2024 U.S. Census data.
        </p>
        <div className="mt-6 flex flex-wrap gap-3">
          <button
            type="button"
            onClick={() => onNavigate('findings')}
            className="inline-flex items-center gap-2 rounded-lg bg-[#243B55] hover:bg-[#2F4B6C] text-[#E6E9EF] px-5 py-2.5 text-[15px] font-semibold transition-colors"
          >
            Read Full Findings
            <ArrowRight className="w-4 h-4" aria-hidden="true" />
          </button>
          <a
            href={V4_PDF_URL}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-2 rounded-lg bg-[#1C222B] hover:bg-[#252C38] border border-[#3A4454] text-[#E6E9EF] px-5 py-2.5 text-[15px] font-semibold transition-colors"
          >
            <FileText className="w-4 h-4" aria-hidden="true" />
            View Working Paper PDF
          </a>
        </div>
      </section>

      <section aria-labelledby="key-findings-heading" className="space-y-4">
        <h2 id="key-findings-heading" className="text-[24px] sm:text-[26px] font-bold text-[#E6E9EF]">
          Key Findings at a Glance
        </h2>
        <div className="grid md:grid-cols-2 gap-4">
          <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-6 shadow-none">
            <p className="text-[14px] font-medium text-[#A3B0C2]">
              Associate degree vs. some college, no degree
            </p>
            <p className="mt-2 text-[36px] sm:text-[42px] font-bold text-[#4FC3B9] leading-none tabular-nums">
              +{v4.meta.reconciled_headline.ma_m3_aa_vs_sc_hp_pct.toFixed(2)}%
            </p>
            <p className="mt-2 text-[14px] text-[#A3B0C2] tabular-nums">
              Adjusted earnings difference · 95% CI: +{v4.reconciliation_994_vs_952.m3_with_region_fe.aa_vs_sc_ci95_lo.toFixed(2)}% to +{v4.reconciliation_994_vs_952.m3_with_region_fe.aa_vs_sc_ci95_hi.toFixed(2)}%
            </p>
          </div>

          <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-6 shadow-none">
            <p className="text-[14px] font-medium text-[#A3B0C2]">
              Associate degree vs. high school diploma or GED
            </p>
            <p className="mt-2 text-[36px] sm:text-[42px] font-bold text-[#E6E9EF] leading-none tabular-nums">
              +{v4.meta.reconciled_headline.ma_m3_aa_vs_hs_hp_pct.toFixed(2)}%
            </p>
            <p className="mt-2 text-[14px] text-[#A3B0C2] tabular-nums">
              Adjusted earnings difference · 95% CI: +12.12% to +23.53%
            </p>
          </div>
        </div>

        <Callout tone="teal" title="What does this mean?">
          In Massachusetts, working adults aged 25–64 with an associate degree earn roughly <strong>10% more</strong> than similar workers who attended college without completing a degree, and roughly <strong>18% more</strong> than similar high school graduates, after accounting for hours worked, age/experience, sex, race/ethnicity, marital status, nativity, and region. These are observational comparisons from survey data, not guaranteed causal returns for an individual student.
        </Callout>
      </section>

      <section className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 sm:p-6 shadow-none space-y-4">
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <div>
            <h2 className="text-[22px] sm:text-[24px] font-bold text-[#E6E9EF]">
              2024 Weighted Median Annual Earnings in Massachusetts
            </h2>
            <p className="text-[14px] text-[#A3B0C2] mt-1">
              Descriptive medians (before regression adjustments): a difference of <strong className="text-[#E6E9EF] tabular-nums">{fmtUsd(dollarGap)}</strong> per year (+{medianRow.aa_vs_sc_pct.toFixed(1)}%).
            </p>
          </div>
          <span className="text-[13px] px-2.5 py-1 rounded-md bg-[#252C38] text-[#A3B0C2] font-medium">
            Descriptive ≠ Adjusted
          </span>
        </div>

        <div className="h-64 sm:h-72 w-full" role="img" aria-label={`Bar chart comparing 2024 weighted median earnings in Massachusetts: Some college, no degree earns ${fmtUsd(medianRow.sc_usd)}, while Associate degree earns ${fmtUsd(medianRow.aa_usd)}.`}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={descriptiveMedianData} margin={{ top: 28, right: 24, left: 12, bottom: 8 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#2D3543" vertical={false} />
              <XAxis dataKey="group" tick={{ fontSize: 14, fill: '#E6E9EF', fontWeight: 500 }} axisLine={{ stroke: '#3A4454' }} tickLine={false} />
              <YAxis
                tickFormatter={(v) => `$${Math.round(v / 1000)}k`}
                tick={{ fontSize: 13, fill: '#A3B0C2' }}
                domain={[0, 75000]}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                formatter={(v: number) => [fmtUsd(v), 'Weighted median earnings']}
                contentStyle={{ backgroundColor: '#1C222B', borderColor: '#2D3543', color: '#E6E9EF', borderRadius: 8, fontSize: 14 }} itemStyle={{ color: '#E6E9EF' }} labelStyle={{ color: '#A3B0C2' }}
              />
              <Bar dataKey="median" maxBarSize={120} isAnimationActive={false} radius={[6, 6, 0, 0]}>
                {descriptiveMedianData.map((entry) => (
                  <Cell key={entry.group} fill={entry.fill} />
                ))}
                <LabelList
                  dataKey="median"
                  position="top"
                  formatter={(v: number) => fmtUsd(v)}
                  style={{ fill: '#E6E9EF', fontWeight: 700, fontSize: 15 }}
                />
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        <p className="text-[13px] text-[#A3B0C2] border-t border-[#252C38] pt-3 leading-relaxed">
          Source: 2024 ACS 1-Year Public Use Microdata Sample (Massachusetts working adults aged 25–64 with positive wage earnings, weighted by PWGTP; 80 official Census SDR replicate weights). Descriptive medians compare overall groups without adjusting for hours worked, demographics, or region, so they differ from the regression-adjusted headline estimates above.
        </p>
      </section>

      <section aria-label="Research scope and sample sizes" className="grid sm:grid-cols-3 gap-4">
        <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 text-center sm:text-left">
          <p className="text-[32px] font-bold text-[#E6E9EF] leading-tight tabular-nums">
            {fmtInt(v4.meta.sample_sizes.pooled_all_rows_2019_2024)}
          </p>
          <p className="text-[14px] text-[#A3B0C2] mt-1">Pooled raw observations (2019, 2021–2024)</p>
        </div>
        <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 text-center sm:text-left">
          <p className="text-[32px] font-bold text-[#E6E9EF] leading-tight tabular-nums">
            {fmtInt(v4.meta.sample_sizes.ma_2024_prime_workers_n)}
          </p>
          <p className="text-[14px] text-[#A3B0C2] mt-1">Main 2024 regression sample (MA workers 25–64)</p>
        </div>
        <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 text-center sm:text-left">
          <p className="text-[32px] font-bold text-[#E6E9EF] leading-tight tabular-nums">
            {v4.national_atlas.length}
          </p>
          <p className="text-[14px] text-[#A3B0C2] mt-1">Jurisdictions in National Atlas (50 states + D.C.)</p>
        </div>
      </section>

      <Callout tone="amber" title="Important Limitation: Observational, Non-Causal Evidence">
        {v4.meta.disclaimers.causal} {v4.meta.disclaimers.mobility} Differences in unmeasured factors—such as prior preparation, career goals, or family resources—may explain part of the observed earnings gap.
      </Callout>

      <section className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-6 sm:p-8 shadow-none space-y-6">
        <div className="space-y-3 prose-measure">
          <h2 className="text-[24px] font-bold text-[#E6E9EF]">Executive Summary</h2>
          <p className="text-[16px] text-[#C0CAD8] leading-relaxed">
            Many community college students leave school with college credits but no credential. This research asks a practical policy question: how strongly is finishing an associate degree linked to higher earnings and higher probability of employment compared with stopping at “some college, no degree” or a high school diploma? Analyzing 2024 Massachusetts microdata alongside five other New England states and a 51-jurisdiction cost-of-living atlas, the evidence points to a consistent earnings gap favoring degree completion—though the size of that gap varies sharply across occupations, industries, and regions.
          </p>
        </div>

        <div className="grid md:grid-cols-3 gap-5 pt-2">
          <div className="space-y-1.5">
            <h3 className="text-[16px] font-semibold text-[#E6E9EF]">1. Clear Earnings Gap</h3>
            <p className="text-[15px] text-[#A3B0C2] leading-relaxed">
              Associate degree holders earn +9.94% more than similar workers with some college and no degree, and +17.69% more than high school graduates in Massachusetts.
            </p>
          </div>
          <div className="space-y-1.5">
            <h3 className="text-[16px] font-semibold text-[#E6E9EF]">2. Higher Employment Likelihood</h3>
            <p className="text-[15px] text-[#A3B0C2] leading-relaxed">
              Completing an associate degree is associated with an +11.11 percentage point higher probability of employment relative to high school graduates (adjusted model, n = {fmtInt(v4.employment_model_verified.n_obs)}).
            </p>
          </div>
          <div className="space-y-1.5">
            <h3 className="text-[16px] font-semibold text-[#E6E9EF]">3. Field of Work Matters</h3>
            <p className="text-[15px] text-[#A3B0C2] leading-relaxed">
              Across 27 subgroup tests, the largest earnings differences appear in healthcare (+34.7%) and trades/production (+14.7%), while differences in several white-collar roles are inconclusive.
            </p>
          </div>
        </div>

        <div className="border-t border-[#2D3543] pt-5 flex flex-wrap items-center justify-between gap-3 text-[15px]">
          <p className="text-[#A3B0C2] prose-measure">
            Want to see how the headline <strong>+9.94%</strong> compares to the harmonized New England figure of <strong>+9.52%</strong>? Both use the exact same sample and weights.
          </p>
          <button
            type="button"
            onClick={() => onNavigate('methodology')}
            className="text-[#4FC3B9] hover:underline font-semibold inline-flex items-center gap-1 shrink-0"
          >
            Read Methodology &amp; Reconciliation
            <ArrowRight className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>
      </section>
    </div>
  )
}
