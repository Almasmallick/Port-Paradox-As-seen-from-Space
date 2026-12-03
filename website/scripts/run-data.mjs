// `npm run data`: regenerate src/data/generated/ from outputs/tables via build_data.py.
// Local step only (needs the research Python env); Vercel builds from the committed JSON.
import { spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'

const python = process.env.PORTPARADOX_PYTHON ?? 'E:/tools/conda-envs/portparadox/python.exe'
const script = fileURLToPath(new URL('./build_data.py', import.meta.url))
const r = spawnSync(python, [script], {
  stdio: 'inherit',
  env: { ...process.env, MKL_THREADING_LAYER: 'SEQUENTIAL' }, // numpy crash guard in this env
})
process.exit(r.status ?? 1)
