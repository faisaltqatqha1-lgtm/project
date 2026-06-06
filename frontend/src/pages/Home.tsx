import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { motion } from 'framer-motion'
import {
  Zap, MessageCircle, Shield, Sparkles, Star, MapPin,
  ArrowLeft, ArrowRight, Users, CheckCircle2, Brain, Gift,
} from 'lucide-react'
import { useEffect, useState } from 'react'
import { api } from '../api/client'
import type { ServiceCategory } from '../api/client'

const ICON_MAP: Record<string, React.ElementType> = {
  droplets: Zap, zap: Zap, paintbrush: Sparkles, hammer: Zap, wind: Zap,
  sparkles: Sparkles, truck: MapPin, car: MapPin, wifi: Zap, laptop: Zap,
  camera: Star, 'chef-hat': Star, scissors: Star, 'book-open': Star,
  dumbbell: Star, 'flower-2': Sparkles, 'scissors-line': Star,
}

export default function Home() {
  const { t, i18n } = useTranslation()
  const isAr = i18n.language === 'ar'
  const Arrow = isAr ? ArrowLeft : ArrowRight
  const [categories, setCategories] = useState<ServiceCategory[]>([])
  const [stats, setStats] = useState<{ providers: number; completed_orders: number; categories: number } | null>(null)

  useEffect(() => {
    api.get('/services/categories/').then((r) => setCategories(r.data.results || r.data.slice?.(0, 8) || r.data)).catch(() => {})
    api.get('/core/stats/').then((r) => setStats(r.data)).catch(() => {})
  }, [])

  const features = [
    { icon: MessageCircle, key: 'realtimeChat', color: 'from-blue-500 to-cyan-500' },
    { icon: Brain, key: 'smartMatch', color: 'from-violet-500 to-purple-500' },
    { icon: Shield, key: 'securePay', color: 'from-emerald-500 to-teal-500' },
    { icon: CheckCircle2, key: 'kyc', color: 'from-amber-500 to-orange-500' },
    { icon: Gift, key: 'loyalty', color: 'from-pink-500 to-rose-500' },
    { icon: Zap, key: 'urgent', color: 'from-red-500 to-orange-500' },
  ]

  const steps = ['step1', 'step2', 'step3', 'step4']

  return (
    <div className="pt-20">
      {/* قسم الترحيب الرئيسي */}
      <section className="relative overflow-hidden px-4 pb-24 pt-12 sm:px-6">
        <div className="absolute inset-0 -z-10">
          <div className="absolute top-0 left-1/2 h-[500px] w-[800px] -translate-x-1/2 rounded-full bg-brand-500/10 blur-3xl" />
          <div className="absolute bottom-0 right-0 h-[300px] w-[400px] rounded-full bg-accent/10 blur-3xl" />
        </div>
        <div className="mx-auto max-w-7xl text-center">
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }}>
            <span className="mb-4 inline-flex items-center gap-2 rounded-full border border-brand-200 bg-brand-50 px-4 py-1.5 text-sm font-medium text-brand-700 dark:border-brand-800 dark:bg-brand-950 dark:text-brand-300">
              <Sparkles className="h-4 w-4" /> {t('tagline')}
            </span>
            <h1 className="mt-6 text-4xl font-extrabold tracking-tight sm:text-6xl lg:text-7xl">
              <span className="bg-gradient-to-l from-brand-600 via-brand-500 to-accent bg-clip-text text-transparent">
                {t('heroTitle')}
              </span>
            </h1>
            <p className="mx-auto mt-6 max-w-2xl text-lg text-slate-600 dark:text-slate-400">
              {t('heroSubtitle')}
            </p>
            <div className="mt-10 flex flex-wrap items-center justify-center gap-4">
              <Link to="/register" className="btn-primary text-lg">
                {t('getStarted')} <Arrow className="h-5 w-5" />
              </Link>
              <Link to="/services" className="btn-secondary text-lg">تصفح الحرفيين</Link>
            </div>
          </motion.div>

          {/* أرقام سريعة عن المنصة */}
          {stats && (
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="mx-auto mt-16 grid max-w-3xl grid-cols-3 gap-4"
          >
            {[
              { label: t('providers'), value: stats.providers, icon: Users },
              { label: t('completedOrders'), value: stats.completed_orders, icon: CheckCircle2 },
              { label: t('categories'), value: stats.categories, icon: Star },
            ].map(({ label, value, icon: Icon }) => (
              <div key={label} className="card text-center">
                <Icon className="mx-auto h-6 w-6 text-brand-500" />
                <p className="mt-2 text-2xl font-bold">{value}</p>
                <p className="text-sm text-slate-500">{label}</p>
              </div>
            ))}
          </motion.div>
          )}
        </div>
      </section>

      {/* تصنيفات الخدمات */}
      <section className="px-4 py-16 sm:px-6">
        <div className="mx-auto max-w-7xl">
          <h2 className="mb-8 text-center text-3xl font-bold">{t('services')}</h2>
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
            {categories.slice(0, 10).map((cat) => {
              const Icon = ICON_MAP[cat.icon] || Zap
              const name = isAr ? cat.name_ar : cat.name_en
              const color = cat.color || '#3B82F6'
              return (
                <Link
                  key={cat.id}
                  to={`/services?category=${cat.slug}`}
                  className="group card flex flex-col items-center text-center transition hover:-translate-y-1 hover:shadow-glow"
                >
                  <div
                    className="mb-3 flex h-14 w-14 items-center justify-center rounded-2xl transition group-hover:scale-110"
                    style={{ backgroundColor: `${color}20`, color }}
                  >
                    <Icon className="h-7 w-7" />
                  </div>
                  <span className="text-sm font-semibold">{name}</span>
                </Link>
              )
            })}
          </div>
        </div>
      </section>

      {/* كيف تعمل المنصة */}
      <section className="bg-slate-100/50 px-4 py-16 dark:bg-slate-900/50 sm:px-6">
        <div className="mx-auto max-w-7xl">
          <h2 className="mb-12 text-center text-3xl font-bold">{t('howItWorks')}</h2>
          <div className="grid gap-6 md:grid-cols-4">
            {steps.map((step, i) => (
              <motion.div
                key={step}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.1 }}
                className="card relative text-center"
              >
                <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-brand-600 text-xl font-bold text-white">
                  {i + 1}
                </div>
                <h3 className="font-bold">{t(step)}</h3>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* أبرز المميزات */}
      <section className="px-4 py-16 sm:px-6">
        <div className="mx-auto max-w-7xl">
          <h2 className="mb-12 text-center text-3xl font-bold">{t('features')}</h2>
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {features.map(({ icon: Icon, key, color }) => (
              <div key={key} className="card group overflow-hidden">
                <div className={`mb-4 inline-flex rounded-xl bg-gradient-to-br ${color} p-3 text-white shadow-lg`}>
                  <Icon className="h-6 w-6" />
                </div>
                <h3 className="text-lg font-bold">{t(key)}</h3>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* دعوة للتسجيل */}
      <section className="mx-4 mb-16 sm:mx-6">
        <div className="mx-auto max-w-7xl overflow-hidden rounded-3xl bg-gradient-to-l from-brand-600 to-brand-800 p-12 text-center text-white shadow-glow">
          <h2 className="text-3xl font-bold">{t('heroTitle')}</h2>
          <p className="mx-auto mt-4 max-w-xl opacity-90">{t('heroSubtitle')}</p>
          <Link to="/register" className="mt-8 inline-flex rounded-xl bg-white px-8 py-3 font-bold text-brand-700 shadow-lg hover:bg-brand-50">
            {t('getStarted')}
          </Link>
        </div>
      </section>
    </div>
  )
}
