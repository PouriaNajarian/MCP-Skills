---
name: ecom-seo-optimization
description: Skill for SEO optimization following Google best practices
---

# Skill: seo-optimization

## Overview

Optimize ecommerce site for search engines using Schema.org structured data, sitemaps, meta tags, and Core Web Vitals.

## Schema.org Structured Data

### Product Page
```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "Product Name",
  "description": "Product description",
  "image": ["https://example.com/image.jpg"],
  "sku": "SKU123",
  "brand": { "@type": "Brand", "name": "Brand" },
  "offers": {
    "@type": "Offer",
    "url": "https://example.com/product/slug",
    "priceCurrency": "USD",
    "price": "29.99",
    "availability": "https://schema.org/InStock"
  },
  "aggregateRating": {
    "@type": "AggregateRating",
    "ratingValue": "4.5",
    "reviewCount": "42"
  }
}
```

### BreadcrumbList
```json
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "Home", "item": "/" },
    { "@type": "ListItem", "position": 2, "name": "Shop", "item": "/shop" },
    { "@type": "ListItem", "position": 3, "name": "Product", "item": "/product/slug" }
  ]
}
```

### Organization
```json
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "Store Name",
  "url": "https://example.com",
  "logo": "https://example.com/logo.png",
  "sameAs": ["https://facebook.com/...", "https://twitter.com/..."]
}
```

## Next.js Metadata API

```tsx
import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'Product Name — Store Name',
  description: 'Product description for SEO',
  openGraph: {
    title: 'Product Name',
    description: 'Product description',
    images: [{ url: '/og-image.jpg', width: 1200, height: 630 }],
    type: 'website',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Product Name',
    description: 'Product description',
    images: ['/og-image.jpg'],
  },
  alternates: { canonical: '/product/slug' },
  robots: { index: true, follow: true },
};
```

## Sitemap (Next.js App Router)

```ts
// app/sitemap.ts
import type { MetadataRoute } from 'next';

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const products = await getAllProducts();
  const productUrls = products.map(p => ({
    url: `https://example.com/product/${p.slug}`,
    lastModified: p.updatedAt,
    changeFrequency: 'weekly' as const,
    priority: 0.8,
  }));
  return [
    { url: 'https://example.com', lastModified: new Date(), changeFrequency: 'daily', priority: 1 },
    { url: 'https://example.com/shop', lastModified: new Date(), changeFrequency: 'daily', priority: 0.9 },
    ...productUrls,
  ];
}
```

## robots.txt (Next.js App Router)

```ts
// app/robots.ts
import type { MetadataRoute } from 'next';

export default function robots(): MetadataRoute.Robots {
  return {
    rules: [
      { userAgent: '*', allow: '/', disallow: ['/cart', '/checkout', '/account', '/api/'] },
      { userAgent: 'GPTBot', allow: '/' },
      { userAgent: 'Googlebot', allow: '/' },
    ],
    sitemap: 'https://example.com/sitemap.xml',
  };
}
```

## Core Web Vitals Targets

| Metric | Target | Optimization |
|--------|--------|-------------|
| LCP | <2.5s | Optimize hero images, preload critical CSS, use next/image |
| FID | <100ms | Code splitting, defer non-critical JS, reduce bundle size |
| CLS | <0.1 | Set image dimensions, reserve ad space, avoid layout shifts |
| INP | <200ms | Minimize main thread work, use web workers |

## SEO Checklist

- [ ] Title tags (50-60 chars, unique per page)
- [ ] Meta descriptions (150-160 chars, unique per page)
- [ ] H1 tag (one per page, includes target keyword)
- [ ] Image alt text (descriptive, includes keywords)
- [ ] Canonical URLs (prevent duplicate content)
- [ ] Open Graph tags (title, description, image, url)
- [ ] Twitter Card tags
- [ ] Schema.org structured data (Product, Breadcrumb, Organization)
- [ ] XML sitemap (submitted to Google Search Console)
- [ ] robots.txt (blocks private pages, allows product pages)
- [ ] Semantic HTML (article, nav, footer, aside, section)
- [ ] Mobile-friendly (responsive, viewport meta)
- [ ] Page speed (Lighthouse score >=90)
- [ ] Internal linking (breadcrumb navigation, related products)
- [ ] URL structure (clean, keyword-rich, no query params)

## 2-Minute Timeout Fallback

> If a CLI agent using this skill produces no output for 2 minutes, Cascade takes over. See AGENTS.md.

## 3-Minute Idle → Switch to Parallel Task

> If blocked or idle for 3 minutes, start another task simultaneously. Never sit idle. See AGENTS.md.
