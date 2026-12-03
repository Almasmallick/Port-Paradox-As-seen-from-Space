// Public-release guard. Runs before and after every build (see package.json).
//   node scripts/check-public.mjs          -> checks public/ and src/data/generated/
//   node scripts/check-public.mjs dist     -> also checks the built output
// Fails the build if anything restricted or unapproved would be served.
import { createHash } from 'node:crypto'
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs'
import { join, relative, extname } from 'node:path'
import { fileURLToPath } from 'node:url'

const site = fileURLToPath(new URL('..', import.meta.url))
const errors = []

// Never served, whatever the approval list says.
const FORBIDDEN_NAME = /(raw_data|_RAW|grok|PROJECT_STATE|CLAUDE\.md|NEXT_SESSION|daily_port|portwatch_daily|portwatch_web|_links|\.ipynb$|\.env)/i
// Document/data formats that may only be served when approved in release/approved-downloads.json.
const NEEDS_APPROVAL = new Set(['.pdf', '.pptx', '.ppt', '.docx', '.doc', '.xlsx', '.xls', '.csv', '.zip', '.json'])
const MAX_GENERATED_BYTES = 2_000_000 // bulk daily PortWatch data would blow past this

const approved = JSON.parse(readFileSync(join(site, 'release', 'approved-downloads.json'), 'utf8'))
const approvedByPath = new Map(approved.map((a) => [a.path, a]))

function* walk(dir) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name)
    if (statSync(p).isDirectory()) yield* walk(p)
    else yield p
  }
}

function checkServed(root, label) {
  if (!existsSync(root)) return
  for (const file of walk(root)) {
    const rel = relative(root, file).replaceAll('\\', '/')
    if (rel.endsWith('.gitkeep')) continue
    if (FORBIDDEN_NAME.test(rel)) errors.push(`${label}/${rel}: forbidden file name`)
    // Vite emits hashed JS/CSS under assets/; documents must sit in downloads/ and be approved.
    if (NEEDS_APPROVAL.has(extname(rel).toLowerCase()) && !rel.startsWith('assets/')) {
      const entry = approvedByPath.get(rel)
      if (!entry) errors.push(`${label}/${rel}: not in release/approved-downloads.json`)
      else {
        const sum = createHash('sha256').update(readFileSync(file)).digest('hex')
        if (sum !== entry.sha256) errors.push(`${label}/${rel}: sha256 differs from the approved file`)
        if (entry.status !== 'APPROVED') errors.push(`${label}/${rel}: status is ${entry.status}, not APPROVED`)
      }
    }
  }
}

checkServed(join(site, 'public'), 'public')
if (process.argv[2] === 'dist') checkServed(join(site, 'dist'), 'dist')

// Generated data: only derived outputs, never raw third-party observations.
const gen = join(site, 'src', 'data', 'generated')
const manifestPath = join(gen, 'manifest.json')
if (!existsSync(manifestPath)) errors.push('src/data/generated/manifest.json missing: run `npm run data`')
else {
  const manifest = JSON.parse(readFileSync(manifestPath, 'utf8'))
  const ALLOWED_RAW = new Set(['data/raw/portwatch/ports_database.csv']) // 12 port coordinates, attributed
  for (const input of Object.keys(manifest.inputs_sha256)) {
    if (input.startsWith('data/raw/') && !ALLOWED_RAW.has(input)) errors.push(`generated data reads raw file ${input}`)
  }
  let bytes = 0
  for (const f of walk(gen)) {
    bytes += statSync(f).size
    if (/"(date|ymd)"\s*:/.test(readFileSync(f, 'utf8'))) errors.push(`${relative(site, f)}: daily-level field found`)
  }
  if (bytes > MAX_GENERATED_BYTES) errors.push(`generated data is ${bytes} bytes (> ${MAX_GENERATED_BYTES}); check for bulk raw rows`)
}

if (errors.length) {
  console.error('Public-release guard FAILED:\n  ' + errors.join('\n  '))
  process.exit(1)
}
console.log(`Public-release guard OK (${approved.length} approved downloads${process.argv[2] === 'dist' ? ', dist checked' : ''})`)
