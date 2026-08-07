---
name: ecom-ecommerce-setup
description: Skill for setting up ecommerce features on Cloudflare Workers + Next.js + D1
---

# Skill: ecommerce-setup

## Overview

Set up full ecommerce functionality using Cloudflare D1, Hono API, Next.js App Router, and shadcn/ui.

## Cloudflare Free Tier Limits

| Resource | Free Limit | Ecommerce Usage |
|----------|-----------|-----------------|
| Workers | 100K req/day | API backend |
| D1 | 5GB, 5M reads/day | Products, orders, users |
| KV | 1GB, 100K reads/day | Cart cache, sessions |
| R2 | 10GB | Product images |
| Pages | Unlimited static | Next.js storefront |

## D1 Schema for Ecommerce

### Products Table
```sql
CREATE TABLE products (
  id TEXT PRIMARY KEY,
  slug TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  description TEXT,
  price INTEGER NOT NULL, -- store in cents
  compare_at_price INTEGER,
  sku TEXT,
  barcode TEXT,
  weight INTEGER,
  status TEXT DEFAULT 'draft', -- draft, active, archived
  category_id TEXT,
  images TEXT, -- JSON array of R2 URLs
  seo_title TEXT,
  seo_description TEXT,
  created_at TEXT DEFAULT (datetime('now')),
  updated_at TEXT DEFAULT (datetime('now'))
);
```

### Categories Table
```sql
CREATE TABLE categories (
  id TEXT PRIMARY KEY,
  slug TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  description TEXT,
  parent_id TEXT,
  image TEXT,
  sort_order INTEGER DEFAULT 0
);
```

### Cart Items Table
```sql
CREATE TABLE cart_items (
  id TEXT PRIMARY KEY,
  user_id TEXT,
  session_id TEXT,
  product_id TEXT NOT NULL,
  variant_id TEXT,
  quantity INTEGER NOT NULL DEFAULT 1,
  created_at TEXT DEFAULT (datetime('now'))
);
```

### Orders Table
```sql
CREATE TABLE orders (
  id TEXT PRIMARY KEY,
  user_id TEXT,
  order_number TEXT UNIQUE NOT NULL,
  status TEXT DEFAULT 'pending', -- pending, paid, fulfilled, cancelled, refunded
  total INTEGER NOT NULL, -- cents
  subtotal INTEGER NOT NULL,
  shipping INTEGER DEFAULT 0,
  tax INTEGER DEFAULT 0,
  currency TEXT DEFAULT 'USD',
  shipping_address TEXT, -- JSON
  billing_address TEXT, -- JSON
  payment_status TEXT DEFAULT 'unpaid',
  fulfillment_status TEXT DEFAULT 'unfulfilled',
  created_at TEXT DEFAULT (datetime('now')),
  updated_at TEXT DEFAULT (datetime('now'))
);
```

## shadcn/ui Components for Ecommerce

Install: `npx shadcn@latest init`

Key components:
- `Button` — Add to cart, checkout
- `Card` — Product cards
- `Dialog` — Quick view, cart drawer
- `Sheet` — Cart sidebar
- `Form` — Checkout form
- `Input` — Search, quantity
- `Select` — Variant selection
- `Table` — Order history, admin
- `Tabs` — Product details
- `Toast` — Add to cart confirmation
- `Carousel` — Product images, recommendations
- `Badge` — Sale tags, stock status
- `Separator` — Section dividers
- `Skeleton` — Loading states

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/products` | List products (paginated, filtered) |
| GET | `/api/products/:slug` | Get product by slug |
| POST | `/api/products` | Create product (admin) |
| PUT | `/api/products/:id` | Update product (admin) |
| DELETE | `/api/products/:id` | Delete product (admin) |
| GET | `/api/categories` | List categories |
| GET | `/api/cart` | Get current user's cart |
| POST | `/api/cart/items` | Add item to cart |
| PUT | `/api/cart/items/:id` | Update cart item quantity |
| DELETE | `/api/cart/items/:id` | Remove cart item |
| POST | `/api/checkout` | Create order from cart |
| GET | `/api/orders` | List user's orders |
| GET | `/api/orders/:id` | Get order details |
| GET | `/api/inventory/:productId` | Get stock level |
| PUT | `/api/inventory/:productId` | Update stock (admin) |
| POST | `/api/reviews` | Submit product review |
| GET | `/api/reviews?productId=:id` | List reviews for product |

## Payment Integration (Free Tier)

### Stripe (recommended)
- No monthly fee, pay per transaction (2.9% + 30¢)
- Stripe Checkout for hosted payment page
- Webhooks for payment confirmation

### PayPal
- No monthly fee, pay per transaction (3.49% + fixed fee)
- PayPal Checkout SDK
- IPN/webhooks for payment confirmation

## 2-Minute Timeout Fallback

> If a CLI agent using this skill produces no output for 2 minutes, Cascade takes over. See AGENTS.md.

## 3-Minute Idle → Switch to Parallel Task

> If blocked or idle for 3 minutes, start another task simultaneously. Never sit idle. See AGENTS.md.
