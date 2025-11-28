# Cliffline E‑commerce Website — Engineering Design Document (EDD)

## 2.1 Overview & Objectives
Translate BRD into an implementable architecture and plan. Focus on modularity, maintainability, and security.

## 2.2 High‑level Architecture
- **Client:** React (or Next.js) single page app (server‑side rendering where beneficial) — mobile‑first UI.
- **Backend API:** RESTful API (or GraphQL) built with Node.js + Express (or Django/Rails) for product, cart, order, auth.
- **Database:** Relational DB (Postgres) for product, orders, users; Redis for caching & session store.
- **Storage:** Object storage (S3 / S3‑compatible) for images.
- **Payments:** External payment gateway (e.g., Stripe/Razorpay/PayPal) via API.
- **Hosting:** Cloud provider (AWS/GCP/Heroku/Vercel) with CDN (CloudFront/Cloudflare).
- **Email:** Transactional email via provider (SendGrid, Amazon SES, or equivalent).

Diagram (textual):
```
[Browser] <-> [CDN] <-> [Frontend (SSR/static assets)]
                 <-> [API Gateway] <-> [Backend services]
                                         |- DB (Postgres)
                                         |- Redis
                                         |- Object Storage (S3)
                                         |- External: Payment, Email, Shipping
```

## 2.3 Data Model (simplified)
- **User**: id, name, email, hashed_password, phone, created_at
- **Address**: id, user_id, line1, line2, city, state, postal_code, country
- **Product**: id, sku, title, description, price, sale_price, currency, category_id, weight, height, width, depth, stock, images[]
- **Category**: id, name, parent_id
- **CartItem**: id, user_id/session_id, product_id, qty, price
- **Order**: id, user_id, total_amount, tax, shipping_amount, status, payment_id, created_at
- **OrderItem**: id, order_id, product_id, qty, unit_price
- **Promotion**: id, code, discount_type, value, expires_at, usage_limit

## 2.4 API Endpoints (examples)
- `GET /api/products` — list (supports filters & pagination)
- `GET /api/products/:id` — product details
- `POST /api/cart` — add item
- `GET /api/cart` — fetch cart
- `POST /api/checkout` — create order
- `POST /api/payments/verify` — webhook/verify
- `POST /api/auth/login`, `POST /api/auth/register`, `GET /api/auth/me`
- `GET /api/admin/orders`, `PUT /api/admin/orders/:id/status`, `POST /api/admin/products`

## 2.5 Key Components & Responsibilities
- **Frontend (Next.js/React):** routing, product browsing, cart, checkout, account pages, SEO meta, SSR for product pages.
- **Backend Service:** business logic (pricing, promotions), stock control, order processing, payment orchestration, email triggers.
- **Worker / Background Jobs:** send emails, process payment webhooks, update inventory, generate reports.
- **Admin UI:** product & order management (can be part of same frontend behind auth).

## 2.6 Security Considerations
- Use HTTPS everywhere (HSTS).
- Rely on payment gateway for card handling (no card storage unless using vaulting via gateway).
- Hash passwords (bcrypt/argon2) and use JWT or secure session cookies with CSRF protection.
- Rate limit critical endpoints and protect admin routes with 2FA or IP restriction.
- Validate & sanitize all user input to prevent XSS/SQL injection.

## 2.7 Performance & Scalability
- Serve static assets via CDN and optimize images (responsive srcset, webp).
- Cache product lists & category pages in Redis / CDN. Invalidate cache on product update.
- Use database indexes on product search fields and order lookups.
- Design background workers for non‑blocking tasks (email, reporting, inventory sync).

## 2.8 Logging & Monitoring
- Centralized logs (Logstash/Cloud provider logging) for backend and front end errors.
- Metrics: uptime, error rate, payment success rate, cart abandonment.
- Alerts for high error rate, payment gateway failures, low stock.

## 2.9 Testing Strategy
- Unit tests for business logic (pricing, tax calculation).
- Integration tests for API endpoints, including payment sandbox.
- E2E tests for core flows (browse → cart → checkout) using Playwright or Cypress.
- Accessibility checks and performance budgets.

## 2.10 Deployment & CI/CD
- Git-based workflows (main, develop), PR reviews.
- CI runs tests, linting, and builds artifacts.
- CD: automatic deploy to staging on merge, manual gated deploy to production.
- Zero‑downtime deployments using rolling updates or blue/green where available.

## 2.11 Operational Runbook (critical flows)
- How to handle failed payments: retry logic, inform user & customer support.
- Refunds & cancellations: admin flow and how to reverse inventory.
- Outage SOP: fail open storefront to maintenance page and notify stakeholders.
