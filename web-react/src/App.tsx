import { useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend, CartesianGrid } from 'recharts'
import researchData from './data/research_data.json'

type Tab = 'overview' | 'models' | 'regions' | 'institutions'

export default function App() {
  const [tab, setTab] = useState<Tab>('overview')

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="bg-[#0f294a] text-white border-b-4 border-[#0f766e]">
        <div className="max-w-6xl mx-auto px-6 py-6">
          <p className="text-xs uppercase tracking-widest text-teal-300 font-semibold">
            Applied Economics Research Platform · $0 Static Build
          </p>
          <h1 className="text-2xl md:text-3xl font-bold mt-1">
            Educational Attainment, Earnings, and Economic Mobility in Massachusetts
          </h1>
          <p className="text-sm text-slate-300 mt-1">
            ACS 1-Year PUMS (2019, 2021–2024; N = 364,507) · BLS CPS · IPEDS/College Scorecard · MA EOLWD QCEW
          </p>
        </div>
      </header>

      <nav className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-6 flex gap-2 overflow-x-auto py-2">
          {([
            ['overview', 'MA vs. U.S. (2024)'],
            ['models', 'Econometric Models'],
            ['regions', 'Regions & PUMAs'],
            ['institutions', 'NCES Scorecard'],
          ] as [Tab, string][]).map(([id, label]) => (
            <button
              key={id}
              onClick={() => setTab(id)}
              className={`px-4 py-2 rounded-md text-sm font-medium whitespace-nowrap ${
                tab === id ? 'bg-[#0f294a] text-white' : 'text-slate-600 hover:bg-slate-100'
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      </nav>

      <main className="max-w-6xl mx-auto px-6 py-8 space-y-6">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            ['48.3%', 'MA Adults 25+ with BA+'],
            ['$69,037', 'AA FTFY Median (2024)'],
            ['+17.69%', 'M3 Conditional AA vs. HS'],
            ['2.9×', 'Top vs. Bottom PUMA Gap'],
          ].map(([val, lbl]) => (
            <div key={lbl} className="bg-white rounded-lg border border-slate-200 p-4 text-center">
              <div className="text-2xl font-bold text-[#0f294a]">{val}</div>
              <div className="text-xs text-slate-500 uppercase tracking-wide mt-1">{lbl}</div>
            </div>
          ))}
        </div>

        {tab === 'overview' && (
          <section className="bg-white rounded-lg border border-slate-200 p-6">
            <h2 className="text-lg font-bold text-[#0f294a] mb-4">2024 FTFY Median Annual Earnings: Massachusetts vs. U.S. BLS</h2>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={researchData.ma_vs_us}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="edu_tier" tick={{ fontSize: 11 }} />
                  <YAxis tickFormatter={(v) => `$${Math.round(v / 1000)}k`} />
                  <Tooltip formatter={(v: number) => `$${v.toLocaleString()}`} />
                  <Legend />
                  <Bar dataKey="ftfy_median" name="MA FTFY Median (ACS 2024)" fill="#0f294a" />
                  <Bar dataKey="us_bls_annualized_2024" name="U.S. Annualized (BLS 2024)" fill="#0f766e" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </section>
        )}

        {tab === 'models' && (
          <section className="bg-white rounded-lg border border-slate-200 p-6 overflow-x-auto">
            <h2 className="text-lg font-bold text-[#0f294a] mb-4">Econometric Model Comparison (WLS + HC3 Robust SEs)</h2>
            <table className="w-full text-sm text-left">
              <thead className="bg-[#0f294a] text-white">
                <tr>
                  <th className="p-2">ID</th>
                  <th className="p-2">Specification</th>
                  <th className="p-2 text-right">N</th>
                  <th className="p-2 text-right">R²</th>
                  <th className="p-2 text-right">AIC</th>
                  <th className="p-2 text-right">RMSE</th>
                </tr>
              </thead>
              <tbody>
                {researchData.models.map((m) => (
                  <tr key={m.id} className="border-b border-slate-200">
                    <td className="p-2 font-bold">{m.id}</td>
                    <td className="p-2">{m.label}</td>
                    <td className="p-2 text-right">{m.n_obs.toLocaleString()}</td>
                    <td className="p-2 text-right">{m.r2.toFixed(4)}</td>
                    <td className="p-2 text-right">{m.aic.toLocaleString()}</td>
                    <td className="p-2 text-right">{m.rmse.toFixed(4)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
        )}

        {tab === 'regions' && (
          <section className="bg-white rounded-lg border border-slate-200 p-6">
            <h2 className="text-lg font-bold text-[#0f294a] mb-4">Massachusetts Regions — Median Prime-Age Earnings (2024)</h2>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={researchData.regions} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis type="number" tickFormatter={(v) => `$${Math.round(v / 1000)}k`} />
                  <YAxis type="category" dataKey="ma_region" width={190} tick={{ fontSize: 11 }} />
                  <Tooltip formatter={(v: number) => `$${v.toLocaleString()}`} />
                  <Bar dataKey="median_earnings" name="Median Earnings (2024 USD)" fill="#0f766e" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </section>
        )}

        {tab === 'institutions' && (
          <section className="bg-white rounded-lg border border-slate-200 p-6 overflow-x-auto">
            <h2 className="text-lg font-bold text-[#0f294a] mb-4">Massachusetts Postsecondary Sectors (U.S. Dept. of Ed. College Scorecard)</h2>
            <table className="w-full text-sm text-left">
              <thead className="bg-[#0f294a] text-white">
                <tr>
                  <th className="p-2">Sector</th>
                  <th className="p-2 text-right">n</th>
                  <th className="p-2 text-right">10-Yr Median Earnings</th>
                  <th className="p-2 text-right">150% Completion</th>
                  <th className="p-2 text-right">Pell Share</th>
                </tr>
              </thead>
              <tbody>
                {researchData.scorecard_sectors.map((s) => (
                  <tr key={s.sector_group} className="border-b border-slate-200">
                    <td className="p-2 font-medium">{s.sector_group}</td>
                    <td className="p-2 text-right">{s.n_institutions}</td>
                    <td className="p-2 text-right">${s.median_of_10yr_earnings.toLocaleString()}</td>
                    <td className="p-2 text-right">{s.median_completion_pct !== null ? `${s.median_completion_pct}%` : '—'}</td>
                    <td className="p-2 text-right">{s.median_pell_pct !== null ? `${s.median_pell_pct}%` : '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
        )}

        <footer className="text-xs text-slate-500 border-t border-slate-200 pt-4">
          Observational associations only — not causal estimates. Built from SHA-256 verified public U.S. Census, BLS, NCES/College Scorecard, and MA EOLWD QCEW datasets.
        </footer>
      </main>
    </div>
  )
}
