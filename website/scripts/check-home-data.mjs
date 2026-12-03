// Checks every number the homepage shows against the verified report claims.
//   npm run check:home   (node --experimental-strip-types, Node >= 22.6)
// 1. Every claim id referenced in src/ (claim('X') / fmt('X')) exists and is not null.
// 2. Series the homepage derives from panel.json reproduce the claimed endpoints.
import { readFileSync, readdirSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { majorShare, series, sum12OperatingRatio, trtPeriods, avg2 } from '../src/lib/series.ts'

const site = fileURLToPath(new URL('..', import.meta.url))
const gen = (f) => readFileSync(join(site, 'src/data/generated', f), 'utf8')
const claims = JSON.parse(gen('claims.json').replace(/\bNaN\b/g, 'null'))
const panel = JSON.parse(gen('panel.json'))
const errors = []

function* walk(dir) {
  for (const n of readdirSync(dir)) {
    const p = join(dir, n)
    if (statSync(p).isDirectory()) yield* walk(p)
    else if (/\.(tsx?|jsx?)$/.test(n)) yield p
  }
}
const used = new Set()
for (const f of walk(join(site, 'src'))) for (const m of readFileSync(f, 'utf8').matchAll(/\b(?:(?:claim|fmt|Num)\(\s*|id:\s*)'([^']+)'|\bid="([A-F][0-9]?-[A-Za-z0-9]+)"/g)) used.add(m[1] ?? m[2])
for (const id of used) {
  if (!claims[id]) errors.push(`${id}: used in src/ but missing from claims.json`)
  else if (claims[id].value === null) errors.push(`${id}: value is null`)
}

const at = (s, fy) => s.find((p) => p.fy === fy)?.v
function same(id, got, tol) {
  const want = claims[id]?.value
  if (got === undefined || got === null || Math.abs(got - want) > tol) errors.push(`${id}: derived ${got} vs claim ${want}`)
}
const cargo = series(panel, 'ALL', 'cargo_handled')
same('A1-1', at(cargo, 'FY2010-11'), 0.05)
same('A1-2', at(cargo, 'FY2024-25'), 0.05)
const share = majorShare(panel)
same('A1-6', at(share, 'FY2010-11'), 0.05)
same('A1-7', at(share, 'FY2024-25'), 0.05)
const or = sum12OperatingRatio(panel)
same('B-9', avg2(or, 'FY2010-11', 'FY2011-12'), 0.05)
same('B-10', avg2(or, 'FY2023-24', 'FY2024-25'), 0.05)
const [oldDef, newDef] = trtPeriods(panel)
same('A2-1', at(oldDef, 'FY2010-11'), 0.05)
same('A2-2', at(oldDef, 'FY2018-19'), 0.05)
same('A2-4', at(newDef, 'FY2019-20'), 0.05)
same('A2-5', at(newDef, 'FY2024-25'), 0.05)
if (oldDef.some((p) => p.fy >= 'FY2019-20') || newDef.some((p) => p.fy < 'FY2019-20')) errors.push('TRT periods overlap the definition break')

// Exhibit E: summed PortWatch geographies must reproduce the claimed system growth rates.
const pw = JSON.parse(gen('portwatch.json'))
const pwYears = [...new Set(pw.map((r) => r.fy))].sort()
const pwSum = (k, fy) => pw.filter((r) => r.fy === fy).reduce((a, r) => a + r[k], 0)
const pwCagr = (k) => 100 * ((pwSum(k, pwYears.at(-1)) / pwSum(k, pwYears[0])) ** (1 / (pwYears.length - 1)) - 1)
if (pw.some((r) => r.official_mt === null || r.portwatch_mt === null)) errors.push('portwatch.json has a null in a summed column')
same('D-1', pwCagr('official_mt'), 0.01)
same('D-2', pwCagr('portwatch_mt'), 0.01)

if (errors.length) {
  console.error('check-home-data: FAIL\n  ' + errors.join('\n  '))
  process.exit(1)
}
console.log(`check-home-data: OK (${used.size} claim ids used, 12 derived values match)`)
