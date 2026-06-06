# Khadamak Database — ER Diagram Guide

## Quick files (ready to use)

| File | Tool |
|------|------|
| `docs/khadamak.schema.dbml` | [dbdiagram.io](https://dbdiagram.io) → Import DBML |
| `docs/khadamak_er.mmd` | [Mermaid Live](https://mermaid.live) or GitHub / VS Code |

---

## Terminal commands

### 1) Django — list all tables

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python manage.py dbshell
```

SQLite:

```sql
.tables
.schema orders
.quit
```

---

### 2) Export SQL schema (SQLite)

```powershell
cd backend
sqlite3 db.sqlite3 .schema > ..\docs\schema_export.sql
```

---

### 3) Django Extensions — PNG/PDF ER diagram (recommended)

```powershell
cd backend
.\venv\Scripts\pip install django-extensions pydotplus
```

Add to `config/settings.py` → `INSTALLED_APPS`:

```python
'django_extensions',
```

Generate diagram:

```powershell
python manage.py graph_models accounts services orders chat notifications payments -o ..\docs\khadamak_er.png --arrow-shape normal
python manage.py graph_models -a -o ..\docs\khadamak_er_full.png
```

PDF:

```powershell
python manage.py graph_models accounts services orders chat notifications payments -g -o ..\docs\khadamak_er.pdf
```

> Requires [Graphviz](https://graphviz.org/download/) installed on Windows and in PATH.

---

### 4) MySQL — export schema (production)

```powershell
mysqldump -u khadamak -p --no-data khadamak > docs\mysql_schema.sql
```

---

### 5) Show model fields in terminal

```powershell
python manage.py inspectdb > ..\docs\inspectdb_output.py
```

---

## dbdiagram.io (no install)

1. Open https://dbdiagram.io/d
2. **Import** → paste content of `docs/khadamak.schema.dbml`
3. Click **Export** → PNG / PDF / SQL

---

## Mermaid (documentation / reports)

1. Open https://mermaid.live
2. Paste content of `docs/khadamak_er.mmd`
3. Export as PNG or SVG

Or in Markdown:

````markdown
```mermaid
(paste from khadamak_er.mmd)
```
````

---

## AI prompt (copy & paste to generate / refine ER diagram)

```
Create a professional Entity-Relationship (ER) diagram for a marketplace app called "Khadamak" (خدّامك).

Database: MySQL / Django ORM
Style: Chen or Crow's Foot notation, grouped by module

ENTITIES AND RELATIONSHIPS:

1) ACCOUNTS
- users (PK id): username, email, role [customer|provider|admin], phone, avatar, is_verified
- customers (PK id, FK user_id UNIQUE): city, address, lat/lng, referral_code, loyalty_points, FK referred_by_id → customers
- service_providers (PK id, FK user_id UNIQUE): kyc_status, hourly_rate, work_city, ratings, badge_tier, banned
- provider_availability (FK provider_id): day_of_week, start_time, end_time
- favorite_providers (FK customer_id, FK provider_id) UNIQUE pair
- admin_logs (FK admin_id → users)

2) SERVICES
- service_categories (PK id, slug UNIQUE): name_ar, name_en, icon, color
- services (FK category_id): name_ar, base_price
- provider_services (FK provider_id, FK service_id, price) UNIQUE pair
- portfolio_images (FK provider_id)
- promo_codes (code UNIQUE): discount_percent, valid_from/until

3) ORDERS
- orders (FK customer_id, FK provider_id nullable, FK service_id, FK promo_code_id nullable): order_number UNIQUE, status, paint_type, paint_quality, area_sqm, prices, timestamps
- order_images (FK order_id)
- order_offers (FK order_id, FK provider_id) bidding
- ratings (FK order_id UNIQUE, FK customer_id, FK provider_id): score 1-5, punctuality, quality, communication
- support_tickets (FK user_id, FK order_id nullable)

4) PAYMENTS
- payments (FK order_id UNIQUE): amount, commission, provider_payout, method, status
- provider_payouts (FK provider_id)

5) CHAT
- conversations (FK order_id UNIQUE, FK customer_id → users, FK provider_id → users)
- messages (FK conversation_id, FK sender_id → users)

6) NOTIFICATIONS
- notifications (FK user_id): type, title_ar/en, body_ar/en, is_read, data JSON

Output: Mermaid erDiagram code + short explanation of each relationship cardinality (1:1, 1:N, N:M).
Use Arabic labels for entity descriptions in a legend table.
```

---

## Table list (21 application tables)

| # | Table | Description |
|---|--------|-------------|
| 1 | `users` | All accounts |
| 2 | `customers` | Customer profile |
| 3 | `service_providers` | Provider profile + KYC |
| 4 | `provider_availability` | Weekly schedule |
| 5 | `favorite_providers` | Customer favorites |
| 6 | `admin_logs` | Admin audit |
| 7 | `service_categories` | Trade categories (124+) |
| 8 | `services` | Services per category |
| 9 | `provider_services` | Provider pricing |
| 10 | `portfolio_images` | Work gallery |
| 11 | `promo_codes` | Discount codes |
| 12 | `orders` | Service requests |
| 13 | `order_images` | Order photos |
| 14 | `order_offers` | Provider bids |
| 15 | `ratings` | Reviews |
| 16 | `support_tickets` | Support |
| 17 | `payments` | Order payment |
| 18 | `provider_payouts` | Provider withdrawals |
| 19 | `conversations` | Chat per order |
| 20 | `messages` | Chat messages |
| 21 | `notifications` | Push/in-app alerts |

Plus Django system tables: `auth_*`, `django_*`, `token_blacklist_*`.

---

## Relationship summary

```
users 1──1 customers
users 1──1 service_providers
users 1──N notifications, messages, support_tickets, admin_logs
users 1──N orders (cancelled_by, optional)

customers 1──N orders, ratings, favorite_providers
customers 0──1 customers (referred_by self-reference)

service_providers 1──N orders, provider_services, portfolio_images,
                    provider_availability, order_offers, ratings, payouts
service_providers N──M customers (via favorite_providers)

service_categories 1──N services
services 1──N orders, provider_services

promo_codes 1──N orders (optional FK)

orders 0──1 payment, rating, conversation (created when applicable)
orders 1──N order_images, order_offers, support_tickets
orders N──1 customer, service; N──0..1 provider, promo_code

conversations 1──1 order
conversations N──1 users (customer user + provider user)
conversations 1──N messages
```
