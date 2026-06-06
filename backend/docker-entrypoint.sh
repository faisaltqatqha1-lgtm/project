#!/bin/sh
set -e

echo "==> بدء تشغيل خادم خدّامك..."

if [ "$DB_ENGINE" = "mysql" ]; then
  echo "==> انتظار جاهزية MySQL على ${DB_HOST:-mysql}:${DB_PORT:-3306}..."
  python << 'PY'
import os, socket, time
host = os.environ.get("DB_HOST", "mysql")
port = int(os.environ.get("DB_PORT", "3306"))
for i in range(60):
    try:
        s = socket.create_connection((host, port), timeout=2)
        s.close()
        print("قاعدة البيانات جاهزة.")
        break
    except OSError:
        time.sleep(2)
else:
    raise SystemExit("انتهت مهلة انتظار MySQL.")
PY
fi

echo "==> تطبيق ترحيلات قاعدة البيانات..."
python manage.py migrate --noinput

echo "==> تعبئة بيانات تجريبية (مع تخطي المكرر)..."
python manage.py seed_data || true

echo "==> تجميع ملفات لوحة الإدارة والتصميم..."
python manage.py collectstatic --noinput --clear

echo "==> تشغيل التطبيق: $*"
exec "$@"
