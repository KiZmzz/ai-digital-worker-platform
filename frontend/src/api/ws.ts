export function openRunSocket(runId: string, token: string, onMessage: (event: unknown) => void): WebSocket {
  const base = import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000/ws'
  const socket = new WebSocket(`${base}/runs/${runId}?token=${encodeURIComponent(token)}`)
  socket.onmessage = (event) => {
    try {
      onMessage(JSON.parse(event.data))
    } catch {
      onMessage(event.data)
    }
  }
  return socket
}

