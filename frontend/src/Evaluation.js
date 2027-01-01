import { createElement } from 'react'

// Private fixture renderer. The public application stays on its offline route.
export function Evaluation({ row }) {
  return createElement('output', null, row?.display ?? 'Simulation unavailable')
}
