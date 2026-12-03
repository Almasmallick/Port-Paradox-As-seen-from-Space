// `npm run map`: India outline for the port map, from the Survey of India boundary (via DataMeet).
// Reads   data/raw/boundary/india-soi.geojson   (local only; URL + sha256 below and in map.json)
// Writes  src/data/generated/india_map.json     (two pre-projected SVG paths + projection constants)
// Web Mercator, so the regional inset is the same geometry at a larger scale, not a separate drawing.
import { createHash } from 'node:crypto'
import { readFileSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const root = fileURLToPath(new URL('../../', import.meta.url))
const SRC = 'data/raw/boundary/india-soi.geojson'
const SOURCE = {
  name: 'India national boundary (Survey of India / Census of India 2011 districts, dissolved)',
  publisher: 'DataMeet community, datameet/maps, Country/india-soi.geojson',
  url: 'https://github.com/datameet/maps/blob/master/Country/india-soi.geojson',
  official_boundary_reference: 'https://surveyofindia.gov.in/pages/outline-maps-of-india',
  licence: 'CC BY-SA 2.5 / ODbL (as stated in datameet/maps Country/README.md)',
  accessed: '2026-12-01',
}
const LAND = 'data/raw/boundary/ne_10m_land.geojson'
const LAND_SOURCE = { name: 'Natural Earth 1:10m land polygons (context only, no borders)', url: 'https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-land/', licence: 'Public domain (Natural Earth)', file: LAND, accessed: '2026-12-01' }
const buf = readFileSync(root + SRC)
const sha256 = createHash('sha256').update(buf).digest('hex')
const geo = JSON.parse(buf.toString('utf8'))

// Projection: Web Mercator scaled so 1 degree of longitude = K units.
const LON0 = 68, LAT_TOP = 37.5, K = 1000 / (97.5 - LON0)
const merc = (lat) => Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360)) * (180 / Math.PI)
const project = ([lon, lat]) => [(lon - LON0) * K, (merc(LAT_TOP) - merc(lat)) * K]

// Douglas-Peucker, iterative, on projected points.
function simplify(pts, eps) {
  if (pts.length < 4) return pts
  const keep = new Uint8Array(pts.length)
  keep[0] = keep[pts.length - 1] = 1
  const stack = [[0, pts.length - 1]]
  while (stack.length) {
    const [a, b] = stack.pop()
    const [ax, ay] = pts[a], [bx, by] = pts[b]
    const dx = bx - ax, dy = by - ay, len = Math.hypot(dx, dy)
    let max = 0, idx = -1
    for (let i = a + 1; i < b; i++) {
      // closed ring: start == end, so measure distance to that point instead of to a line
      const d = len === 0 ? Math.hypot(pts[i][0] - ax, pts[i][1] - ay) : Math.abs(dy * pts[i][0] - dx * pts[i][1] + bx * ay - by * ax) / len
      if (d > max) { max = d; idx = i }
    }
    if (max > eps) { keep[idx] = 1; stack.push([a, idx], [idx, b]) }
  }
  return pts.filter((_, i) => keep[i])
}
const area = (r) => Math.abs(r.reduce((s, [x, y], i) => { const [x2, y2] = r[(i + 1) % r.length]; return s + x * y2 - x2 * y }, 0)) / 2

// Sutherland-Hodgman clip of a lon/lat ring to the map window (only the context land needs it).
const WIN = { w: 63, e: 102, s: 3, n: 41 }
function clip(ring) {
  const edges = [[(p) => p[0] >= WIN.w, (a, b) => cut(a, b, 0, WIN.w)], [(p) => p[0] <= WIN.e, (a, b) => cut(a, b, 0, WIN.e)],
    [(p) => p[1] >= WIN.s, (a, b) => cut(a, b, 1, WIN.s)], [(p) => p[1] <= WIN.n, (a, b) => cut(a, b, 1, WIN.n)]]
  function cut(a, b, axis, v) { const t = (v - a[axis]) / (b[axis] - a[axis]); return [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])] }
  let out = ring
  for (const [inside, inter] of edges) {
    const inp = out; out = []
    for (let i = 0; i < inp.length; i++) {
      const cur = inp[i], prev = inp[(i + inp.length - 1) % inp.length]
      if (inside(cur)) { if (!inside(prev)) out.push(inter(prev, cur)); out.push(cur) } else if (inside(prev)) out.push(inter(prev, cur))
    }
    if (!out.length) return out
  }
  return out
}

function path(eps, minArea, g = geo, window = false) {
  let d = '', rings = 0, pts = 0
  for (const poly of g.features.flatMap((f) => (f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates))) {
    for (const ring of poly) {
      const r = window ? clip(ring) : ring
      if (r.length < 4) continue
      const p = r.map(project)
      if (area(p) < minArea) continue // drops specks below the drawing's resolution, never a named island group as a whole
      const s = simplify(p, eps)
      if (s.length < 4) continue
      d += 'M' + s.map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join('L') + 'Z'
      rings++
      pts += s.length
    }
  }
  return { d, rings, pts }
}

const overview = path(0.5, 0.02)
const detail = path(0.06, 0.0005)
const landBuf = readFileSync(root + LAND)
const land = JSON.parse(landBuf.toString('utf8'))
const landOverview = path(0.5, 0.02, land, true)
const landDetail = path(0.06, 0.0005, land, true)
const [, H] = project([LON0, 6.5])
const out = {
  source: { ...SOURCE, file: SRC, sha256 },
  context_source: { ...LAND_SOURCE, sha256: createHash('sha256').update(landBuf).digest('hex') },
  projection: { type: 'web-mercator', lon0: LON0, lat_top: LAT_TOP, k: K },
  viewBox: [0, 0, 1000, Math.ceil(H)],
  overview: overview.d,
  detail: detail.d,
  land_overview: landOverview.d,
  land_detail: landDetail.d,
}
writeFileSync(fileURLToPath(new URL('../src/data/generated/india_map.json', import.meta.url)), JSON.stringify(out))
console.log(`india_map.json: overview ${overview.rings} rings/${overview.pts} pts, detail ${detail.rings} rings/${detail.pts} pts, ${(JSON.stringify(out).length / 1024).toFixed(0)} KB`)
