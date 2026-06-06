import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, formatApiError } from '../../api/client'
import { Calculator, Star } from 'lucide-react'

type Option = { id: string; label: string }

export default function PaintingPage() {
  const [paintTypes, setPaintTypes] = useState<Option[]>([])
  const [qualities, setQualities] = useState<Option[]>([])
  const [paintType, setPaintType] = useState('interior')
  const [paintQuality, setPaintQuality] = useState('medium')
  const [areaSqm, setAreaSqm] = useState('')
  const [quote, setQuote] = useState<number | null>(null)
  const [providers, setProviders] = useState<Array<{ id: number; name: string; price: number; rating: number; duration_label: string }>>([])
  const [error, setError] = useState('')

  useEffect(() => {
    api.get('/services/painting/quote/').then((r) => {
      setPaintTypes(r.data.paint_types)
      setQualities(r.data.qualities)
    })
  }, [])

  const calculate = async () => {
    const area = parseFloat(areaSqm)
    if (!area) {
      setError('أدخل مساحة صحيحة')
      return
    }
    setError('')
    try {
      const { data } = await api.post('/services/painting/quote/', {
        area_sqm: area, paint_type: paintType, paint_quality: paintQuality,
      })
      setQuote(data.estimated_price)
      const cmp = await api.get('/services/compare/', {
        params: { category: 'painter', paint_type: paintType, paint_quality: paintQuality, area_sqm: area },
      })
      setProviders(cmp.data.providers || [])
    } catch (err) {
      setQuote(null)
      setProviders([])
      setError(formatApiError(err, 'تعذر حساب السعر'))
    }
  }

  return (
    <div className="mx-auto max-w-4xl space-y-8">
      <div>
        <h1 className="text-2xl font-bold">🎨 خدمة الدهان</h1>
        <p className="text-slate-500">اختر النوع والجودة واحسب السعر التقديري</p>
      </div>

      <section className="card space-y-4">
        <h2 className="font-bold">نوع الدهان</h2>
        <div className="grid grid-cols-3 gap-3">
          {paintTypes.map((t) => (
            <button
              key={t.id}
              onClick={() => setPaintType(t.id)}
              className={`rounded-xl border-2 p-4 text-center transition ${
                paintType === t.id ? 'border-brand-500 bg-brand-50 dark:bg-brand-950' : 'border-slate-200 dark:border-slate-700'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </section>

      <section className="card space-y-4">
        <h2 className="font-bold">جودة الطلاء</h2>
        <div className="grid grid-cols-3 gap-3">
          {qualities.map((q) => (
            <button
              key={q.id}
              onClick={() => setPaintQuality(q.id)}
              className={`rounded-xl border-2 p-4 text-center transition ${
                paintQuality === q.id ? 'border-emerald-500 bg-emerald-50 dark:bg-emerald-950' : 'border-slate-200 dark:border-slate-700'
              }`}
            >
              {q.label}
            </button>
          ))}
        </div>
      </section>

      <section className="card space-y-4">
        <h2 className="font-bold">المساحة (م²)</h2>
        <input
          type="number"
          className="input"
          placeholder="مثال: 80"
          value={areaSqm}
          onChange={(e) => setAreaSqm(e.target.value)}
        />
        <button type="button" onClick={calculate} className="btn-primary w-full">
          <Calculator className="h-5 w-5" /> احسب السعر
        </button>
        {error && <p className="text-sm text-red-500">{error}</p>}
        {quote !== null && (
          <div className="rounded-xl bg-brand-50 p-4 text-center dark:bg-brand-950">
            <p className="text-sm text-slate-500">السعر التقديري</p>
            <p className="text-3xl font-bold text-brand-600">{quote} ر.س</p>
          </div>
        )}
      </section>

      {providers.length > 0 && (
        <section className="space-y-4">
          <h2 className="text-xl font-bold">مقارنة حرفيي الدهان</h2>
          <div className="card overflow-x-auto p-0">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-slate-50 dark:bg-slate-800">
                  <th className="p-3 text-start">الحرفي</th>
                  <th className="p-3">السعر</th>
                  <th className="p-3">التقييم</th>
                  <th className="p-3">المدة</th>
                  <th className="p-3"></th>
                </tr>
              </thead>
              <tbody>
                {providers.map((p) => (
                  <tr key={p.id} className="border-t border-slate-100 dark:border-slate-800">
                    <td className="p-3 font-bold">{p.name}</td>
                    <td className="p-3 text-center text-brand-600">{p.price} ر.س</td>
                    <td className="p-3 text-center"><Star className="inline h-4 w-4 text-amber-500" /> {p.rating}</td>
                    <td className="p-3 text-center">{p.duration_label}</td>
                    <td className="p-3">
                      <Link
                        to={`/app/orders/new?provider=${p.id}&category=painter&paint_type=${paintType}&paint_quality=${paintQuality}&area_sqm=${areaSqm}&price=${p.price}`}
                        className="btn-primary py-1.5 text-xs"
                      >
                        احجز
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  )
}
