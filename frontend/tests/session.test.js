import test from 'node:test'
import assert from 'node:assert/strict'
import client, { authService } from '../src/services/api.js'

test('session reload, logout and expiry rely on the same-origin server', async () => {
  let user = null
  const calls = []
  client.defaults.adapter = async config => {
    calls.push(config.url)
    assert.equal(config.baseURL, '/api')
    assert.equal(config.xsrfHeaderName, 'X-CSRFToken')
    assert.equal(config.xsrfCookieName, 'csrftoken')
    assert.equal(config.headers.Authorization, undefined)
    if (config.url === '/auth/login/') user = { username: 'synthetic', id: 1 }
    if (config.url === '/auth/logout/') user = null
    return { data: { user }, status: 200, config }
  }
  await authService.login({ username: 'synthetic', password: 'fixture' })
  assert.deepEqual(calls, ['/auth/session/', '/auth/login/'])
  assert.equal((await authService.refresh()).username, 'synthetic')
  await authService.logout()
  assert.equal(authService.getUser(), null)
  await authService.login({ username: 'synthetic', password: 'fixture' })
  user = null
  assert.equal(await authService.refresh(), null)
  assert.equal(authService.getUser(), null)
})
