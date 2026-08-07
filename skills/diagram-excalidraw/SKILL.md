---
name: diagram-excalidraw
description: Create Excalidraw diagrams — hand-drawn style presentations, whiteboard sessions, informal architecture sketches. Use for presentations and collaborative design.
---

# Excalidraw Diagrams Skill

## Purpose
Create hand-drawn style diagrams using Excalidraw JSON format. Use for presentations, whiteboard sessions, and informal architecture sketches that need a personal touch.

## When to Use
- Presentation slides with hand-drawn aesthetic
- Whiteboard-style architecture sketches
- Informal design discussions
- When a "human" touch is preferred over polished diagrams
- Collaborative design sessions

## Trigger Phrases
- "excalidraw"
- "hand-drawn diagram"
- "whiteboard diagram"
- "sketch architecture"
- "presentation diagram"

## JSON Format
Excalidraw uses a JSON format with elements array:

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "https://excalidraw.com",
  "elements": [
    {
      "type": "rectangle",
      "x": 100,
      "y": 100,
      "width": 200,
      "height": 80,
      "strokeColor": "#1e293b",
      "backgroundColor": "#dbeafe",
      "fillStyle": "solid",
      "strokeWidth": 2,
      "roughness": 1,
      "text": "Storefront"
    },
    {
      "type": "arrow",
      "x": 300,
      "y": 140,
      "width": 100,
      "height": 0,
      "strokeColor": "#1e293b",
      "strokeWidth": 2,
      "roughness": 1
    }
  ]
}
```

## Best Practices
- Use `roughness: 1` for hand-drawn feel, `roughness: 0` for clean
- Color-code components: frontend (blue), backend (yellow), data (green)
- Use arrows with labels for data flow
- Keep diagrams simple — Excalidraw excels at quick sketches
- Export as PNG/SVG from excalidraw.com

## File Convention
- Save as `<name>.excalidraw` in `docs/architecture/diagrams/`
- Can be opened directly in excalidraw.com
