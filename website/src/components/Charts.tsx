// Stage 5+6 chart kit: one axis, hairline grid, direct labels, teal ramp for series, amber for the exception.
// Same construction rules as LineChart.tsx (Stage 3), extended to several series, bands and bars.
import type { Point } from '../lib/series'
import { fmtNum } from '../lib/data'

export type Series = {
  label: string
  /** Segments are never joined (definition breaks). */
  segments: Point[][]
  tone?: 0 | 1 | 2 | 3 | 'exception' | 'muted'
  dashed?: boolean
  band?: { fy: string; lo: number; hi: number }[]
}

type Props = {
  series: Series[]
  xDomain: string[]
  title: string
  unit: string
  digits?: number
  height?: number
  zero?: boolean
  breakAt?: { fy: string; caption: string }
  note?: string
}

const W = 640
const M = { top: 22, right: 72, bottom: 28, left: 46 }
const short = (fy: string) => fy.slice(2)
const tone = (t: Series['tone']) => (t === undefined ? 's0' : typeof t === 'number' ? `s${t}` : t)

/** Several series of real data on one axis: values at the line ends, names in the legend below. */
export function MultiChart({ series, xDomain, title, unit, digits = 1, height = 260, zero = false, breakAt, note }: Props) {
  const vals = series.flatMap((s) => [...s.segments.flat().map((p) => p.v), ...(s.band ?? []).flatMap((b) => [b.lo, b.hi])])
  if (!vals.length) return <p className="chart-empty">{title}: not available.</p>
  let lo = Math.min(...vals)
  let hi = Math.max(...vals)
  if (zero) lo = Math.min(0, lo)
  const pad = (hi - lo) * 0.08 || 1
  if (!zero) lo = lo >= 0 ? Math.max(0, lo - pad) : lo - pad // never invent a negative axis for a non-negative measure
  hi += pad
  const x = (fy: string) => M.left + (xDomain.indexOf(fy) / Math.max(1, xDomain.length - 1)) * (W - M.left - M.right)
  const y = (v: number) => M.top + (1 - (v - lo) / (hi - lo)) * (height - M.top - M.bottom)
  const ticks = [0, 1, 2, 3].map((i) => lo + ((hi - lo) * i) / 3)
  // End labels: nudge apart so they never overlap.
  const ends = series
    .map((s, i) => {
      const seg = s.segments.filter((g) => g.length).at(-1)
      const p = seg?.at(-1)
      return p ? { i, p, y: y(p.v) } : null
    })
    .filter((e): e is NonNullable<typeof e> => e !== null)
    .sort((a, b) => a.y - b.y)
  for (let k = 1; k < ends.length; k++) if (ends[k].y - ends[k - 1].y < 15) ends[k].y = ends[k - 1].y + 15

  const summary = series
    .map((s) => {
      const f = s.segments.flat()
      return f.length ? `${s.label}: ${short(f[0].fy)} ${fmtNum(f[0].v, digits)} to ${short(f[f.length - 1].fy)} ${fmtNum(f[f.length - 1].v, digits)}` : `${s.label}: not available`
    })
    .join('; ')

  return (
    <figure className="mchart">
      <figcaption className="chart__label">
        {title} <span className="chart__unit">{unit}</span>
      </figcaption>
      <svg viewBox={`0 0 ${W} ${height}`} role="img" aria-label={`${title} (${unit}). ${summary}.`} className="chart__svg">
        {ticks.map((t) => (
          <g key={t}>
            <line className="chart__grid" x1={M.left} x2={W - M.right} y1={y(t)} y2={y(t)} />
            <text className="chart__axis" x={M.left - 6} y={y(t) + 4} textAnchor="end">
              {fmtNum(t, Math.abs(hi - lo) < 10 ? 1 : 0)}
            </text>
          </g>
        ))}
        {breakAt && xDomain.includes(breakAt.fy) && (
          <g className="chart__break">
            <line x1={x(breakAt.fy) - 6} x2={x(breakAt.fy) - 6} y1={M.top - 10} y2={height - M.bottom} />
            <text x={x(breakAt.fy) - 2} y={M.top - 4}>{breakAt.caption}</text>
          </g>
        )}
        {series.map((s, i) => (
          <g key={i} className={`mseries mseries--${tone(s.tone)}${s.dashed ? ' is-dashed' : ''}`}>
            {s.band && s.band.length > 1 && (
              <path
                className="mseries__band"
                d={`M${s.band.map((b) => `${x(b.fy)},${y(b.hi)}`).join('L')}L${[...s.band].reverse().map((b) => `${x(b.fy)},${y(b.lo)}`).join('L')}Z`}
              />
            )}
            {s.segments.map((seg, j) =>
              seg.length > 1 ? (
                <polyline key={j} className="mseries__line" points={seg.map((p) => `${x(p.fy)},${y(p.v)}`).join(' ')} />
              ) : seg.length === 1 ? (
                <circle key={j} className="mseries__dot" cx={x(seg[0].fy)} cy={y(seg[0].v)} r={3} />
              ) : null,
            )}
          </g>
        ))}
        {ends.map((e) => (
          <g key={e.i} className={`mseries mseries--${tone(series[e.i].tone)}`}>
            <circle className="mseries__dot" cx={x(e.p.fy)} cy={y(e.p.v)} r={3.5} />
            <text className="mseries__label" x={W - M.right + 10} y={e.y + 4}>
              {fmtNum(e.p.v, digits)}
            </text>
          </g>
        ))}
        <text className="chart__axis" x={x(xDomain[0])} y={height - 8}>{short(xDomain[0])}</text>
        <text className="chart__axis" x={x(xDomain[xDomain.length - 1])} y={height - 8} textAnchor="end">{short(xDomain[xDomain.length - 1])}</text>
      </svg>
      {series.length > 1 && (
        <ul className="mlegend">
          {series.map((s, i) => (
            <li key={i} className={`mseries mseries--${tone(s.tone)}${s.dashed ? ' is-dashed' : ''}`}>
              <span className="mlegend__swatch" aria-hidden="true" />
              {s.label}
            </li>
          ))}
        </ul>
      )}
      {note && <p className="chart__note">{note}</p>}
    </figure>
  )
}

/** Horizontal bars from zero; a null value is written out, never drawn as zero. */
export function HBars({ rows, unit, digits = 1, max, title, marks }: { rows: { label: string; v: number | null; tone?: 'exception' }[]; unit: string; digits?: number; max?: number; title: string; marks?: { v: number; label: string }[] }) {
  const top = max ?? Math.max(...rows.map((r) => r.v ?? 0), ...(marks ?? []).map((m) => m.v))
  return (
    <figure className="hbars">
      <figcaption className="chart__label">
        {title} <span className="chart__unit">{unit}</span>
      </figcaption>
      <table className="hbars__table">
        <tbody>
          {rows.map((r) => (
            <tr key={r.label}>
              <th scope="row">{r.label}</th>
              <td className="hbars__cell">
                {r.v === null ? (
                  <span className="hbars__na">not available</span>
                ) : (
                  <span className="hbars__track">
                    <span className={`hbars__bar${r.tone ? ' is-exception' : ''}`} style={{ ['--w' as string]: r.v / top }} />
                    {marks?.map((m) => <span key={m.label} className="hbars__mark" style={{ ['--w' as string]: m.v / top }} title={m.label} />)}
                  </span>
                )}
              </td>
              <td className="hbars__v num">{r.v === null ? '' : fmtNum(r.v, digits)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {marks && <p className="chart__note">{marks.map((m) => `Rule at ${fmtNum(m.v, 0)}: ${m.label}`).join('. ')}.</p>}
    </figure>
  )
}

/** Parts of a whole: one stacked bar per row, shares of the row's total. */
export function StackBars({ rows, keys, title }: { rows: { label: string; parts: (number | null)[] }[]; keys: string[]; title: string }) {
  return (
    <figure className="stack">
      <figcaption className="chart__label">{title}</figcaption>
      <ul className="stack__legend" aria-hidden="true">
        {keys.map((k, i) => (
          <li key={k}>
            <span className={`stack__swatch k${i}`} />
            {k}
          </li>
        ))}
      </ul>
      {rows.map((r) => {
        const total = r.parts.reduce<number>((a, v) => a + (v ?? 0), 0)
        const missing = r.parts.filter((v) => v === null).length
        return (
          <div key={r.label} className="stack__row">
            <span className="stack__name">{r.label}</span>
            {total > 0 ? (
              <span className="stack__bar" role="img" aria-label={`${r.label}: ${keys.map((k, i) => `${k} ${r.parts[i] === null ? 'not reported' : `${fmtNum((100 * (r.parts[i] as number)) / total, 0)}%`}`).join(', ')}`}>
                {r.parts.map((v, i) => (v && v > 0 ? <span key={i} className={`stack__part k${i}`} style={{ flexGrow: v }} title={`${keys[i]}: ${fmtNum((100 * v) / total, 0)}%`} /> : null))}
              </span>
            ) : (
              <span className="hbars__na">not available</span>
            )}
            <span className="stack__total num">{total > 0 ? `${fmtNum(total)} MT${missing ? `, ${missing} not reported` : ''}` : ''}</span>
          </div>
        )
      })}
    </figure>
  )
}
