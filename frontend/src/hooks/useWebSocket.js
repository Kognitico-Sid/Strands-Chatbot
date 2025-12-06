import { useState, useEffect, useRef, useCallback } from 'react'

const WEBSOCKET_URL = import.meta.env.VITE_WEBSOCKET_URL

export const useWebSocket = () => {
  const [isConnected, setIsConnected] = useState(false)
  const [messages, setMessages] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const wsRef = useRef(null)
  const reconnectTimeoutRef = useRef(null)
  const currentMessageRef = useRef('')

  const connect = useCallback(() => {
    if (!WEBSOCKET_URL) {
      console.error('WebSocket URL not configured')
      return
    }

    try {
      const ws = new WebSocket(WEBSOCKET_URL)
      wsRef.current = ws

      ws.onopen = () => {
        console.log('WebSocket connected')
        setIsConnected(true)
      }

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          
          if (data.type === 'chunk') {
            // Accumulate streaming chunks
            currentMessageRef.current += data.data
            
            // Update the last message with accumulated content
            setMessages(prev => {
              const newMessages = [...prev]
              if (newMessages.length > 0 && newMessages[newMessages.length - 1].role === 'assistant' && newMessages[newMessages.length - 1].isStreaming) {
                newMessages[newMessages.length - 1].content = currentMessageRef.current
              } else {
                newMessages.push({
                  role: 'assistant',
                  content: currentMessageRef.current,
                  isStreaming: true
                })
              }
              return newMessages
            })
          } else if (data.type === 'complete') {
            // Mark streaming as complete
            currentMessageRef.current = ''
            setMessages(prev => {
              const newMessages = [...prev]
              if (newMessages.length > 0 && newMessages[newMessages.length - 1].isStreaming) {
                newMessages[newMessages.length - 1].isStreaming = false
              }
              return newMessages
            })
            setIsLoading(false)
          } else if (data.type === 'message') {
            // Handle non-streaming message
            setMessages(prev => [...prev, {
              role: 'assistant',
              content: data.data,
              isStreaming: false
            }])
            setIsLoading(false)
          } else if (data.type === 'error') {
            console.error('Error from server:', data.error)
            setMessages(prev => [...prev, {
              role: 'assistant',
              content: `Error: ${data.error}`,
              isError: true,
              isStreaming: false
            }])
            setIsLoading(false)
          }
        } catch (error) {
          console.error('Error parsing message:', error)
        }
      }

      ws.onerror = (error) => {
        console.error('WebSocket error:', error)
        setIsConnected(false)
      }

      ws.onclose = () => {
        console.log('WebSocket disconnected')
        setIsConnected(false)
        
        // Attempt to reconnect after 3 seconds
        reconnectTimeoutRef.current = setTimeout(() => {
          console.log('Attempting to reconnect...')
          connect()
        }, 3000)
      }
    } catch (error) {
      console.error('Error creating WebSocket:', error)
    }
  }, [])

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current)
    }
    if (wsRef.current) {
      wsRef.current.close()
      wsRef.current = null
    }
  }, [])

  const sendMessage = useCallback((message) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      // Add user message to chat
      setMessages(prev => [...prev, {
        role: 'user',
        content: message,
        isStreaming: false
      }])
      
      // Reset current message accumulator
      currentMessageRef.current = ''
      
      // Send to server
      wsRef.current.send(JSON.stringify({ message }))
      setIsLoading(true)
    } else {
      console.error('WebSocket is not connected')
    }
  }, [])

  useEffect(() => {
    connect()
    
    return () => {
      disconnect()
    }
  }, [connect, disconnect])

  return {
    isConnected,
    messages,
    isLoading,
    sendMessage
  }
}
