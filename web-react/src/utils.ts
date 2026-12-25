export function fmtInt(v: number | null | undefined): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '—'
  return Math.round(v).toLocaleString('en-US')
}

export function fmtUsd(v: number | null | undefined): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '—'
  const sign = v < 0 ? '-' : ''
  return `${sign}$${Math.round(Math.abs(v)).toLocaleString('en-US')}`
}

export function fmtNum(v: number | null | undefined, digits = 0): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '—'
  return v.toLocaleString('en-US', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  })
}

export function fmtPct(v: number | null | undefined, digits = 2, plus = false): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '—'
  const sign = plus && v > 0 ? '+' : ''
  return `${sign}${v.toFixed(digits)}%`
}

export function fmtPp(v: number | null | undefined, digits = 2, plus = false): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '—'
  const sign = plus && v > 0 ? '+' : ''
  return `${sign}${v.toFixed(digits)} percentage points`
}

export function fmtPercentile(q: number): string {
  const pct = Math.round(q * 100)
  if (pct === 50) return '50th percentile (median)'
  const suffix = pct % 10 === 1 && pct % 100 !== 11
    ? 'st'
    : pct % 10 === 2 && pct % 100 !== 12
      ? 'nd'
      : pct % 10 === 3 && pct % 100 !== 13
        ? 'rd'
        : 'th'
  return `${pct}${suffix} percentile`
}

export function fmtP(p: number | null | undefined): string {
  if (p === null || p === undefined || Number.isNaN(p)) return '—'
  if (p < 0.0001) return '<0.0001'
  return p.toFixed(4)
}

export function downloadCsv(filename: string, rows: Record<string, unknown>[]) {
  if (!rows.length) return
  const headers = Object.keys(rows[0])
  const escape = (val: unknown) => {
    if (val === null || val === undefined) return ''
    const s = String(val)
    if (s.includes(',') || s.includes('"') || s.includes('\n')) {
      return `"${s.replace(/"/g, '""')}"`
    }
    return s
  }
  const csv = [
    headers.join(','),
    ...rows.map((r) => headers.map((h) => escape(r[h])).join(',')),
  ].join('\n')
  downloadBlob(csv, filename, 'text/csv;charset=utf-8;')
}

export function downloadBlob(content: string, filename: string, mime: string) {
  const blob = new Blob([content], { type: mime })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

export async function copyToClipboard(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text)
    return true
  } catch {
    return false
  }
}
