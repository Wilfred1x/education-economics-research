import { useMemo, useState } from 'react'
import { Check, Copy, Download, ExternalLink, FileText, Search } from 'lucide-react'
import platformData from '../data/platform_data.json'
import v4 from '../data/platform_data_v4.json'
import literatureV51 from '../data/literature_v51.json'
import {
  APPENDIX_DRIVE_URL,
  APPENDIX_PDF_PATH,
  BRIEF_DRIVE_URL,
  BRIEF_PDF_PATH,
  PAPER_DRIVE_URL,
  PAPER_PDF_PATH,
  REPO_URL,
  V5_CHANGELOG,
} from '../constants'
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
      id: 'brief',
      title: 'Executive Research Brief',
      pages: '2 pages',
      summary:
        'Two-page overview of the research question, 2024 Massachusetts sample, and principal earnings and employment associations for readers who need the main results quickly.',
      pdfPath: BRIEF_PDF_PATH,
      pdfFilename: 'executive_research_brief.pdf',
      driveUrl: BRIEF_DRIVE_URL,
      citation:
        'Assolloh, Wilfred (2026). "The Economic Value of Completing an Associate Degree: Executive Research Brief." Bunker Hill Community College. Unpublished. https://wilfred1x.github.io/education-economics-research/',
    },
    {
      id: 'paper',
      title: 'Main Working Paper',
      pages: '10 pages',
      summary:
        'Full manuscript reporting the primary +9.94% adjusted earnings association (95% CI [+5.35%, +14.74%]), employment results, robustness evidence, and limitations. All estimates are observational conditional associations.',
      pdfPath: PAPER_PDF_PATH,
      pdfFilename: 'main_working_paper.pdf',
      driveUrl: PAPER_DRIVE_URL,
      citation:
        'Assolloh, Wilfred (2026). "The Economic Value of Completing an Associate Degree." Bunker Hill Community College. Unpublished working paper. https://wilfred1x.github.io/education-economics-research/',
    },
    {
      id: 'appendix',
      title: 'Technical Appendix',
      pages: '11 pages',
      summary:
        'Complete coefficient tables, robustness matrix, subgroup results, New England comparisons, and reproducibility notes that accompany the working paper.',
      pdfPath: APPENDIX_PDF_PATH,
      pdfFilename: 'technical_appendix.pdf',
      driveUrl: APPENDIX_DRIVE_URL,
      citation:
        'Assolloh, Wilfred (2026). "The Economic Value of Completing an Associate Degree: Technical and Statistical Appendix." Bunker Hill Community College. Unpublished. https://wilfred1x.github.io/education-economics-research/',
    },
  ]

  const allChangelog = [...V5_CHANGELOG, ...v4.publications.changelog]

  return (
    <div className="space-y-8">
      <div className="space-y-2">
        <h1 className="text-[30px] sm:text-[36px] font-bold text-[#E6E9EF] leading-tight">
          Publications
        </h1>
        <p className="text-[16px] text-[#A3B0C2] prose-measure">
          Download the current executive research brief, main working paper, and technical appendix. Previous publications remain archived in the GitHub repository under <code>paper/archive/</code>.
        </p>
      </div>

      <section className="space-y-4">
        {publications.map((pub) => (
          <article key={pub.id} className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-5 sm:p-6 space-y-4">
            <div className="space-y-1.5 max-w-3xl">
              <p className="text-[13px] font-medium text-[#A3B0C2]">{pub.pages}</p>
              <h2 className="text-[22px] font-bold text-[#E6E9EF] leading-snug">
                {pub.title}
              </h2>
              <p className="text-[15px] text-[#C0CAD8] leading-relaxed">{pub.summary}</p>
            </div>

            <div className="flex flex-wrap gap-2.5">
              <a
                href={pub.pdfPath}
                download={pub.pdfFilename}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-[#243B55] hover:bg-[#2F4B6C] text-[#E6E9EF] text-[14px] font-medium transition-colors"
              >
                <FileText className="w-4 h-4" aria-hidden="true" />
                Download PDF
              </a>
              <a
                href={pub.driveUrl}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg border border-[#3A4454] bg-[#1C222B] hover:bg-[#252C38] text-[#E6E9EF] text-[14px] font-medium transition-colors"
              >
                Open on Google Drive
                <ExternalLink className="w-4 h-4" aria-hidden="true" />
              </a>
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
          </article>
        ))}
      </section>

      <Collapsible title="Literature database" subtitle={`Search ${allRefs.length} cited works and export BibTeX.`}>
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <p className="text-[14px] text-[#A3B0C2] tabular-nums">
              Showing {filteredRefs.length} of {allRefs.length} cited works.
            </p>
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
                className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg bg-[#2DA89E] hover:bg-[#258f86] text-[#0E141B] font-semibold text-[13px]"
              >
                <Download className="w-4 h-4" aria-hidden="true" />
                Export BibTeX (.bib)
              </button>
            </div>
          </div>

          <Callout tone="amber" title="How this study differs from quasi-experimental and RCT literature">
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
        </div>
      </Collapsible>

      <Collapsible title="Revision history" subtitle="Public notes on earlier platform and manuscript releases.">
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
        <p className="text-[13px] text-[#A3B0C2] mt-3">
          Archived files: <a href={`${REPO_URL}/tree/main/paper/archive`} target="_blank" rel="noreferrer" className="text-[#4FC3B9] hover:underline">paper/archive/</a>
        </p>
      </Collapsible>
    </div>
  )
}
