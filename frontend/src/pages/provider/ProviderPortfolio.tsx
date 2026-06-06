import { useEffect, useState } from 'react'
import { Image, Upload } from 'lucide-react'
import { api } from '../../api/client'

interface PortfolioItem {
  id: number
  image: string
  caption: string
  created_at: string
}

export default function ProviderPortfolio() {
  const [items, setItems] = useState<PortfolioItem[]>([])
  const [caption, setCaption] = useState('')
  const [file, setFile] = useState<File | null>(null)

  const load = () => {
    api.get('/services/provider/portfolio/').then((r) => setItems(r.data.results || r.data))
  }

  useEffect(() => { load() }, [])

  const upload = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!file) return
    const fd = new FormData()
    fd.append('image', file)
    fd.append('caption', caption)
    await api.post('/services/provider/portfolio/', fd, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    setFile(null)
    setCaption('')
    load()
  }

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <h1 className="text-2xl font-bold">🖼️ معرض الأعمال</h1>
      <p className="text-slate-500">ارفع صور مشاريعك السابقة لجذب العملاء</p>

      <form onSubmit={upload} className="card space-y-4">
        <input type="file" accept="image/*" onChange={(e) => setFile(e.target.files?.[0] || null)} className="input" />
        <input className="input" placeholder="وصف المشروع / نوع الخدمة" value={caption}
          onChange={(e) => setCaption(e.target.value)} />
        <button type="submit" className="btn-primary w-full" disabled={!file}>
          <Upload className="h-5 w-5" /> رفع صورة
        </button>
      </form>

      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3">
        {items.map((item) => (
          <div key={item.id} className="card overflow-hidden p-0">
            <div className="flex aspect-square items-center justify-center bg-slate-100 dark:bg-slate-800">
              {item.image ? (
                <img src={item.image} alt={item.caption} className="h-full w-full object-cover" />
              ) : (
                <Image className="h-12 w-12 text-slate-400" />
              )}
            </div>
            {item.caption && <p className="p-2 text-sm">{item.caption}</p>}
          </div>
        ))}
      </div>
    </div>
  )
}
