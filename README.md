# خدّامك (Khadamak) — ServiceHub

منصة ويب احترافية لربط العملاء مع الحرفيين ومقدمي الخدمات (Marketplace for Services).

## التقنيات

| الطبقة | التقنية |
|--------|---------|
| Backend | Django 5 + Django REST Framework |
| Auth | JWT (SimpleJWT) + RBAC |
| Real-time | Django Channels (WebSockets) |
| Tasks | Celery + Redis |
| Database | MySQL (SQLite للتطوير المحلي) |
| Frontend | React 18 + Vite + TypeScript + Tailwind |
| Deploy | Docker Compose |

## الميزات الرئيسية

### للعملاء
- تسجيل/دخول JWT
- تصفح 20+ تصنيف خدمة
- بحث عن حرفيين (موقع، سعر، تقييم)
- إنشاء طلبات مع صور وموعد عاجل
- تتبع حالة الطلب
- تقييم متعدد الأبعاد
- مفضلة الحرفيين
- أكواد خصم

### للحرفيين
- توثيق KYC
- اختيار الخدمات والأسعار
- استقبال وقبول/رفض الطلبات
- عروض أسعار (Bidding)
- محفظة أعمال (Portfolio)
- جدول توفر أسبوعي
- لوحة أرباح
- شارات (برونزي → بلاتيني)

### للإدارة
- لوحة تحكم تحليلية
- إدارة KYC
- سجلات Admin
- إحصائيات الإيرادات والطلبات

### ميزات إضافية
- **مطابقة ذكية** (Smart Match) حسب التقييم والخبرة
- **دردشة فورية** WebSocket
- **إشعارات لحظية**
- **نظام نقاط ولاء وإحالات**
- **تذاكر دعم فني**
- **عمولة المنصة** قابلة للتعديل
- **دعم عربي/إنجليزي** + RTL + Dark Mode

## التشغيل السريع (محلي)

### تشغيل بضغطة واحدة (Windows)

انقر مرتين على **`run.bat`** أو نفّذ في PowerShell:

```powershell
.\run.ps1
```

يفتح نافذتين: Backend (8000) + Frontend (5173). لإيقاف الخوادم استخدم **`stop.bat`**.

### Backend (يدوي)

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed_data
python manage.py createsuperuser  # اختياري
python manage.py runserver
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

افتح: http://localhost:5173

### Docker (MySQL + Redis + الكل)

```bash
docker compose up --build
```

## حسابات تجريبية (بعد seed_data)

| الدور | المستخدم | كلمة المرور |
|-------|----------|-------------|
| مدير | admin | admin123456 |
| عميل | customer1 | test123456 |
| حرفي | provider_plumber1 | test123456 |

## API

- Swagger: http://localhost:8000/api/docs/
- Schema: http://localhost:8000/api/schema/

### أمثلة

```http
POST /api/auth/register/
POST /api/auth/login/
GET  /api/services/categories/
GET  /api/auth/providers/search/?city=الرياض&min_rating=4
POST /api/orders/
POST /api/orders/{id}/accept/
GET  /api/core/match/?service_id=1&city=الرياض
GET  /api/core/admin/dashboard/   # Admin only
```

### WebSockets

```
ws://localhost:8000/ws/chat/{conversation_id}/?token=JWT
ws://localhost:8000/ws/notifications/?token=JWT
```

## هيكل المشروع

```
├── backend/
│   ├── config/          # إعدادات Django
│   └── apps/
│       ├── accounts/    # مستخدمون، KYC، مفضلة
│       ├── services/    # تصنيفات، خدمات، عروض
│       ├── orders/      # طلبات، تقييم، دعم
│       ├── chat/        # محادثات WebSocket
│       ├── notifications/
│       ├── payments/
│       └── core/        # إحصائيات، مطابقة ذكية
├── frontend/            # React UI
└── docker-compose.yml
```

## قاعدة البيانات

الجداول: `users`, `customers`, `service_providers`, `services`, `orders`, `payments`, `ratings`, `messages`, `notifications`, `admin_logs` + جداول إضافية.

## الإنتاج

1. عيّن `DEBUG=False` و `SECRET_KEY` قوي
2. استخدم `DB_ENGINE=mysql` و `USE_REDIS=True`
3. أضف `GOOGLE_MAPS_API_KEY` و `STRIPE_SECRET_KEY`
4. شغّل عبر Gunicorn/Daphne + Nginx

---

**خدّامك** — خدماتك بين يديك 🛠️
