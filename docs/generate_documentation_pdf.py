#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ينشئ ملف PDF بالعربية لتوثيق مشروع خدّامك.

للتشغيل من مجلد المشروع:
    python docs/generate_documentation_pdf.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_RIGHT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (
        PageBreak,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )
except ImportError:
    print("Installing dependencies: reportlab arabic-reshaper python-bidi")
    os.system(f"{sys.executable} -m pip install reportlab arabic-reshaper python-bidi")
    import arabic_reshaper
    from bidi.algorithm import get_display
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_RIGHT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (
        PageBreak,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )

DOCS_DIR = Path(__file__).resolve().parent
OUTPUT_PDF = DOCS_DIR / "Khadamak_Documentation_AR.pdf"
OUTPUT_PDF_AR = DOCS_DIR / "Khadamak_التوثيق_الشامل.pdf"

FONT_PATHS = [
    Path(r"C:\Windows\Fonts\tahoma.ttf"),
    Path(r"C:\Windows\Fonts\arial.ttf"),
    Path(r"C:\Windows\Fonts\segoeui.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
]


def find_font() -> Path:
    for p in FONT_PATHS:
        if p.exists():
            return p
    raise FileNotFoundError("لم يُعثر على خط يدعم العربية (Tahoma/Arial)")


def ar(text: str) -> str:
    if not text or not text.strip():
        return text
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)


def build_story(font_name: str) -> list:
    styles = getSampleStyleSheet()
    title = ParagraphStyle(
        "TitleAR", parent=styles["Heading1"], fontName=font_name,
        fontSize=22, alignment=TA_CENTER, spaceAfter=14, textColor=colors.HexColor("#1e40af"),
    )
    h1 = ParagraphStyle(
        "H1AR", parent=styles["Heading1"], fontName=font_name,
        fontSize=16, alignment=TA_RIGHT, spaceBefore=12, spaceAfter=8,
        textColor=colors.HexColor("#1e3a8a"),
    )
    h2 = ParagraphStyle(
        "H2AR", parent=styles["Heading2"], fontName=font_name,
        fontSize=13, alignment=TA_RIGHT, spaceBefore=8, spaceAfter=6,
    )
    body = ParagraphStyle(
        "BodyAR", parent=styles["Normal"], fontName=font_name,
        fontSize=11, alignment=TA_JUSTIFY, leading=16, rightIndent=0, leftIndent=0,
    )
    mono = ParagraphStyle(
        "MonoAR", parent=body, fontName="Courier", fontSize=9, alignment=TA_RIGHT,
    )
    bullet = ParagraphStyle("BulletAR", parent=body, bulletIndent=12, alignment=TA_RIGHT)

    def P(text: str, style=body):
        return Paragraph(ar(text).replace("\n", "<br/>"), style)

    def T(rows, col_widths=None):
        data = [[ar(c) for c in row] for row in rows]
        t = Table(data, colWidths=col_widths, repeatRows=1)
        t.setStyle(TableStyle([
            ("FONT", (0, 0), (-1, -1), font_name, 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbeafe")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
            ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        return t

    s: list = []

    # غلاف
    s.append(Spacer(1, 3 * cm))
    s.append(P("خدّامك (Khadamak)", title))
    s.append(P("منصة ربط العملاء بمقدمي الخدمات والحرفيين", h2))
    s.append(Spacer(1, 0.5 * cm))
    s.append(P("التوثيق الفني الشامل — مع التركيز على قاعدة بيانات MySQL", body))
    s.append(Spacer(1, 1 * cm))
    s.append(P("مشروع تخرجي | Django REST + React | MySQL 8.0 | Docker Compose", body))
    s.append(PageBreak())

    # فهرس
    s.append(P("فهرس المحتويات", h1))
    for item in [
        "1. نظرة عامة على المشروع",
        "2. البنية التقنية والمكدس البرمجي",
        "3. قاعدة بيانات MySQL — الإعداد والتشغيل",
        "4. مخطط العلاقات (ER) بين الجداول",
        "5. جداول الحسابات والمستخدمين",
        "6. جداول الخدمات والعروض",
        "7. جداول الطلبات والتقييمات",
        "8. جداول المدفوعات والمحادثات والإشعارات",
        "9. سير عمل الطلبات وتأثيرها على البيانات",
        "10. البيانات التجريبية (Seed)",
        "11. أوامر SQL وصيانة MySQL",
        "12. Docker Compose ومتغيرات البيئة",
        "13. واجهات API الرئيسية",
        "14. الأمان والنسخ الاحتياطي",
    ]:
        s.append(P(f"• {item}", bullet))
    s.append(PageBreak())

    # 1
    s.append(P("1. نظرة عامة على المشروع", h1))
    s.append(P(
        "خدّامك (Khadamak) منصة Marketplace عربية تربط العملاء (Customers) بمقدمي الخدمات "
        "(Providers) ضمن تصنيفات متعددة (سباكة، كهرباء، دهان، نجارة، وغيرها). يدعم النظام ثلاثة أدوار: "
        "عميل، حرفي/مقدم خدمة، ومدير منصة. يعمل المشروع كتطبيق ويب: واجهة React (Vite + TypeScript) "
        "وخلفية Django REST Framework مع مصادقة JWT.",
        body,
    ))
    s.append(P("الأهداف الوظيفية الرئيسية:", h2))
    for b in [
        "تسجيل المستخدمين وتوثيق الحرفيين (KYC).",
        "عرض الخدمات والسوق (Marketplace) للعملاء.",
        "إنشاء طلبات مرتبطة بحرفي محدد أو عبر عروض أسعار.",
        "تتبع حالات الطلب حتى الإكمال أو الإلغاء أو «لم يكتمل».",
        "المدفوعات، التقييمات، الإشعارات، والدردشة.",
        "لوحة إدارة للمستخدمين والخدمات وطلبات الحذف.",
    ]:
        s.append(P(f"• {b}", bullet))
    s.append(PageBreak())

    # 2
    s.append(P("2. البنية التقنية", h1))
    s.append(T([
        ["الطبقة", "التقنية", "الملاحظات"],
        ["واجهة المستخدم", "React 18 + Vite + Tailwind", "RTL، عربي/إنجليزي"],
        ["API", "Django REST Framework 3", "JSON، Swagger /api/docs/"],
        ["المصادقة", "SimpleJWT", "Access + Refresh + Blacklist"],
        ["قاعدة البيانات", "MySQL 8.0 (utf8mb4)", "SQLite للتطوير المحلي فقط"],
        ["Cache / Celery", "Redis 7", "مهام غير متزامنة وWebSockets"],
        ["Real-time", "Daphne + Channels", "محادثات WebSocket"],
        ["النشر", "Docker Compose", "mysql + redis + backend + frontend"],
    ], [4 * cm, 5 * cm, 7 * cm]))
    s.append(Spacer(1, 0.3 * cm))
    s.append(P("هيكل مجلدات المشروع:", h2))
    s.append(P(
        "backend/ — تطبيق Django (apps: accounts, services, orders, payments, chat, notifications, core). "
        "frontend/ — تطبيق React. docs/ — مخططات DBML وملفات التوثيق. docker-compose.yml — تشغيل كامل.",
        body,
    ))
    s.append(PageBreak())

    # 3 MySQL focus
    s.append(P("3. قاعدة بيانات MySQL — الإعداد والتشغيل", h1))
    s.append(P("3.1 إعدادات Docker (الإنتاج المحلي)", h2))
    s.append(T([
        ["المتغير", "القيمة الافتراضية", "الوصف"],
        ["MYSQL_DATABASE", "khadamak", "اسم قاعدة البيانات"],
        ["MYSQL_USER", "khadamak", "مستخدم التطبيق"],
        ["MYSQL_PASSWORD", "khadamak_secret", "كلمة مرور التطبيق"],
        ["MYSQL_ROOT_PASSWORD", "root_secret", "جذر MySQL"],
        ["DB_HOST (backend)", "mysql", "اسم خدمة Docker"],
        ["DB_PORT", "3306", "منفذ MySQL"],
        ["Charset", "utf8mb4", "دعم العربية والإيموجي"],
    ], [4.5 * cm, 4 * cm, 7.5 * cm]))
    s.append(Spacer(1, 0.3 * cm))
    s.append(P("3.2 إعدادات Django لـ MySQL", h2))
    s.append(P(
        "في backend/config/settings.py: عند DB_ENGINE=mysql يستخدم المحرك django.db.backends.mysql "
        "مع mysqlclient. الخيارات: charset=utf8mb4 و sql_mode=STRICT_TRANS_TABLES لضمان سلامة البيانات.",
        body,
    ))
    s.append(P("ملف .env للخادم (خارج Docker):", h2))
    s.append(P(
        "DB_ENGINE=mysql\nDB_NAME=khadamak\nDB_USER=khadamak\nDB_PASSWORD=khadamak_secret\n"
        "DB_HOST=localhost\nDB_PORT=3306",
        mono,
    ))
    s.append(P("3.3 التهيئة التلقائية عند تشغيل الحاوية", h2))
    s.append(P(
        "سكربت backend/docker-entrypoint.sh ينتظر جاهزية MySQL، ثم ينفّذ: migrate، seed_data، "
        "collectstatic، ثم يشغّل Daphne على المنفذ 8000.",
        body,
    ))
    s.append(P("3.4 جداول Django النظامية الإضافية", h2))
    s.append(P(
        "بالإضافة لجداول التطبيق، ينشئ Django: django_migrations، django_session، "
        "auth_permission، auth_group، وجداول token_blacklist لـ JWT. تُخزَّن في نفس قاعدة khadamak.",
        body,
    ))
    s.append(PageBreak())

    # 4 ER
    s.append(P("4. مخطط العلاقات (ER)", h1))
    s.append(P(
        "العلاقة المركزية: users (1) — (1) customers أو service_providers حسب الدور. "
        "service_providers (1) — (N) provider_services — (N) services — (1) service_categories. "
        "customers (1) — (N) orders — (0..1) service_providers. "
        "orders (1) — (1) payments، (0..1) ratings، (0..1) conversations.",
        body,
    ))
    s.append(T([
        ["من", "إلى", "النوع", "الوصف"],
        ["users", "customers", "1:1", "ملف العميل"],
        ["users", "service_providers", "1:1", "ملف الحرفي"],
        ["service_providers", "provider_services", "1:N", "عروض الحرفي"],
        ["services", "provider_services", "1:N", "ربط الخدمة العامة"],
        ["customers", "orders", "1:N", "طلبات العميل"],
        ["service_providers", "orders", "1:N", "طلبات مُسندة"],
        ["orders", "payments", "1:1", "دفعة الطلب"],
        ["orders", "ratings", "1:1", "تقييم بعد الإكمال"],
        ["orders", "conversations", "1:1", "محادثة الطلب"],
    ], [3.5 * cm, 3.5 * cm, 2.5 * cm, 6.5 * cm]))
    s.append(P("ملف DBML للرسم: docs/khadamak.schema.dbml — يُستورد في dbdiagram.io", body))
    s.append(PageBreak())

    # 5 accounts tables
    s.append(P("5. جداول الحسابات (accounts)", h1))

    tables_accounts = [
        ("users", "المستخدمون الأساسيون (يرث AbstractUser)", [
            ("id", "BIGINT PK", "المعرف"),
            ("username", "VARCHAR unique", "اسم الدخول"),
            ("email", "VARCHAR", "البريد"),
            ("password", "VARCHAR", "مشفّر"),
            ("role", "VARCHAR", "customer | provider | admin"),
            ("phone", "VARCHAR unique", "رقم دولي +966..."),
            ("avatar", "VARCHAR", "مسار الصورة"),
            ("preferred_language", "VARCHAR", "ar / en"),
            ("is_verified", "BOOLEAN", "توثيق الحساب"),
            ("is_active_provider", "BOOLEAN", "نشط كحرفي"),
            ("last_seen", "DATETIME", "آخر ظهور"),
            ("fcm_token", "VARCHAR", "إشعارات Firebase"),
            ("created_at / updated_at", "DATETIME", "طوابع زمنية"),
        ]),
        ("customers", "ملف العميل", [
            ("user_id", "FK → users", "OneToOne"),
            ("address", "TEXT", "العنوان"),
            ("city", "VARCHAR", "المدينة"),
            ("latitude / longitude", "DECIMAL(9,6)", "الموقع"),
            ("total_orders", "INT", "عدد الطلبات"),
            ("referral_code", "VARCHAR unique", "كود الإحالة"),
            ("referred_by_id", "FK → customers", "المُحيل"),
            ("loyalty_points", "INT", "نقاط الولاء"),
        ]),
        ("service_providers", "ملف مقدم الخدمة", [
            ("user_id", "FK → users", "OneToOne"),
            ("bio_ar / bio_en", "TEXT", "نبذة"),
            ("national_id", "VARCHAR", "هوية"),
            ("id_document", "FILE", "مستند KYC"),
            ("kyc_status", "VARCHAR", "pending | approved | rejected"),
            ("hourly_rate", "DECIMAL", "السعر/ساعة"),
            ("work_city", "VARCHAR", "مدينة العمل"),
            ("is_available", "BOOLEAN", "متاح للطلبات"),
            ("badge_tier", "VARCHAR", "bronze..platinum"),
            ("average_rating", "DECIMAL", "متوسط التقييم"),
            ("completed_jobs", "INT", "الوظائف المكتملة"),
            ("total_earnings", "DECIMAL", "إجمالي الأرباح"),
            ("banned / ban_reason", "BOOL/TEXT", "حظر من الإدارة"),
        ]),
        ("provider_availability", "جدول التوفر الأسبوعي", [
            ("provider_id", "FK", "الحرفي"),
            ("day_of_week", "SMALLINT", "0=الإثنين"),
            ("start_time / end_time", "TIME", "ساعات العمل"),
            ("UNIQUE", "(provider, day, start_time)", ""),
        ]),
        ("favorite_providers", "مفضلة العملاء", [
            ("customer_id", "FK", "العميل"),
            ("provider_id", "FK", "الحرفي"),
            ("UNIQUE", "(customer, provider)", ""),
        ]),
        ("admin_logs", "سجل إجراءات المدير", [
            ("admin_id", "FK → users", "المدير"),
            ("action", "VARCHAR", "نوع الإجراء"),
            ("target_model / target_id", "VARCHAR", "الهدف"),
            ("details", "JSON", "تفاصيل"),
            ("ip_address", "IP", "عنوان IP"),
        ]),
    ]

    for name, desc, fields in tables_accounts:
        s.append(P(f"5.{name} — {desc}", h2))
        s.append(T([["الحقل", "النوع", "الوصف"]] + list(fields), [4 * cm, 3.5 * cm, 8.5 * cm]))
        s.append(Spacer(1, 0.2 * cm))
    s.append(PageBreak())

    # 6 services
    s.append(P("6. جداول الخدمات (services)", h1))
    services_tables = [
        ("service_categories", "تصنيفات الخدمات (سباكة، كهرباء...)", [
            ("slug", "VARCHAR unique", "معرّف URL"),
            ("name_ar / name_en", "VARCHAR", "الاسم"),
            ("icon / color", "VARCHAR", "واجهة العرض"),
            ("is_active", "BOOLEAN", "مفعّل"),
            ("sort_order", "SMALLINT", "ترتيب العرض"),
        ]),
        ("services", "الخدمات العامة ضمن التصنيف", [
            ("category_id", "FK", "التصنيف"),
            ("name_ar / name_en", "VARCHAR", "الاسم"),
            ("base_price", "DECIMAL", "سعر أساسي"),
            ("is_active", "BOOLEAN", ""),
        ]),
        ("provider_services", "عرض الحرفي للخدمة", [
            ("provider_id + service_id", "FK", "UNIQUE معاً"),
            ("offer_title_ar", "VARCHAR", "عنوان البطاقة للعميل"),
            ("price_subtitle", "VARCHAR", "سطر السعر الثانوي"),
            ("price", "DECIMAL", "السعر الرئيسي"),
            ("description", "TEXT", ""),
            ("is_active", "BOOLEAN", ""),
        ]),
        ("service_deletion_requests", "طلب حذف خدمة (موافقة المدير)", [
            ("provider_service_id", "FK", "الخدمة"),
            ("reason", "TEXT", "سبب الطلب"),
            ("status", "VARCHAR", "pending | approved | rejected"),
            ("reviewed_by_id", "FK users", "المدير"),
        ]),
        ("portfolio_images", "معرض أعمال الحرفي", [
            ("provider_id", "FK", ""),
            ("image", "FILE", "صورة"),
            ("caption", "VARCHAR", "وصف"),
        ]),
        ("promo_codes", "أكواد الخصم", [
            ("code", "VARCHAR unique", ""),
            ("discount_percent / discount_amount", "DECIMAL", ""),
            ("max_uses / used_count", "INT", ""),
            ("valid_from / valid_until", "DATETIME", ""),
        ]),
    ]
    for name, desc, fields in services_tables:
        s.append(P(f"{name} — {desc}", h2))
        s.append(T([["الحقل", "النوع", "الوصف"]] + list(fields), [4 * cm, 3.5 * cm, 8.5 * cm]))
        s.append(Spacer(1, 0.15 * cm))
    s.append(PageBreak())

    # 7 orders
    s.append(P("7. جداول الطلبات (orders)", h1))
    s.append(P("7.1 جدول orders", h2))
    s.append(T([
        ["الحقل", "النوع", "الوصف"],
        ["order_number", "VARCHAR unique", "رقم تلقائي"],
        ["customer_id", "FK customers", "العميل"],
        ["provider_id", "FK nullable", "الحرفي المُسند"],
        ["service_id", "FK PROTECT", "نوع الخدمة"],
        ["status", "VARCHAR", "انظر الجدول التالي"],
        ["title / description", "VARCHAR/TEXT", "تفاصيل الطلب"],
        ["address / city", "TEXT/VARCHAR", "الموقع"],
        ["scheduled_at", "DATETIME", "الموعد"],
        ["is_urgent", "BOOLEAN", "عاجل"],
        ["paint_type / paint_quality / area_sqm", "VARCHAR/DECIMAL", "خيارات الدهان"],
        ["estimated_price / final_price", "DECIMAL", "التقدير والنهائي"],
        ["platform_commission", "DECIMAL", "عمولة المنصة"],
        ["accepted_at / started_at / completed_at", "DATETIME", "مراحل التنفيذ"],
    ], [3.5 * cm, 3.5 * cm, 9 * cm]))
    s.append(Spacer(1, 0.3 * cm))
    s.append(P("7.2 حالات الطلب (status)", h2))
    s.append(T([
        ["القيمة", "العربية", "المعنى"],
        ["pending", "قيد الانتظار", "طلب جديد"],
        ["accepted", "مقبول", "قبل الحرفي"],
        ["in_progress", "قيد التنفيذ", "جاري العمل"],
        ["not_completed", "لم يكتمل", "لم يُنجز كاملاً"],
        ["completed", "مكتمل", "انتهى + دفع + تقييم"],
        ["cancelled", "ملغي", "إلغاء"],
        ["disputed", "نزاع", "نزاع"],
    ], [3.5 * cm, 3.5 * cm, 9 * cm]))
    s.append(Spacer(1, 0.3 * cm))
    s.append(P("7.3 جداول مرتبطة", h2))
    for name, fields in [
        ("order_images", [("order_id", "FK"), ("image", "FILE")]),
        ("order_offers", [("order_id", "FK"), ("provider_id", "FK"), ("price", "DECIMAL"), ("UNIQUE", "order+provider")]),
        ("ratings", [("order_id", "OneToOne"), ("score", "1-5"), ("punctuality/quality/communication", "SMALLINT")]),
        ("support_tickets", [("order_id", "FK nullable"), ("status", "open..closed")]),
    ]:
        s.append(P(name, h2))
        s.append(T([["الحقل", "النوع"]] + fields, [5 * cm, 11 * cm]))
    s.append(PageBreak())

    # 8 payments chat notifications
    s.append(P("8. المدفوعات والمحادثات والإشعارات", h1))
    s.append(T([
        ["الجدول", "الحقول الرئيسية", "العلاقات"],
        ["payments", "amount, commission, provider_payout, method, status", "OneToOne → orders"],
        ["provider_payouts", "amount, status, reference, paid_at", "FK → service_providers"],
        ["conversations", "order_id unique", "عميل + حرفي (users)"],
        ["messages", "content, attachment, is_read", "FK → conversations"],
        ["notifications", "type, title_ar, body_ar, data JSON", "FK → users"],
    ], [4 * cm, 6 * cm, 6 * cm]))
    s.append(PageBreak())

    # 9 workflow
    s.append(P("9. سير عمل الطلب وتأثيره على MySQL", h1))
    s.append(P(
        "1) إنشاء طلب: INSERT في orders بحالة pending أو in_progress عند الحجز المباشر مع provider_id. "
        "2) قبول الحرفي: UPDATE status=accepted, accepted_at. "
        "3) بدء التنفيذ: status=in_progress, started_at. "
        "4) الإكمال: status=completed, final_price, INSERT/UPDATE payments (completed), "
        "UPDATE service_providers.total_earnings. "
        "5) التقييم: INSERT ratings. "
        "6) التراجع من مكتمل: DELETE rating/payment، تعديل الأرباح، تغيير الحالة.",
        body,
    ))
    s.append(PageBreak())

    # 10 seed
    s.append(P("10. البيانات التجريبية (seed_data)", h1))
    s.append(T([
        ["الدور", "اسم المستخدم", "كلمة المرور"],
        ["مدير", "admin", "admin123456"],
        ["عميل", "customer1 … customer5", "test123456"],
        ["حرفي", "provider_plumber1, provider_electric1, …", "test123456"],
    ], [3 * cm, 5.5 * cm, 5.5 * cm]))
    s.append(P(
        "الأمر: python manage.py seed_data — أو تلقائياً في Docker. "
        "لإعادة تعبئة كاملة: python manage.py seed_data --fresh (يحذف البيانات التجريبية).",
        body,
    ))
    s.append(PageBreak())

    # 11 SQL
    s.append(P("11. أوامر SQL وصيانة MySQL", h1))
    sql_examples = [
        "SHOW DATABASES;",
        "USE khadamak;",
        "SHOW TABLES;",
        "SELECT id, username, role FROM users LIMIT 20;",
        "SELECT order_number, status, final_price FROM orders ORDER BY id DESC LIMIT 10;",
        "SELECT p.id, u.username, p.kyc_status, p.total_earnings FROM service_providers p JOIN users u ON p.user_id=u.id;",
        "SELECT COUNT(*) AS total_orders, status FROM orders GROUP BY status;",
    ]
    for q in sql_examples:
        s.append(P(q, mono))
        s.append(Spacer(1, 0.1 * cm))
    s.append(P("نسخ احتياطي:", h2))
    s.append(P(
        "docker compose -p khadamak exec mysql mysqldump -u khadamak -pkhadamak_secret khadamak > backup.sql",
        mono,
    ))
    s.append(P("استعادة:", h2))
    s.append(P(
        "docker compose -p khadamak exec -T mysql mysql -u khadamak -pkhadamak_secret khadamak < backup.sql",
        mono,
    ))
    s.append(PageBreak())

    # 12 docker
    s.append(P("12. Docker Compose", h1))
    s.append(T([
        ["الخدمة", "الصورة/البناء", "المنفذ"],
        ["mysql", "mysql:8.0", "3306"],
        ["redis", "redis:7-alpine", "6379"],
        ["backend", "backend/Dockerfile", "8000"],
        ["frontend", "nginx + React build", "8080→80"],
    ], [4 * cm, 5 * cm, 7 * cm]))
    s.append(P("التطبيق: http://localhost:8080 | COMPOSE_PROJECT_NAME=khadamak", body))
    s.append(PageBreak())

    # 13 API
    s.append(P("13. واجهات API الرئيسية", h1))
    s.append(T([
        ["المسار", "الوصف"],
        ["POST /api/auth/register/", "تسجيل"],
        ["POST /api/auth/login/", "JWT"],
        ["GET /api/services/marketplace/", "السوق للعملاء"],
        ["POST /api/orders/", "إنشاء طلب"],
        ["POST /api/orders/{id}/complete/", "إكمال الطلب"],
        ["GET /api/core/admin/dashboard/", "لوحة المدير"],
        ["GET /api/payments/provider/earnings/", "أرباح الحرفي"],
    ], [6 * cm, 10 * cm]))
    s.append(PageBreak())

    # 14 security
    s.append(P("14. الأمان والتوصيات", h1))
    for b in [
        "تغيير SECRET_KEY وكلمات مرور MySQL في الإنتاج.",
        "عدم تعريض منفذ 3306 للإنترنت العام.",
        "استخدام HTTPS أمام nginx.",
        "نسخ احتياطي دوري لمجلد volume mysql_data.",
        "فهرسة FK موجودة تلقائياً في Django؛ مراجعة EXPLAIN للاستعلامات البطيئة.",
    ]:
        s.append(P(f"• {b}", bullet))
    s.append(Spacer(1, 1 * cm))
    s.append(P("— نهاية التوثيق —", ParagraphStyle("End", parent=body, alignment=TA_CENTER)))

    return s


def main():
    font_path = find_font()
    font_name = "KhadamakAR"
    pdfmetrics.registerFont(TTFont(font_name, str(font_path)))

    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title="Khadamak Documentation",
        author="Khadamak Project",
    )
    story = build_story(font_name)
    doc.build(story)
    import shutil
    shutil.copy2(OUTPUT_PDF, OUTPUT_PDF_AR)
    print(f"PDF created: {OUTPUT_PDF}")
    print(f"PDF (Arabic name): {OUTPUT_PDF_AR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
