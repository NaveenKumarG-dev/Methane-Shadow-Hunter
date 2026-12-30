import { useEffect, useState } from 'react'
import { Navigate, useLocation } from 'react-router-dom'
import { authService } from '../../services/api'

export default function ProtectedRoute({ children }) {
  const { key } = useLocation()
  const [checked, setChecked] = useState(null)

  useEffect(() => {
    let sequence = 0
    const check = async () => {
      const attempt = ++sequence
      const user = await authService.refresh().catch(() => null)
      if (attempt === sequence) setChecked({ key, user })
    }
    const channel = window.BroadcastChannel && new BroadcastChannel('session-changed')
    if (channel) channel.onmessage = check
    window.addEventListener('focus', check)
    const timer = window.setInterval(check, 60000)
    check()
    return () => {
      sequence++
      window.clearInterval(timer)
      window.removeEventListener('focus', check)
      channel?.close()
    }
  }, [key])

  if (checked?.key !== key) return null
  if (!checked.user) return <Navigate to="/login" replace />
  return children
}
