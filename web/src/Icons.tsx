const svg = { viewBox: '0 0 48 48', 'aria-hidden': true } as const

export const Flame = ({ lit }: { lit: boolean }) => (
  <svg {...svg} className={lit ? 'flame lit' : 'flame'}>
    <path className="outer" d="M25 3c2 8 14 13 14 26 0 9-7 16-15 16S9 38 9 29c0-6 3-10 6-13 1 3 2 5 4 6 0-8 2-14 6-19z" />
    <path className="inner" d="M25 22c1 5 7 7 7 13 0 5-4 8-8 8s-8-3-8-8c0-3 2-5 3-7 1 2 2 2 3 3 0-4 1-7 3-9z" />
  </svg>
)

export const Trophy = () => (
  <svg {...svg} className="trophy">
    <path className="handles" d="M14 11H6c0 9 3 13 10 14M34 11h8c0 9-3 13-10 14" />
    <path className="cup" d="M12 6h24v12c0 8-5 13-12 13S12 26 12 18z" />
    <path className="base" d="M21 30h6v6h6v6H15v-6h6z" />
  </svg>
)

export const Shoe = () => (
  <svg {...svg} className="shoe">
    <path className="upper" d="M6 13c3 3 7 3 10-1l4 1c3 7 8 10 15 11 5 1 8 4 8 9H5V16c0-1 0-2 1-3z" />
    <path className="laces" d="M21 20l5-3M25 24l5-3" />
    <path className="sole" d="M5 33h38v2a5 5 0 0 1-5 5H9a4 4 0 0 1-4-4z" />
  </svg>
)

export const Arrow = ({ flip = false }: { flip?: boolean }) => (
  <svg viewBox="0 0 24 24" aria-hidden className="arrow">
    <path d={flip ? 'M9 5l7 7-7 7' : 'M15 5l-7 7 7 7'} />
  </svg>
)

export const Mark = ({ ok }: { ok: boolean }) => (
  <svg viewBox="0 0 24 24" aria-hidden className="mark">
    <path d={ok ? 'M5 13l5 5 9-11' : 'M7 7l10 10M17 7L7 17'} />
  </svg>
)
