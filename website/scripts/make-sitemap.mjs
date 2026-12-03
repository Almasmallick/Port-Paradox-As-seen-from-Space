// Writes dist/sitemap.xml and adds it to dist/robots.txt when SITE_URL is set (e.g. at deploy time).
// Without SITE_URL it does nothing: a sitemap needs the final absolute domain.
import { readFileSync, writeFileSync, appendFileSync } from 'node:fs'
const base = process.env.SITE_URL?.replace(/\/$/, '')
if (!base) process.exit(0)
const ports = JSON.parse(readFileSync(new URL('../src/data/generated/ports.json', import.meta.url), 'utf8'))
const paths = ['/', '/ports', '/compare', '/research', '/paradox', '/outlook', '/future', '/data',
  ...['cargo', 'operations', 'finance', 'mumbai', 'satellite', 'capacity', 'outlook'].map((s) => `/research/${s}`),
  ...ports.map((p) => `/ports/${p.code}`)]
const dist = new URL('../dist/', import.meta.url)
writeFileSync(new URL('sitemap.xml', dist), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${paths.map((p) => `  <url><loc>${base}${p}</loc></url>`).join('\n')}\n</urlset>\n`)
appendFileSync(new URL('robots.txt', dist), `Sitemap: ${base}/sitemap.xml\n`)
console.log(`sitemap.xml: ${paths.length} URLs for ${base}`)
