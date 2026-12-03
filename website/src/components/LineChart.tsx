import type { Point } from '../lib/series'
import { fmtNum } from '../lib/data'

type Props = {
  /** One or more segments of the same series; segments are never joined (definition breaks). */
  segments: Point[][]
  /** Every FY on the x axis, so a break leaves a visible gap. */
  xDomain: string[]
  label: string
  unit: string
  tone?: 'data' | 'exception'
  digits?: number
  height?: number
  /** Marked as a vertical rule with this caption (e.g. a definition change). */
  breakAt?: { fy: string; caption: string }
}

const W = 560
const M = { top: 18, right: 64, bottom: 26, left: 8 }

const short = (fy: string) => fy.slice(2) // FY2010-11 -> 2010-11

/** Inline SVG line chart for one series of real panel data (Hallmark data-viz: one axis, hairline grid, labelled ends). */
export default function LineChart({ segments, xDomain, label, unit, tone = 'data', digits = 1, height = 150, breakAt }: Props) {
  const pts = segments.flat()
  const lo = Math.min(...pts.map((p) => p.v))
  const hi = Math.max(...pts.map((p) => p.v))
  const pad = (hi - lo) * 0.12 || 1
  const [y0, y1] = [lo - pad, hi + pad]
  const x = (fy: string) => M.left + (xDomain.indexOf(fy) / Math.max(1, xDomain.length - 1)) * (W - M.left - M.right)
  const y = (v: number) => M.top + (1 - (v - y0) / (y1 - y0)) * (height - M.top - M.bottom)
  const grid = [y0 + pad, (y0 + y1) / 2, y1 - pad]

  const summary = segments
    .map((s) => `${short(s[0].fy)} ${fmtNum(s[0].v, digits)} to ${short(s[s.length - 1].fy)} ${fmtNum(s[s.length - 1].v, digits)}`)
    .join('; then ')

  return (
    <figure className={`chart chart--${tone}`}>
      <figcaption className="chart__label">
        {label} <span className="chart__unit">{unit}</span>
      </figcaption>
      <svg viewBox={`0 0 ${W} ${height}`} role="img" aria-label={`Line chart, ${label} (${unit}): ${summary}.`} className="chart__svg">
        {grid.map((g) => (
          <line key={g} className="chart__grid" x1={M.left} x2={W - M.right} y1={y(g)} y2={y(g)} />
        ))}
        {breakAt && (
          <g className="chart__break">
            <line x1={x(breakAt.fy) - 6} x2={x(breakAt.fy) - 6} y1={M.top - 8} y2={height - M.bottom} />
            <text x={x(breakAt.fy) - 2} y={M.top - 2}>{breakAt.caption}</text>
          </g>
        )}
        {segments.map((s, i) => (
          <g key={i}>
            <polyline className="chart__line" points={s.map((p) => `${x(p.fy)},${y(p.v)}`).join(' ')} />
            {[s[0], s[s.length - 1]].map((p, j) => {
              // Labels beside a break move away from it, so two ends never collide.
              const pos = j === 0 ? (i > 0 ? { dx: 0, dy: 20, a: 'start' } : { dx: 0, dy: -9, a: 'middle' }) : i < segments.length - 1 ? { dx: -14, dy: -9, a: 'end' } : { dx: 8, dy: 4, a: 'start' }
              return (
                <g key={j}>
                  <circle className="chart__dot" cx={x(p.fy)} cy={y(p.v)} r={3.5} />
                  <text className="chart__value" x={x(p.fy) + pos.dx} y={y(p.v) + pos.dy} textAnchor={pos.a as 'start' | 'middle' | 'end'}>
                    {fmtNum(p.v, digits)}
                  </text>
                </g>
              )
            })}
          </g>
        ))}
        <text className="chart__axis" x={x(xDomain[0])} y={height - 6}>{short(xDomain[0])}</text>
        <text className="chart__axis" x={x(xDomain[xDomain.length - 1])} y={height - 6} textAnchor="end">{short(xDomain[xDomain.length - 1])}</text>
      </svg>
    </figure>
  )
}
