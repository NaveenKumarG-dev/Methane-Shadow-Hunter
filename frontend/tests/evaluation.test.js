import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { Evaluation } from '../src/Evaluation.js'

test('held evaluation snapshots preserve nulls and real zeros', () => {
  const rows = JSON.parse(readFileSync(new URL('../../checks/phase5-render.json', import.meta.url)))
  assert.equal(rows.length, 8)
  for (const row of rows) {
    const html = renderToStaticMarkup(createElement(Evaluation, { row }))
    assert.equal(html, '<output>' + row.display + '</output>')
    assert.doesNotMatch(html, /NaN|undefined|Infinity/)
    if (row.ape == null) assert.doesNotMatch(html, /%/)
    if (row.estimate_kg_hr === 0) assert.match(html, /estimate 0 kg\/h/)
  }
})
