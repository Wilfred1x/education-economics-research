import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Cell, LabelList } from 'recharts'
import { ArrowRight, FileText } from 'lucide-react'
import v4 from '../data/platform_data_v4.json'
import { BRIEF_PDF_PATH, type RouteId } from '../constants'
import { Callout } from '../components/ui'
import { fmtInt, fmtUsd } from '../utils'

export function OverviewPage({ onNavigate }: { onNavigate: (route: RouteId, sub?: string) => void }) {
  const medianRow = v4.weighted_percentile_gaps.find((g) => g.quantile === 0.5) ?? v4.weighted_percentile_gaps[2]
  const m3 = v4.reconciliation_994_vs_952.m3_with_region_fe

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
      <section className="rounded-2xl bg-[#1C222B] border border-[#2D3543] p-6 sm:p-8">
        <p className="text-[14px] font-medium text-[#A3B0C2] mb-2">
          Wilfred Assolloh · Bunker Hill Community College · Massachusetts · Unpublished working paper
        </p>
        <h1 className="text-[32px] sm:text-[40px] font-bold tracking-tight text-[#E6E9EF] leading-[1.15] max-w-3xl">
          The Economic Value of Completing an Associate Degree
        </h1>
        <p className="mt-4 text-[17px] text-[#A3B0C2] leading-relaxed prose-measure">
          Among Massachusetts workers aged 25–64, how strongly is associate degree completion associated with earnings and employment, relative to some college without a degree? This observational study focuses on the completion margin using 2024 ACS microdata, with supplementary New England and national comparisons.
        </p>
        <div className="mt-6 flex flex-wrap gap-3">
          <a
            href={BRIEF_PDF_PATH}
            download="executive_research_brief.pdf"
            className="inline-flex items-center gap-2 rounded-lg bg-[#243B55] hover:bg-[#2F4B6C] text-[#E6E9EF] px-5 py-2.5 text-[15px] font-semibold transition-colors"
          >
            <FileText className="w-4 h-4" aria-hidden="true" />
            Executive Research Brief
          </a>
          <button
            type="button"
            onClick={() => onNavigate('findings')}
            className="inline-flex items-center gap-2 rounded-lg bg-[#1C222B] hover:bg-[#252C38] border border-[#3A4454] text-[#E6E9EF] px-5 py-2.5 text-[15px] font-semibold transition-colors"
          >
            Full Findings
            <ArrowRight className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>
      </section>

      <section aria-labelledby="primary-finding-heading" className="rounded-2xl bg-[#193033] border border-[#255754] p-6 sm:p-8">
        <p className="text-[12px] font-semibold uppercase tracking-wide text-[#4FC3B9] mb-2">
          Primary empirical finding · Adjusted earnings
        </p>
        <h2 id="primary-finding-heading" className="text-[22px] sm:text-[24px] font-bold text-[#E6E9EF]">
          Associate degree vs. some college, no degree
        </h2>
        <p className="mt-3 text-[48px] sm:text-[64px] font-bold text-[#4FC3B9] leading-none tabular-nums">
          +{m3.aa_vs_sc_hp_pct.toFixed(2)}%
        </p>
        <p className="mt-3 text-[16px] text-[#D4DBE6] tabular-nums leading-relaxed">
          Adjusted annual earnings difference, 95% confidence interval [{m3.aa_vs_sc_ci95_lo >= 0 ? '+' : ''}{m3.aa_vs_sc_ci95_lo.toFixed(2)}%, +{m3.aa_vs_sc_ci95_hi.toFixed(2)}%].
        </p>
        <p className="mt-2 text-[14px] text-[#A3B0C2] tabular-nums">
          Model M3 · N = {fmtInt(m3.n_obs)} · 80-replicate Census SDR · R² = {m3.r2.toFixed(4)}
        </p>
      </section>

      <section aria-labelledby="supporting-findings-heading" className="space-y-4">
        <h2 id="supporting-findings-heading" className="text-[22px] sm:text-[24px] font-bold text-[#E6E9EF]">
          Supporting empirical findings
        </h2>
        <div className="grid md:grid-cols-2 gap-4">
          <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-6">
            <p className="text-[12px] font-semibold uppercase tracking-wide text-[#4FC3B9] mb-1">
              Empirical · Adjusted earnings
            </p>
            <p className="text-[14px] font-medium text-[#A3B0C2]">
              Associate degree vs. high school or GED
            </p>
            <p className="mt-2 text-[32px] font-bold text-[#4FC3B9] leading-none tabular-nums">
              +{m3.aa_vs_hs_hp_pct.toFixed(2)}%
            </p>
            <p className="mt-2 text-[13px] text-[#A3B0C2] tabular-nums leading-relaxed">
              Secondary adjusted earnings comparison from the same 2024 Massachusetts M3 sample.
            </p>
          </div>

          <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-6">
            <p className="text-[12px] font-semibold uppercase tracking-wide text-[#4FC3B9] mb-1">
              Empirical · Employment
            </p>
            <p className="text-[14px] font-medium text-[#A3B0C2]">
              Associate degree vs. high school or GED
            </p>
            <p className="mt-2 text-[32px] font-bold text-[#4FC3B9] leading-none tabular-nums">
              +{v4.employment_model_verified.lpm_aa_vs_hs_pp.toFixed(2)} percentage points
            </p>
            <p className="mt-2 text-[13px] text-[#A3B0C2] tabular-nums leading-relaxed">
              Higher probability of employment (SDR SE: {v4.employment_model_verified.lpm_aa_vs_hs_sdr_se_pp.toFixed(2)} percentage points, N = {fmtInt(v4.employment_model_verified.n_obs)}).
            </p>
          </div>
        </div>
      </section>

      <section className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-6 sm:p-8 space-y-4">
        <h2 className="text-[22px] sm:text-[24px] font-bold text-[#E6E9EF]">Interpretation</h2>
        <p className="text-[16px] text-[#C0CAD8] leading-relaxed prose-measure">
          In the 2024 Massachusetts sample, employed adults aged 25–64 with an associate degree have {m3.aa_vs_sc_hp_pct.toFixed(2)}% higher adjusted annual earnings than similar workers with some college and no degree (95% CI [+{m3.aa_vs_sc_ci95_lo.toFixed(2)}%, +{m3.aa_vs_sc_ci95_hi.toFixed(2)}%]), and {m3.aa_vs_hs_hp_pct.toFixed(2)}% higher adjusted earnings than similar high school graduates. Associate degree completion is also associated with a {v4.employment_model_verified.lpm_aa_vs_hs_pp.toFixed(2)} percentage-point higher probability of employment than high school or GED. These figures are conditional associations from observational survey data. They do not establish that completing an associate degree would raise earnings or employment for a particular person. Workers recorded as having some college and no degree are not assumed to have permanently left college.
        </p>
      </section>

      <section className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 sm:p-6 space-y-4">
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <div>
            <h2 className="text-[22px] sm:text-[24px] font-bold text-[#E6E9EF]">
              2024 Weighted Median Annual Earnings in Massachusetts
            </h2>
            <p className="text-[14px] text-[#A3B0C2] mt-1">
              Descriptive medians, before regression adjustment: a difference of <strong className="text-[#E6E9EF] tabular-nums">{fmtUsd(dollarGap)}</strong> per year (+{medianRow.aa_vs_sc_pct.toFixed(1)}%).
            </p>
          </div>
        </div>

        <div className="h-64 sm:h-72 w-full min-w-0 max-w-full" role="img" aria-label={`Bar chart comparing 2024 weighted median earnings in Massachusetts: Some college, no degree earns ${fmtUsd(medianRow.sc_usd)}, while Associate degree earns ${fmtUsd(medianRow.aa_usd)}.`}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={descriptiveMedianData} margin={{ top: 28, right: 16, left: 8, bottom: 8 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#2D3543" vertical={false} />
              <XAxis dataKey="group" tick={{ fontSize: 13, fill: '#E6E9EF', fontWeight: 500 }} axisLine={{ stroke: '#3A4454' }} tickLine={false} interval={0} />
              <YAxis
                tickFormatter={(v) => `$${Math.round(v / 1000)}k`}
                tick={{ fontSize: 13, fill: '#A3B0C2' }}
                domain={[0, 75000]}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                formatter={(v: number) => [fmtUsd(v), 'Weighted median earnings']}
                allowEscapeViewBox={{ x: false, y: true }}
                wrapperStyle={{ maxWidth: '100%', outline: 'none' }}
                contentStyle={{ backgroundColor: '#1C222B', borderColor: '#2D3543', color: '#E6E9EF', borderRadius: 8, fontSize: 14, whiteSpace: 'normal' }} itemStyle={{ color: '#E6E9EF' }} labelStyle={{ color: '#A3B0C2' }}
              />
              <Bar dataKey="median" maxBarSize={120} isAnimationActive={false} radius={[6, 6, 0, 0]}>
                {descriptiveMedianData.map((entry) => (
                  <Cell key={entry.group} fill={entry.fill} />
                ))}
                <LabelList
                  dataKey="median"
                  position="top"
                  formatter={(v: number) => fmtUsd(v)}
                  style={{ fill: '#E6E9EF', fontWeight: 700, fontSize: 14 }}
                />
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        <p className="text-[13px] text-[#A3B0C2] border-t border-[#252C38] pt-3 leading-relaxed">
          Source: 2024 ACS 1-Year Public Use Microdata Sample (Massachusetts working adults aged 25–64 with positive wage earnings, weighted by PWGTP). Descriptive medians compare overall groups without adjusting for hours worked, demographics, or region, so they differ from the adjusted earnings estimates above.
        </p>
      </section>

      <section aria-label="Research scope and sample sizes" className="grid sm:grid-cols-3 gap-4">
        <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5">
          <p className="text-[32px] font-bold text-[#E6E9EF] leading-tight tabular-nums">
            {fmtInt(v4.meta.sample_sizes.ma_2024_prime_workers_n)}
          </p>
          <p className="text-[14px] text-[#A3B0C2] mt-1">Primary 2024 Massachusetts regression observations</p>
        </div>
        <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5">
          <p className="text-[32px] font-bold text-[#E6E9EF] leading-tight tabular-nums">
            {fmtInt(v4.meta.sample_sizes.pooled_all_rows_2019_2024)}
          </p>
          <p className="text-[14px] text-[#A3B0C2] mt-1">Pooled raw observations for the supplementary multiyear analysis (2019, 2021–2024)</p>
        </div>
        <div className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5">
          <p className="text-[32px] font-bold text-[#E6E9EF] leading-tight tabular-nums">
            {v4.national_atlas.length}
          </p>
          <p className="text-[14px] text-[#A3B0C2] mt-1">Jurisdictions in the National Atlas of household income (50 states + D.C.)</p>
        </div>
      </section>

      <Callout tone="amber" title="Limitation">
        {v4.meta.disclaimers.causal} Detailed limitations are on the Methodology page.
      </Callout>
    </div>
  )
}
