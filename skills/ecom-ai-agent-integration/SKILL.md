---
name: ecom-ai-agent-integration
description: Skill for integrating AI agents using Cloudflare Workers AI (free tier)
---

# Skill: ai-agent-integration

## Overview

Integrate AI-powered features into the ecommerce platform using Cloudflare Workers AI free tier models.

## Cloudflare Workers AI Configuration

### wrangler.toml
```toml
[ai]
binding = "AI"
```

### Using Workers AI in Hono
```typescript
import { Hono } from 'hono';

const app = new Hono<{ Bindings: { AI: Ai } }>();

app.post('/api/ai/chat', async (c) => {
  const { messages } = await c.req.json();
  const response = await c.env.AI.run('@cf/meta/llama-3.1-8b-instruct', {
    messages: [
      { role: 'system', content: 'You are a helpful ecommerce support agent...' },
      ...messages,
    ],
  });
  return c.json({ response });
});
```

## Available Free Tier Models

| Model | ID | Purpose | Context |
|-------|----|---------|---------| 
| Llama 3.1 8B Instruct | `@cf/meta/llama-3.1-8b-instruct` | Chatbot, text generation | 128K |
| BGE Base EN v1.5 | `@cf/baai/bge-base-en-v1.5` | Embeddings (search, recommendations) | 512 |
| DistilBERT SST-2 | `@cf/huggingface/distilbert-sst-2-int8` | Sentiment analysis | 512 |
| ResNet-50 | `@cf/resnet-50` | Image classification | — |
| Whisper | `@cf/openai/whisper-tiny-en` | Audio transcription | — |

## Product Recommendations

### Embedding Generation
```typescript
// Generate embedding for a product
async function generateProductEmbedding(product: Product, ai: Ai): Promise<number[]> {
  const text = `${product.name} ${product.description} ${product.category}`;
  const response = await ai.run('@cf/baai/bge-base-en-v1.5', { text });
  return response.data[0];
}

// Store in D1
await db.insert(productEmbeddings).values({
  productId: product.id,
  embedding: JSON.stringify(embedding),
  model: 'bge-base-en-v1.5',
  createdAt: new Date().toISOString(),
});
```

### Recommendation Query
```typescript
// Get recommendations based on user's browsing history
async function getRecommendations(userId: string, ai: Ai, kv: KVNamespace) {
  // Check KV cache first
  const cached = await kv.get(`recs:${userId}`);
  if (cached) return JSON.parse(cached);

  // Get user's recently viewed products
  const viewed = await db.select().from(pageViews)
    .where(eq(pageViews.userId, userId)).limit(10);

  // Get embeddings for viewed products
  const embeddings = await db.select().from(productEmbeddings)
    .where(inArray(productEmbeddings.productId, viewed.map(v => v.productId)));

  // Average embedding
  const avgEmbedding = averageEmbeddings(embeddings.map(e => JSON.parse(e.embedding)));

  // Find similar products
  const allEmbeddings = await db.select().from(productEmbeddings);
  const scored = allEmbeddings.map(e => ({
    productId: e.productId,
    score: cosineSimilarity(avgEmbedding, JSON.parse(e.embedding)),
  }));

  const top = scored.sort((a, b) => b.score - a.score).slice(0, 5);

  // Cache in KV for 1 hour
  await kv.put(`recs:${userId}`, JSON.stringify(top), { expirationTtl: 3600 });

  return top;
}
```

## Customer Support Chatbot

### System Prompt Template
```
You are a helpful customer support agent for {STORE_NAME}.
Store policies:
- Returns: 30-day return policy, items must be unused
- Shipping: Free shipping over $50, 3-5 business days
- Support hours: 24/7 via chat, 9-5 EST via email

User context:
- Name: {USER_NAME}
- Recent orders: {RECENT_ORDERS}
- Cart items: {CART_ITEMS}

Instructions:
- Be concise and friendly
- Answer questions about products, orders, shipping, returns
- If you don't know something, offer to connect to human support
- Never make up policies or prices
```

### Streaming Response (SSE)
```typescript
app.post('/api/ai/chat', async (c) => {
  const { messages, context } = await c.req.json();
  
  const stream = new ReadableStream({
    async start(controller) {
      const response = await c.env.AI.run('@cf/meta/llama-3.1-8b-instruct', {
        messages: [
          { role: 'system', content: buildSystemPrompt(context) },
          ...messages,
        ],
        stream: true,
      });

      for await (const chunk of response) {
        controller.enqueue(new TextEncoder().encode(`data: ${JSON.stringify(chunk)}\n\n`));
      }
      controller.close();
    },
  });

  return new Response(stream, {
    headers: { 'Content-Type': 'text/event-stream' },
  });
});
```

## Smart Search

### Semantic Search
```typescript
app.post('/api/ai/search', async (c) => {
  const { query } = await c.req.json();
  
  // Embed the search query
  const queryEmbedding = await c.env.AI.run('@cf/baai/bge-base-en-v1.5', { text: query });
  
  // Get all product embeddings from D1
  const products = await db.select().from(productEmbeddings);
  
  // Score by cosine similarity
  const results = products.map(p => ({
    productId: p.productId,
    score: cosineSimilarity(queryEmbedding.data[0], JSON.parse(p.embedding)),
  })).sort((a, b) => b.score - a.score).slice(0, 20);
  
  return c.json({ results });
});
```

### Natural Language Filter
```typescript
// "show me red shoes under $50" → structured query
async function parseNaturalLanguageFilter(query: string, ai: Ai) {
  const response = await ai.run('@cf/meta/llama-3.1-8b-instruct', {
    messages: [
      { role: 'system', content: 'Extract product filters from user query. Return JSON with: color, category, maxPrice, minPrice, size, brand.' },
      { role: 'user', content: query },
    ],
  });
  return JSON.parse(response.response);
}
```

## Inventory Forecasting

### Simple Time Series Forecast
```typescript
async function forecastDemand(productId: string): Promise<{ predicted: number; confidence: number }> {
  // Get last 90 days of order items
  const history = await db.select().from(orderItems)
    .where(eq(orderItems.productId, productId))
    .innerJoin(orders, eq(orderItems.orderId, orders.id))
    .where(gte(orders.createdAt, ninetyDaysAgo));

  // Simple moving average with seasonal adjustment
  const dailyAverages = groupByDay(history);
  const trend = calculateTrend(dailyAverages);
  const seasonal = calculateSeasonality(dailyAverages);
  
  return {
    predicted: Math.round(trend * seasonal),
    confidence: calculateConfidence(dailyAverages),
  };
}
```

## Rate Limiting

```typescript
// 10 AI requests per minute per user
const aiRateLimit = rateLimit({
  windowMs: 60_000,
  max: 10,
  message: 'AI request limit reached. Please wait a minute.',
});

app.use('/api/ai/*', aiRateLimit);
```

## D1 Schema for AI

```sql
CREATE TABLE product_embeddings (
  id TEXT PRIMARY KEY,
  product_id TEXT NOT NULL,
  embedding TEXT NOT NULL, -- JSON array of floats
  model TEXT NOT NULL,
  created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE chat_sessions (
  id TEXT PRIMARY KEY,
  user_id TEXT,
  messages TEXT NOT NULL, -- JSON array
  context TEXT, -- JSON
  created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE search_queries (
  id TEXT PRIMARY KEY,
  query TEXT NOT NULL,
  results TEXT, -- JSON array of product IDs
  user_id TEXT,
  created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE ai_recommendations (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  product_id TEXT NOT NULL,
  score REAL NOT NULL,
  reason TEXT,
  created_at TEXT DEFAULT (datetime('now'))
);
```

## 2-Minute Timeout Fallback

> If a CLI agent using this skill produces no output for 2 minutes, Cascade takes over. See AGENTS.md.

## 3-Minute Idle → Switch to Parallel Task

> If blocked or idle for 3 minutes, start another task simultaneously. Never sit idle. See AGENTS.md.
