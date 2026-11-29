// Extrae el bloque de teoría del HTML publicado y devuelve la tabla de 23 destinos.
// Se usa desde tests/baseline.py para comparar la página real contra la implementación de referencia.
// Uso: node tests/page_engine.mjs 8A
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { dirname, join } from 'node:path'

const here = dirname(fileURLToPath(import.meta.url))
const html = readFileSync(join(here, '..', 'src', 'rueda-interactiva.html'), 'utf8')

const start = html.indexOf('/* ---------- teoría')
const end = html.indexOf('/* ---------- estado')
if (start < 0 || end < 0) {
  console.error('no se encontró el bloque de teoría en el HTML')
  process.exit(2)
}
const theory = html.slice(start, end)

const factory = new Function(theory + `
  return { tonic, scale, signed, tier, openKey, musical, NMJ, NMN };
`)
const T = factory()

const ref = (process.argv[2] || '8A').trim().toUpperCase()
const num = parseInt(ref.slice(0, -1), 10)
const let_ = ref.slice(-1)
if (!Number.isInteger(num) || num < 1 || num > 12 || !['A', 'B'].includes(let_)) {
  console.error('referencia inválida:', ref)
  process.exit(2)
}

const RA = T.scale(num, let_)
const rows = []
for (let n = 1; n <= 12; n++) {
  for (const l of ['A', 'B']) {
    if (n === num && l === let_) continue
    const shared = [...T.scale(n, l)].filter(x => RA.has(x)).length
    const semi = T.signed(T.tonic(n, l) - T.tonic(num, let_))
    rows.push({
      code: `${n}${l}`,
      shared,
      semi,
      tier: T.tier(shared, semi),
      open: T.openKey(n, l),
      musical: T.musical(n, l),
    })
  }
}
console.log(JSON.stringify(rows))
