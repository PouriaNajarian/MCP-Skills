---
name: ecom-compliance-audit
description: Skill for compliance with GDPR, CCPA, Google Merchant Center, and Facebook/Meta regulations
---

# Skill: compliance-audit

## Overview

Ensure ecommerce platform compliance with privacy regulations and platform policies.

## GDPR (EU)

### Requirements
1. **Cookie Consent**: Granular consent for analytics, marketing, functional cookies
2. **Data Subject Rights**:
   - Right to access (data export)
   - Right to rectification
   - Right to erasure ("right to be forgotten")
   - Right to data portability
   - Right to object to processing
3. **Privacy Policy**: Clear, accessible, covers all data processing
4. **Data Processing Records**: Log what data is collected, why, who accesses it
5. **Breach Notification**: 72-hour notification requirement

### Implementation
```typescript
// Cookie consent categories
type CookieCategory = 'necessary' | 'analytics' | 'marketing' | 'functional';

// Consent storage in D1
CREATE TABLE cookie_consents (
  id TEXT PRIMARY KEY,
  user_id TEXT,
  session_id TEXT NOT NULL,
  categories TEXT NOT NULL, -- JSON array of CookieCategory
  version TEXT NOT NULL, -- privacy policy version
  created_at TEXT DEFAULT (datetime('now'))
);

// GDPR data export endpoint
GET /api/gdpr/export → returns JSON of all user data
// GDPR deletion endpoint
DELETE /api/gdpr/erase → removes all user data
```

## CCPA (California)

### Requirements
1. **Notice at Collection**: What data is collected and why
2. **Right to Know**: Request disclosure of data collected
3. **Right to Delete**: Request deletion of personal info
4. **Right to Opt-Out**: "Do Not Sell My Personal Information"
5. **Right to Non-Discrimination**: Equal service regardless of privacy choices

### Implementation
```typescript
// CCPA opt-out endpoint
POST /api/ccpa/opt-out → marks user as opted out of data selling
// CCPA deletion endpoint
DELETE /api/ccpa/delete → deletes user data
// "Do Not Sell My Info" link in footer
```

## Google Merchant Center

### Requirements
1. **Product Feed**: XML or CSV feed with all required attributes
2. **Shipping Settings**: Accurate shipping rates and times
3. **Tax Settings**: Accurate tax configuration
4. **Return Policy**: Clear return policy page
5. **Product Policies**: No prohibited/restricted items

### Product Feed Format (XML)
```xml
<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0">
  <channel>
    <item>
      <g:id>PRODUCT_ID</g:id>
      <g:title>Product Title</g:title>
      <g:description>Product Description</g:description>
      <g:link>https://example.com/product/slug</g:link>
      <g:image_link>https://example.com/image.jpg</g:image_link>
      <g:price>29.99 USD</g:price>
      <g:availability>in stock</g:availability>
      <g:brand>Brand Name</g:brand>
      <g:condition>new</g:condition>
      <g:google_product_category>Apparel & Accessories</g:google_product_category>
    </item>
  </channel>
</rss>
```

### Implementation
- `GET /api/feed/google-merchant` → XML product feed
- Submit feed URL in Google Merchant Center
- Set up scheduled fetch (daily)

## Facebook/Meta Compliance

### Facebook Pixel
```tsx
// Only load Pixel after marketing consent
import { useCookieConsent } from '@/hooks/use-cookie-consent';

function FacebookPixel() {
  const { hasConsent } = useCookieConsent('marketing');
  
  useEffect(() => {
    if (!hasConsent) return;
    // Initialize Facebook Pixel
    fbq('init', process.env.NEXT_PUBLIC_FB_PIXEL_ID);
    fbq('track', 'PageView');
  }, [hasConsent]);
  
  return null;
}
```

### Meta Conversions API (CAPI)
```typescript
// Server-side event tracking (works without Pixel)
POST /api/meta/conversions {
  event_name: 'Purchase',
  event_time: Math.floor(Date.now() / 1000),
  user_data: {
    email: hashedEmail,
    phone: hashedPhone,
  },
  custom_data: {
    currency: 'USD',
    value: 29.99,
    content_ids: ['PRODUCT_ID'],
    content_type: 'product',
  }
}

// Limited Data Use for California users
if (user.ccpaOptOut) {
  event_data_processing_options: 'LDU';
  data_processing_options_country: 1; // US
  data_processing_options_state: 1000; // California
}
```

## Privacy Policy Required Sections

1. **Information We Collect**: Personal data, usage data, cookies
2. **How We Use Your Information**: Order processing, communication, marketing
3. **Legal Basis for Processing**: Consent, contract, legitimate interest
4. **Data Sharing**: Payment processors, shipping providers, analytics
5. **Data Retention**: How long data is kept
6. **Your Rights**: Access, rectification, erasure, portability, objection
7. **Cookie Policy**: Categories, purpose, duration, how to manage
8. **Contact Information**: Data Protection Officer contact
9. **Updates**: How policy changes are communicated

## Compliance Checklist

- [ ] Cookie consent banner with granular controls
- [ ] Privacy policy page (GDPR/CCPA compliant)
- [ ] Terms of service page
- [ ] Data export endpoint (GDPR)
- [ ] Data deletion endpoint (GDPR/CCPA)
- [ ] CCPA opt-out endpoint
- [ ] "Do Not Sell My Info" link in footer
- [ ] Facebook Pixel with consent gating
- [ ] Meta Conversions API (server-side)
- [ ] Google Merchant Center product feed
- [ ] Shipping and tax configuration
- [ ] Return policy page
- [ ] Cookie consent stored in D1
- [ ] Audit log for consent changes
- [ ] Data retention policy implemented

## 2-Minute Timeout Fallback

> If a CLI agent using this skill produces no output for 2 minutes, Cascade takes over. See AGENTS.md.

## 3-Minute Idle → Switch to Parallel Task

> If blocked or idle for 3 minutes, start another task simultaneously. Never sit idle. See AGENTS.md.
