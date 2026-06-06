import { useEffect, useState } from 'react'
import { MessageCircle, Send, ArrowRight } from 'lucide-react'
import { api, formatApiError } from '../../api/client'

interface Conversation {
  id: number
  order_number: string
  last_message?: { content: string; created_at: string }
  updated_at: string
}

interface ChatMessage {
  id: number
  content: string
  created_at: string
  sender: { id: number; first_name: string; last_name: string }
}

export default function ChatPage() {
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [selected, setSelected] = useState<Conversation | null>(null)
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [text, setText] = useState('')
  const [sending, setSending] = useState(false)

  const loadConversations = () => {
    api.get('/chat/').then((r) => setConversations(r.data.results || r.data)).catch(() => {})
  }

  useEffect(() => { loadConversations() }, [])

  const openChat = (c: Conversation) => {
    setSelected(c)
    api.get(`/chat/${c.id}/messages/`)
      .then((r) => setMessages(r.data.results || r.data))
      .catch(() => setMessages([]))
  }

  const send = async () => {
    if (!selected || !text.trim()) return
    setSending(true)
    try {
      const { data } = await api.post(`/chat/${selected.id}/messages/`, { content: text.trim() })
      setMessages((m) => [...m, data])
      setText('')
      loadConversations()
    } catch (err) {
      alert(formatApiError(err, 'تعذر إرسال الرسالة'))
    } finally {
      setSending(false)
    }
  }

  if (selected) {
    return (
      <div className="mx-auto flex max-w-2xl flex-col space-y-4">
        <button type="button" onClick={() => setSelected(null)} className="flex items-center gap-2 text-sm text-brand-600">
          <ArrowRight className="h-4 w-4" /> رجوع
        </button>
        <h1 className="text-xl font-bold">طلب {selected.order_number}</h1>
        <div className="card flex min-h-[320px] flex-col">
          <div className="flex-1 space-y-3 overflow-y-auto p-2">
            {messages.map((m) => (
              <div key={m.id} className="rounded-lg bg-slate-100 p-3 text-sm dark:bg-slate-800">
                <p className="text-xs font-medium text-brand-600">
                  {m.sender.first_name} {m.sender.last_name}
                </p>
                <p className="mt-1">{m.content}</p>
              </div>
            ))}
            {!messages.length && <p className="text-center text-slate-500 py-8">لا رسائل بعد</p>}
          </div>
          <div className="mt-4 flex gap-2 border-t border-slate-200 pt-4 dark:border-slate-700">
            <input
              className="input flex-1"
              placeholder="اكتب رسالتك..."
              value={text}
              onChange={(e) => setText(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && (e.preventDefault(), send())}
            />
            <button type="button" onClick={send} disabled={sending} className="btn-primary px-4">
              <Send className="h-5 w-5" />
            </button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <h1 className="text-2xl font-bold">💬 المحادثات</h1>
      <div className="space-y-3">
        {conversations.map((c) => (
          <button
            key={c.id}
            type="button"
            onClick={() => openChat(c)}
            className="card flex w-full items-center gap-4 text-start transition hover:shadow-glow"
          >
            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-brand-100">
              <MessageCircle className="h-6 w-6 text-brand-600" />
            </div>
            <div className="flex-1 min-w-0">
              <p className="font-bold">طلب {c.order_number}</p>
              <p className="truncate text-sm text-slate-500">
                {c.last_message?.content || 'ابدأ المحادثة...'}
              </p>
            </div>
            <span className="text-xs text-slate-400">
              {new Date(c.updated_at).toLocaleDateString('ar')}
            </span>
          </button>
        ))}
        {!conversations.length && (
          <div className="card py-12 text-center text-slate-500">
            <MessageCircle className="mx-auto h-12 w-12 text-slate-300" />
            <p className="mt-4">لا توجد محادثات بعد — تظهر بعد قبول طلب أو حجز مباشر</p>
          </div>
        )}
      </div>
    </div>
  )
}
