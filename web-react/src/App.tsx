import { lazy, Suspense, useEffect, useState } from 'react'
import { Menu, X } from 'lucide-react'
import { REPO_URL, ROUTES, type RouteId } from './constants'

const OverviewPage = lazy(() => import('./pages/OverviewPage').then((m) => ({ default: m.OverviewPage })))
const FindingsPage = lazy(() => import('./pages/FindingsPage').then((m) => ({ default: m.FindingsPage })))
const ExplorerPage = lazy(() => import('./pages/ExplorerPage').then((m) => ({ default: m.ExplorerPage })))
const MethodologyPage = lazy(() => import('./pages/MethodologyPage').then((m) => ({ default: m.MethodologyPage })))
const PublicationsPage = lazy(() => import('./pages/PublicationsPage').then((m) => ({ default: m.PublicationsPage })))
const AboutPage = lazy(() => import('./pages/AboutPage').then((m) => ({ default: m.AboutPage })))

function parseHash(): RouteId {
  const raw = window.location.hash.replace(/^#\/?/, '').split('?')[0].toLowerCase()
  const match = ROUTES.find((r) => r.id === raw)
  return match ? match.id : 'overview'
}

export default function App() {
  const [route, setRoute] = useState<RouteId>(() => parseHash())
  const [subTarget, setSubTarget] = useState<string | undefined>(undefined)
  const [menuOpen, setMenuOpen] = useState(false)

  useEffect(() => {
    const onHashChange = () => {
      setRoute(parseHash())
      setMenuOpen(false)
      window.scrollTo({ top: 0, behavior: 'auto' })
    }
    window.addEventListener('hashchange', onHashChange)
    return () => window.removeEventListener('hashchange', onHashChange)
  }, [])

  const navigate = (next: RouteId, sub?: string) => {
    setSubTarget(sub)
    setRoute(next)
    setMenuOpen(false)
    if (window.location.hash !== `#${next}`) {
      window.location.hash = `#${next}`
    }
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  return (
    <div className="min-h-screen flex flex-col bg-[#14181F] text-[#E6E9EF]">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:rounded-lg focus:bg-[#243B55] focus:px-4 focus:py-2 focus:text-[#E6E9EF] focus:text-sm"
      >
        Skip to main content
      </a>

      <header className="sticky top-0 z-40 bg-[#181D26]/95 backdrop-blur border-b border-[#2D3543]">
        <div className="max-w-7xl mx-auto px-3 sm:px-6 h-16 sm:h-[72px] flex items-center justify-between gap-2 sm:gap-4 min-w-0">
          <button
            type="button"
            onClick={() => navigate('overview')}
            className="text-left focus:outline-none focus-visible:ring-2 focus-visible:ring-[#2DA89E] rounded-md px-1 -ml-1 min-w-0"
          >
            <span className="block font-serif-academic text-[16px] min-[360px]:text-[18px] sm:text-[20px] font-bold text-[#E6E9EF] leading-tight">
              Education Economics Research
            </span>
            <span className="block text-[12px] min-[360px]:text-[13px] text-[#A3B0C2] italic leading-tight">
              Independent research by Wilfred Assolloh
            </span>
          </button>

          <nav className="hidden lg:flex items-center gap-1" aria-label="Primary navigation">
            {ROUTES.map((item) => {
              const active = route === item.id
              return (
                <a
                  key={item.id}
                  href={`#${item.id}`}
                  onClick={(e) => {
                    e.preventDefault()
                    navigate(item.id)
                  }}
                  aria-current={active ? 'page' : undefined}
                  className={`px-3.5 py-2 rounded-lg text-[14.5px] font-medium transition-colors ${
                    active
                      ? 'bg-[#243B55] text-[#E6E9EF]'
                      : 'text-[#A3B0C2] hover:text-[#E6E9EF] hover:bg-[#252C38]'
                  }`}
                >
                  {item.label}
                </a>
              )
            })}
          </nav>

          <button
            type="button"
            onClick={() => setMenuOpen((o) => !o)}
            aria-expanded={menuOpen}
            aria-controls="mobile-nav"
            aria-label={menuOpen ? 'Close navigation menu' : 'Open navigation menu'}
            className="lg:hidden shrink-0 inline-flex items-center justify-center p-2 rounded-lg border border-[#2D3543] text-[#E6E9EF] hover:bg-[#252C38]"
          >
            {menuOpen ? <X className="w-5 h-5" aria-hidden="true" /> : <Menu className="w-5 h-5" aria-hidden="true" />}
          </button>
        </div>

        {menuOpen && (
          <nav
            id="mobile-nav"
            aria-label="Mobile navigation"
            className="lg:hidden border-t border-[#2D3543] bg-[#1C222B] px-3 sm:px-4 py-3 space-y-1 shadow-md max-w-full overflow-x-hidden"
          >
            {ROUTES.map((item) => {
              const active = route === item.id
              return (
                <a
                  key={item.id}
                  href={`#${item.id}`}
                  onClick={(e) => {
                    e.preventDefault()
                    navigate(item.id)
                  }}
                  aria-current={active ? 'page' : undefined}
                  className={`block w-full max-w-full px-3.5 py-2.5 rounded-lg text-[15px] font-medium transition-colors ${
                    active
                      ? 'bg-[#243B55] text-[#E6E9EF]'
                      : 'text-[#D4DBE6] hover:bg-[#252C38]'
                  }`}
                >
                  <span className="block break-words">{item.label}</span>
                  <span className={`block text-[12px] font-normal break-words ${active ? 'text-slate-200' : 'text-[#A3B0C2]'}`}>
                    {item.description}
                  </span>
                </a>
              )
            })}
          </nav>
        )}
      </header>

      <main id="main-content" className="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 py-8 sm:py-10 min-w-0">
        <Suspense
          fallback={
            <p className="text-[15px] text-[#A3B0C2]" role="status">
              Loading…
            </p>
          }
        >
          {route === 'overview' && <OverviewPage onNavigate={navigate} />}
          {route === 'findings' && <FindingsPage initialSub={subTarget} />}
          {route === 'explorer' && <ExplorerPage initialSub={subTarget} />}
          {route === 'methodology' && <MethodologyPage />}
          {route === 'publications' && <PublicationsPage />}
          {route === 'about' && <AboutPage />}
        </Suspense>
      </main>

      <footer className="border-t border-[#2D3543] bg-[#1C222B] mt-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6 flex flex-wrap items-center justify-between gap-3 text-[13px] text-[#A3B0C2]">
          <p>
            © 2026 Wilfred Assolloh · Bunker Hill Community College · Unpublished working paper · 2024 ACS 1-Year PUMS (80 SDR replicates) &amp; BEA 2024 RPP
          </p>
          <a
            href={REPO_URL}
            target="_blank"
            rel="noreferrer"
            className="text-[#4FC3B9] hover:underline font-medium"
          >
            GitHub: Wilfred1x/education-economics-research
          </a>
        </div>
      </footer>
    </div>
  )
}
