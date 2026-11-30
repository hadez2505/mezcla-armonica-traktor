// Extrae los bloques puros del HTML publicado (teoría y "en vivo") y devuelve
// los resultados que tests/baseline.py compara. Prueba la página real, no una copia.
// Uso: node tests/page_engine.mjs [8A]
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { dirname, join } from 'node:path'

const here = dirname(fileURLToPath(import.meta.url))
const html = readFileSync(join(here, '..', 'src', 'rueda-interactiva.html'), 'utf8')

function block(startMark, endMark) {
  const a = html.indexOf(startMark)
  const b = html.indexOf(endMark)
  if (a < 0 || b < 0 || b <= a) throw new Error(`no encontré el bloque ${startMark}`)
  return html.slice(a, b)
}

const theory = block('/* ---------- teoría', '/* ---------- estado')
const liveCode = block('/* ---------- en vivo: lógica pura', '/* ---------- estado')

const T = new Function(theory + `
  return { tonic, scale, signed, tier, openKey, musical, NMJ, NMN,
           reglaDeMezcla, mejoresDestinos };
`)()
const L = new Function(liveCode + `
  return { parseCamelot, openKeyToCamelot, camelotFromEvent, normalizeBpm, tempoGap,
           trackId, isNewLoad, fmtTime, receptorPort };
`)()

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
    rows.push({ code: `${n}${l}`, shared, semi, tier: T.tier(shared, semi),
                open: T.openKey(n, l), musical: T.musical(n, l) })
  }
}

const mini = {
  desde8A: T.mejoresDestinos({ n: 8, l: 'A' }, 3).map(r => `${r.n}${r.l}`),
  desde5A: T.mejoresDestinos({ n: 5, l: 'A' }, 3).map(r => `${r.n}${r.l}`),
  desde1A: T.mejoresDestinos({ n: 1, l: 'A' }, 3).map(r => `${r.n}${r.l}`),
  nivel2_8A: T.mejoresDestinos({ n: 8, l: 'A' }, 3, 2).map(r => `${r.n}${r.l}`),
  nivel2_5A: T.mejoresDestinos({ n: 5, l: 'A' }, 3, 2).map(r => `${r.n}${r.l}`),
  reglas: [
    T.reglaDeMezcla({ n: 8, l: 'A' }, { n: 8, l: 'A' }),   // misma key
    T.reglaDeMezcla({ n: 8, l: 'A' }, { n: 7, l: 'A' }),   // ±1 quinta
    T.reglaDeMezcla({ n: 8, l: 'A' }, { n: 8, l: 'B' }),   // relativa
    T.reglaDeMezcla({ n: 8, l: 'A' }, { n: 6, l: 'A' }),   // ±2 quintas
    T.reglaDeMezcla({ n: 8, l: 'A' }, { n: 11, l: 'B' }),  // paralela (misma tónica, La m -> La M)
    T.reglaDeMezcla({ n: 8, l: 'A' }, { n: 9, l: 'B' }),   // diagonal
    T.reglaDeMezcla({ n: 8, l: 'A' }, { n: 3, l: 'A' }),   // semitono arriba
    T.reglaDeMezcla({ n: 8, l: 'A' }, { n: 2, l: 'A' }),   // tritono
  ],
};

const live = {
  cam: ['10A', ' 4a ', '8b', '13C', '', 'x', '~ 8A', '~1m'].map(t => L.parseCamelot(t)),
  open: ['9m', '1d', '10M', '0m', '', '~ 1m', '~ 11m', '~ 6m'].map(t => L.openKeyToCamelot(t)),
  fromEvent: [
    L.camelotFromEvent({ keyText: '10A' }),
    L.camelotFromEvent({ key: '3m' }),
    L.camelotFromEvent({ comment: '5A - 7 | [Puntuador] 2/100' }),
    L.camelotFromEvent({}),
    L.camelotFromEvent({ resultingKey: '~ 1m', keyText: '1A' }),
  ],
  bpm: [168, 198, 129, 174, 85, 65, 340].map(b => L.normalizeBpm(b).base),
  gap: [L.tempoGap(99, 198), L.tempoGap(128, 135)].map(x => x === null ? null : Math.round(x * 1000) / 1000),
  newLoad: [
    L.isNewLoad('', { title: 'Victimas', filePath: '/a.mp3' }),          // primera carga
    L.isNewLoad('Victimas|/a.mp3', { title: 'Victimas', filePath: '/a.mp3' }), // repetido
    L.isNewLoad('Victimas|/a.mp3', { title: 'Otra', filePath: '/b.mp3' }),     // cambio real
    L.isNewLoad('Victimas|/a.mp3', { title: '', filePath: '' }),               // aviso vacío
    L.isNewLoad('Victimas|/a.mp3', {}),                                        // sin datos
  ],
  tiempo: [0, 5, 59.9, 60, 83.4, 3725].map(s => L.fmtTime(s)),
  puerto: ['', '?port=8090', '?x=1&port=9000', '?port=abc', '?port=99999'].map(s => L.receptorPort(s)),
}

console.log(JSON.stringify({ ref, rows, live, mini }))
