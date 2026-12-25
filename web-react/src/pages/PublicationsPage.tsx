import { useMemo, useState } from 'react'
import { Check, Copy, Download, ExternalLink, FileText, Search } from 'lucide-react'
import platformData from '../data/platform_data.json'
import v4 from '../data/platform_data_v4.json'
import { BRIEF1_PDF_URL, V4_PDF_URL, V5_CHANGELOG } from '../constants'
import { Collapsible } from '../components/ui'
import { copyToClipboard, downloadBlob } from '../utils'

export function PublicationsPage() {
  const [litSearch, setLitSearch] = useState('')
  const [copiedId, setCopiedId] = useState<string | null>(null)

  const filteredRefs = useMemo(() => {
    const q = litSearch.trim().toLowerCase()
    return platformData.references.filter(
      (r) => !q || r.title.toLowerCase().includes(q) || r.author.toLowerCase().includes(q) || r.year.includes(q),
    )
  }, [litSearch])

  const exportBibtex = () => {
    const bib = filteredRefs
      .map(
        (r) =>
          `@${r.type || 'article'}{${r.id},\n  author = {${r.author}},\n  title = {${r.title}},\n  year = {${r.year}},\n  url = {${r.url || ''}}\n}`,
      )
      .join('\n\n')
    downloadBlob(bib, 'education_economics_references.bib', 'text/plain')
  }

  const handleCopyCitation = async (id: string, text: string) => {
    const ok = await copyToClipboard(text)
    if (ok) {
      setCopiedId(id)
      window.setTimeout(() => setCopiedId(null), 2000)
    }
  }

  const publications = [
    {
      id: 'wp-v4',
      title: v4.publications.working_paper.title,
      badge: 'Unpublished Working Paper · v4.0.0',
      summary:
        'Full empirical study examining the earnings and employment differences associated with completing an associate degree in Massachusetts (with 80-replicate Census SDR standard errors), across all six New England states, and in a 51-jurisdiction cost-of-living atlas.',
      abstract:
        'Using 2019–2024 ACS 1-Year PUMS microdata (N = 28,508 in the primary 2024 Massachusetts regression sample), this working paper estimates covariate-adjusted earnings differences for associate degree completers relative to workers with some college and no degree (+9.94%, 95% SDR CI [+5.35%, +14.74%]) and high school graduates (+17.69%, 95% SDR CI [+12.12%, +23.53%]). It reconciles the +9.94% headline estimate with the +9.52% cross-state harmonized New England figure, tests 27 subgroups under Benjamini-Hochberg FDR control, and pairs these estimates with BEA 2024 Regional Price Parities across all 50 states and D.C. All results represent observational associations, not causal treatment effects.',
      pdfUrl: V4_PDF_URL,
      citation: `Wilfred (2026). "${v4.publications.working_paper.title}." Unpublished working paper, version 4.0.0. https://wilfred1x.github.io/education-economics-research/`,
    },
    {
      id: 'brief-1',
      title: 'Completing an Associate Degree vs. Some College in Massachusetts',
      badge: 'Policy Brief · Unpublished',
      summary:
        'Concise, accessible policy brief summarizing the Massachusetts earnings gap between associate degree completion and leaving college with credits but no credential, highlighting occupation and age patterns.',
      abstract:
        'Many students earn college credits without completing a credential. This brief distills the core Massachusetts findings for educators, policymakers, and students—explaining the +9.94% adjusted earnings gap, higher employment probability (+11.11 pp vs. high school), and why healthcare and trades show the largest observed earnings differences.',
      pdfUrl: BRIEF1_PDF_URL,
      citation: `Wilfred (2026). "Completing an Associate Degree vs. Some College in Massachusetts." Unpublished policy brief. https://wilfred1x.github.io/education-economics-research/`,
    },
    {
      id: 'brief-2',
      title: 'Cost of Living, RPP Adjustment, and Regional Wage Gaps Across 50 States + D.C.',
      badge: 'Research Brief · Unpublished',
      summary:
        'Explores how nominal median household income rankings shift once adjusted for BEA 2024 Regional Price Parities, comparing high-cost states like Massachusetts against lower-cost peers.',
      abstract:
        'Nominal income rankings can overstate purchasing power differences across states. Applying BEA 2024 Regional Price Parities (U.S. = 100) to ACS 2024 household income data across 51 jurisdictions clarifies where living standards are genuinely higher after adjusting for local price levels.',
      pdfUrl: null,
      citation: `Wilfred (2026). "Cost of Living, RPP Adjustment, and Regional Wage Gaps Across 50 States + D.C." Unpublished research brief. https://wilfred1x.github.io/education-economics-research/`,
    },
  ]

  const allChangelog = [...V5_CHANGELOG, ...v4.publications.changelog]

  return (
    <div className="space-y-8">
      <div className="space-y-2">
        <h1 className="text-[30px] sm:text-[36px] font-bold text-[#0F294A] leading-tight">
          Publications &amp; References
        </h1>
        <p className="text-[16px] text-[#475569] prose-measure">
          Download unpublished working papers and briefs, copy formatted citations, search the literature database, or review the public revision history.
        </p>
      </div>

      <section className="space-y-4">
        {publications.map((pub) => (
          <article key={pub.id} className="rounded-xl bg-white border border-slate-200 p-5 sm:p-6 shadow-sm space-y-4">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div className="space-y-1.5 max-w-3xl">
                <span className="inline-block text-[12px] font-medium px-2.5 py-0.5 rounded-md bg-slate-100 text-[#475569] border border-slate-200">
                  {pub.badge}
                </span>
                <h2 className="text-[20px] sm:text-[22px] font-bold text-[#0F294A] leading-snug">
                  {pub.title}
                </h2>
                <p className="text-[15px] text-slate-700 leading-relaxed">{pub.summary}</p>
              </div>
            </div>

            <div className="flex flex-wrap gap-2.5">
              {pub.pdfUrl ? (
                <a
                  href={pub.pdfUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-[#0F294A] hover:bg-[#193b68] text-white text-[14px] font-medium transition-colors"
                >
                  <FileText className="w-4 h-4" aria-hidden="true" />
                  Download PDF
                </a>
              ) : (
                <span className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-slate-100 text-[#475569] text-[14px] font-medium">
                  HTML overview in National Atlas
                </span>
              )}
              <button
                type="button"
                onClick={() => handleCopyCitation(pub.id, pub.citation)}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-[#0F294A] text-[14px] font-medium transition-colors"
              >
                {copiedId === pub.id ? (
                  <>
                    <Check className="w-4 h-4 text-[#0F766E]" aria-hidden="true" />
                    Copied citation
                  </>
                ) : (
                  <>
                    <Copy className="w-4 h-4" aria-hidden="true" />
                    Copy citation
                  </>
                )}
              </button>
            </div>

            <Collapsible title="Read abstract">
              <p className="text-[14px] text-slate-700 leading-relaxed prose-measure">{pub.abstract}</p>
            </Collapsible>
          </article>
        ))}
      </section>

      <section className="rounded-xl bg-white border border-slate-200 p-5 sm:p-6 shadow-sm space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-[22px] font-bold text-[#0F294A]">Literature Database</h2>
            <p className="text-[14px] text-[#475569] tabular-nums">
              Showing {filteredRefs.length} of {platformData.references.length} cited works.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <div className="relative">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" aria-hidden="true" />
              <input
                value={litSearch}
                onChange={(e) => setLitSearch(e.target.value)}
                placeholder="Search author or title..."
                aria-label="Search literature database"
                className="pl-9 pr-3 py-1.5 rounded-lg border border-slate-300 text-[14px] w-52"
              />
            </div>
            <button
              type="button"
              onClick={exportBibtex}
              className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg bg-[#0F766E] hover:bg-[#0d655e] text-white text-[13px] font-medium"
            >
              <Download className="w-4 h-4" aria-hidden="true" />
              Export BibTeX (.bib)
            </button>
          </div>
        </div>

        <div className="space-y-2.5 max-h-80 overflow-y-auto pr-1">
          {filteredRefs.map((r) => (
            <div key={r.id} className="rounded-lg border border-slate-200 p-3.5 flex items-start justify-between gap-3 text-[14px]">
              <div>
                <p className="font-semibold text-[#0F294A]">{r.title}</p>
                <p className="text-[#475569] text-[13px] mt-0.5">{r.author} ({r.year})</p>
              </div>
              {r.url && (
                <a
                  href={r.url}
                  target="_blank"
                  rel="noreferrer"
                  className="text-[#0F766E] hover:underline inline-flex items-center gap-1 shrink-0 text-[13px] font-medium"
                >
                  Source
                  <ExternalLink className="w-3.5 h-3.5" aria-hidden="true" />
                </a>
              )}
            </div>
          ))}
        </div>
      </section>

      <section className="rounded-xl bg-white border border-slate-200 p-5 sm:p-6 shadow-sm space-y-4">
        <h2 className="text-[22px] font-bold text-[#0F294A]">Public Revision History</h2>
        <ol className="divide-y divide-slate-100 text-[14px]">
          {allChangelog.map((c) => (
            <li key={c.version} className="py-3 flex flex-col sm:flex-row sm:items-baseline gap-1 sm:gap-4">
              <div className="shrink-0 w-36 tabular-nums">
                <strong className="text-[#0F294A]">v{c.version}</strong>{' '}
                <span className="text-[#475569] text-[13px]">({c.date})</span>
              </div>
              <p className="text-slate-700 leading-relaxed">{c.notes}</p>
            </li>
          ))}
        </ol>
      </section>
    </div>
  )
}
