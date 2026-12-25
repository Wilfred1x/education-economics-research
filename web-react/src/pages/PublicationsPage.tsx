import { useMemo, useState } from 'react'
import { Check, Copy, Download, ExternalLink, FileText, Search } from 'lucide-react'
import platformData from '../data/platform_data.json'
import v4 from '../data/platform_data_v4.json'
import literatureV51 from '../data/literature_v51.json'
import { BRIEF1_PDF_URL, MANUSCRIPT_VERSION, PLATFORM_VERSION, V4_PDF_URL, V5_CHANGELOG } from '../constants'
import { Callout, Collapsible } from '../components/ui'
import { copyToClipboard, downloadBlob } from '../utils'

interface ReferenceItem {
  id: string
  type?: string
  author: string
  title: string
  year: string
  journal?: string
  volume?: string
  number?: string
  pages?: string
  institution?: string
  doi?: string
  url?: string
  note?: string
}

export function PublicationsPage() {
  const [litSearch, setLitSearch] = useState('')
  const [copiedId, setCopiedId] = useState<string | null>(null)

  const allRefs: ReferenceItem[] = useMemo(() => {
    const existingIds = new Set(platformData.references.map((r) => r.id))
    const merged: ReferenceItem[] = [...platformData.references]
    for (const r of literatureV51 as ReferenceItem[]) {
      if (!existingIds.has(r.id)) merged.push(r)
    }
    return merged
  }, [])

  const filteredRefs = useMemo(() => {
    const q = litSearch.trim().toLowerCase()
    return allRefs.filter(
      (r) =>
        !q ||
        r.title.toLowerCase().includes(q) ||
        r.author.toLowerCase().includes(q) ||
        r.year.includes(q) ||
        (r.journal || '').toLowerCase().includes(q) ||
        (r.institution || '').toLowerCase().includes(q),
    )
  }, [allRefs, litSearch])

  const exportBibtex = () => {
    const bib = filteredRefs
      .map((r) => {
        const lines = [
          `@${r.type || 'article'}{${r.id},`,
          `  author = {${r.author}},`,
          `  title = {${r.title}},`,
        ]
        if (r.journal) lines.push(`  journal = {${r.journal}},`)
        if (r.institution) lines.push(`  institution = {${r.institution}},`)
        if (r.volume) lines.push(`  volume = {${r.volume}},`)
        if (r.number) lines.push(`  number = {${r.number}},`)
        if (r.pages) lines.push(`  pages = {${r.pages}},`)
        lines.push(`  year = {${r.year}},`)
        if (r.doi) lines.push(`  doi = {${r.doi}},`)
        lines.push(`  url = {${r.url || ''}}`)
        lines.push('}')
        return lines.join('\n')
      })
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
      badge: `Unpublished Working Paper · Manuscript v${MANUSCRIPT_VERSION}`,
      summary:
        'Full empirical study examining the earnings and employment differences associated with completing an associate degree in Massachusetts (with 80-replicate Census SDR standard errors), across all six New England states, and in a 51-jurisdiction cost-of-living atlas.',
      abstract:
        'Using 2019–2024 ACS 1-Year PUMS microdata (N = 28,508 in the primary 2024 Massachusetts regression sample), this working paper estimates covariate-adjusted conditional earnings associations for associate degree completers relative to workers with some college and no degree (+9.94%, 95% SDR CI [+5.35%, +14.74%]) and high school graduates (+17.69%, 95% SDR CI [+12.12%, +23.53%]). Adding ln(WKWN) to M3 leaves the association positive and similar (+9.79% vs. some college, 95% SDR CI [+5.59%, +14.17%]; +16.98% vs. high school, 95% SDR CI [+11.94%, +22.24%]; R² = 0.4906). It reconciles the +9.94% headline estimate with the +9.52% cross-state harmonized New England figure, tests 27 subgroups under Benjamini-Hochberg FDR control, and pairs these estimates with BEA 2024 Regional Price Parities across all 50 states and D.C. All results represent observational conditional associations, not causal returns.',
      pdfUrl: V4_PDF_URL,
      pdfLabel: 'Download Working Paper PDF (v4.0)',
      citation: `Wilfred (2026). "${v4.publications.working_paper.title}." Unpublished working paper, manuscript version ${MANUSCRIPT_VERSION} (platform v${PLATFORM_VERSION}). https://wilfred1x.github.io/education-economics-research/`,
    },
    {
      id: 'brief-1',
      title: 'Completing an Associate Degree vs. Some College in Massachusetts',
      badge: 'Policy Brief 1 · Unpublished',
      summary:
        'Concise, accessible policy brief summarizing the Massachusetts earnings gap between associate degree completion and leaving college with credits but no credential, highlighting occupation and age patterns.',
      abstract:
        'Many students earn college credits without completing a credential. This brief distills the core Massachusetts findings for educators, policymakers, and students—explaining the +9.94% adjusted earnings gap, higher employment probability (+11.11 pp vs. high school), and why healthcare and trades show the largest observed earnings differences.',
      pdfUrl: BRIEF1_PDF_URL,
      pdfLabel: 'Download Research Brief 1 PDF',
      citation: `Wilfred (2026). "Completing an Associate Degree vs. Some College in Massachusetts." Unpublished policy brief (Research Brief 1). https://wilfred1x.github.io/education-economics-research/`,
    },
    {
      id: 'brief-2',
      title: 'Cost of Living, RPP Adjustment, and Regional Wage Gaps Across 50 States + D.C.',
      badge: 'Research Brief 2 · Unpublished',
      summary:
        'Explores how state median household income rankings shift once adjusted for BEA 2024 Regional Price Parities, comparing high-cost states like Massachusetts against lower-cost peers.',
      abstract:
        'Unadjusted income rankings can overstate purchasing power differences across states. Applying BEA 2024 Regional Price Parities (U.S. = 100) to U.S. Census CPS ASEC real median household income (MEHOINUS{ST}A672N, constant 2025 C-CPI-U dollars via FRED) across 51 jurisdictions clarifies where purchasing power differs after adjusting for local price levels. Note: Working Paper v4.0 and Research Brief 1 PDFs linked above are regenerated with all v5.2 disclosures (CPS ASEC/FRED 2025 C-CPI-U $, unweighted Logit MLE, $1,000 real wage cutoff, HC3 vs. SDR reconciliation, 3-state BH-FDR, and Retrospective Analysis Specification wording).',
      pdfUrl: null,
      pdfLabel: '',
      citation: `Wilfred (2026). "Cost of Living, RPP Adjustment, and Regional Wage Gaps Across 50 States + D.C." Unpublished research brief. https://wilfred1x.github.io/education-economics-research/`,
    },
  ]

  const allChangelog = [...V5_CHANGELOG, ...v4.publications.changelog]

  return (
    <div className="space-y-8">
      <div className="space-y-2">
        <h1 className="text-[30px] sm:text-[36px] font-bold text-[#E6E9EF] leading-tight">
          Publications &amp; References
        </h1>
        <p className="text-[16px] text-[#A3B0C2] prose-measure">
          Download unpublished working papers and briefs, copy formatted citations, search the literature database, or review the public revision history.
        </p>
        <p className="text-[13px] text-[#A3B0C2]">
          <strong>Version clarity:</strong> Website / Platform <strong>v{PLATFORM_VERSION}</strong> hosts the unpublished Working Paper Manuscript <strong>v{MANUSCRIPT_VERSION}</strong>, corresponding to the v4.0 statistical release in <code>data/processed/v4/</code> and <code>web-react/src/data/platform_data_v4.json</code>. The superseded v1.0 manuscript remains archived at <code>paper/archive/manuscript_v1.0.md</code>.
        </p>
      </div>

      <section className="space-y-4">
        {publications.map((pub) => (
          <article key={pub.id} className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 sm:p-6 shadow-none space-y-4">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div className="space-y-1.5 max-w-3xl">
                <span className="inline-block text-[12px] font-medium px-2.5 py-0.5 rounded-md bg-[#252C38] text-[#A3B0C2] border border-[#2D3543]">
                  {pub.badge}
                </span>
                <h2 className="text-[20px] sm:text-[22px] font-bold text-[#E6E9EF] leading-snug">
                  {pub.title}
                </h2>
                <p className="text-[15px] text-[#C0CAD8] leading-relaxed">{pub.summary}</p>
              </div>
            </div>

            <div className="flex flex-wrap gap-2.5">
              {pub.pdfUrl ? (
                <a
                  href={pub.pdfUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-[#243B55] hover:bg-[#2F4B6C] text-[#E6E9EF] text-[14px] font-medium transition-colors"
                >
                  <FileText className="w-4 h-4" aria-hidden="true" />
                  {pub.pdfLabel}
                </a>
              ) : (
                <span className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-[#252C38] text-[#A3B0C2] text-[14px] font-medium">
                  HTML overview in National Atlas
                </span>
              )}
              <button
                type="button"
                onClick={() => handleCopyCitation(pub.id, pub.citation)}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg border border-[#3A4454] bg-[#1C222B] hover:bg-[#252C38] text-[#E6E9EF] text-[14px] font-medium transition-colors"
              >
                {copiedId === pub.id ? (
                  <>
                    <Check className="w-4 h-4 text-[#4FC3B9]" aria-hidden="true" />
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
              <p className="text-[14px] text-[#C0CAD8] leading-relaxed prose-measure">{pub.abstract}</p>
            </Collapsible>
          </article>
        ))}
      </section>

      <section className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 sm:p-6 shadow-none space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-[22px] font-bold text-[#E6E9EF]">Literature Database</h2>
            <p className="text-[14px] text-[#A3B0C2] tabular-nums">
              Showing {filteredRefs.length} of {allRefs.length} cited works.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <div className="relative">
              <Search className="w-4 h-4 text-[#8B98AB] absolute left-3 top-2.5" aria-hidden="true" />
              <input
                value={litSearch}
                onChange={(e) => setLitSearch(e.target.value)}
                placeholder="Search author or title..."
                aria-label="Search literature database"
                className="pl-9 pr-3 py-1.5 rounded-lg border border-[#3A4454] bg-[#252C38] text-[#E6E9EF] placeholder:text-[#8B98AB] text-[14px] w-52"
              />
            </div>
            <button
              type="button"
              onClick={exportBibtex}
              className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg bg-[#2DA89E] hover:bg-[#258f86] text-[#0E141B] font-semibold text-[13px] font-medium"
            >
              <Download className="w-4 h-4" aria-hidden="true" />
              Export BibTeX (.bib)
            </button>
          </div>
        </div>

        <Callout tone="amber" title="How This Study Differs from Quasi-Experimental & RCT Literature">
          This working paper uses <strong>cross-sectional U.S. Census ACS PUMS data</strong>, which lacks pre-college academic performance, institutional records, and prior earnings. By contrast, studies such as Minaya &amp; Scott-Clayton (2022), Minaya, Scott-Clayton &amp; Thomas (2026), Weiss et al. (2026), and Scott-Clayton et al. (2024) rely on longitudinal administrative wage panels or randomized controlled trials. Because identification designs, populations, and outcome windows differ fundamentally, point estimates across these studies should not be equated directly.
        </Callout>

        <div className="space-y-2.5 max-h-96 overflow-y-auto pr-1">
          {filteredRefs.map((r) => (
            <div key={r.id} className="rounded-lg border border-[#2D3543] p-3.5 flex items-start justify-between gap-3 text-[14px]">
              <div>
                <p className="font-semibold text-[#E6E9EF]">{r.title}</p>
                <p className="text-[#A3B0C2] text-[13px] mt-0.5">
                  {r.author} ({r.year})
                  {r.journal ? ` · ${r.journal}${r.volume ? ` ${r.volume}` : ''}${r.number ? `(${r.number})` : ''}${r.pages ? `, pp. ${r.pages}` : ''}` : ''}
                  {!r.journal && r.institution ? ` · ${r.institution}` : ''}
                  {r.doi ? ` · DOI: ${r.doi}` : ''}
                </p>
                {r.note && <p className="text-[12px] text-[#A3B0C2] mt-1">{r.note}</p>}
              </div>
              {r.url && (
                <a
                  href={r.url}
                  target="_blank"
                  rel="noreferrer"
                  className="text-[#4FC3B9] hover:underline inline-flex items-center gap-1 shrink-0 text-[13px] font-medium"
                >
                  Source
                  <ExternalLink className="w-3.5 h-3.5" aria-hidden="true" />
                </a>
              )}
            </div>
          ))}
        </div>
      </section>

      <section className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 sm:p-6 shadow-none space-y-4">
        <h2 className="text-[22px] font-bold text-[#E6E9EF]">Public Revision History</h2>
        <ol className="divide-y divide-[#252C38] text-[14px]">
          {allChangelog.map((c) => (
            <li key={c.version} className="py-3 flex flex-col sm:flex-row sm:items-baseline gap-1 sm:gap-4">
              <div className="shrink-0 w-36 tabular-nums">
                <strong className="text-[#E6E9EF]">v{c.version}</strong>{' '}
                <span className="text-[#A3B0C2] text-[13px]">({c.date})</span>
              </div>
              <p className="text-[#C0CAD8] leading-relaxed">{c.notes}</p>
            </li>
          ))}
        </ol>
      </section>
    </div>
  )
}
