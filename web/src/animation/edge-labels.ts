import type { SceneModel } from './scene-model'

/** Retain exact edge text, including zero weights and reciprocal decimals. */
export function edgeLabels(
  links: SceneModel['links'],
  width: number,
  height: number,
): SceneModel['labels'] {
  return links.flatMap((link, index) => {
    if (link.label === undefined || link.label === '') return []
    const dx = link.x2 - link.x1,
      dy = link.y2 - link.y1,
      length = Math.hypot(dx, dy) || 1
    const half = Math.min(140, link.label.length * 8) / 2 + 5
    const x = Math.max(
      half + 5,
      Math.min(width - half - 5, (link.x1 + link.x2) / 2 - (dy / length) * 12),
    )
    return [
      {
        id: `edge-label:${index}`,
        x,
        y: Math.max(15, Math.min(height - 15, (link.y1 + link.y2) / 2 + (dx / length) * 12)),
        text: link.label,
        color: '#5636c7',
        size: 13,
      },
    ]
  })
}
