import type Phaser from 'phaser'
import type { Cell, SceneModel } from './scene-model'
import { palette } from './scene-colors'

export function drawCell(box: Phaser.GameObjects.Graphics, c: Cell) {
  const half = c.width / 2,
    h = c.height / 2
  const radius = Math.min(13, half * 0.4, h * 0.4)
  const isBar = c.id.startsWith('water:')
  box.clear()
  const path = (y: number, stroke = false) => {
    if (c.round) {
      if (stroke) box.strokeCircle(0, y, half)
      else box.fillCircle(0, y, half)
    } else if (stroke) box.strokeRoundedRect(-half, y - h, c.width, c.height, radius)
    else box.fillRoundedRect(-half, y - h, c.width, c.height, radius)
  }
  if (!isBar && !c.excluded) {
    box.fillStyle(c.stroke, 0.22)
    path(3)
  }
  box.fillStyle(c.fill)
  path(0)
  box.lineStyle(c.fill === palette.amber ? 2 : 1.25, c.stroke, 1)
  path(0, true)
  if (c.excluded) box.lineStyle(1.5, 0xa5a1b6, 0.8).lineBetween(-half + 7, h - 7, half - 7, -h + 7)
  if (c.linked) {
    const color = c.ink === '#ffffff' ? 0xffffff : palette.pointerLine
    box
      .lineStyle(1.25, color, 0.65)
      .lineBetween(c.width * 0.19, -c.height * 0.36, c.width * 0.19, c.height * 0.36)
    box.fillStyle(color, 0.85).fillCircle(c.width * 0.34, 0, 2.9)
  }
}

export function drawLink(graphics: Phaser.GameObjects.Graphics, l: SceneModel['links'][number]) {
  graphics.lineStyle(l.flow ? 3.25 : 2, l.color, 0.95).lineBetween(l.x1, l.y1, l.x2, l.y2)
  if (!l.arrow) return
  const dx = l.x2 - l.x1,
    dy = l.y2 - l.y1
  const length = Math.hypot(dx, dy)
  if (length < 1) return
  const size = Math.min(8, length * 0.72),
    side = Math.min(4.2, size * 0.55)
  const ux = dx / length,
    uy = dy / length
  const baseX = l.x2 - size * ux,
    baseY = l.y2 - size * uy
  graphics
    .fillStyle(l.color, 1)
    .fillTriangle(
      l.x2,
      l.y2,
      baseX - uy * side,
      baseY + ux * side,
      baseX + uy * side,
      baseY - ux * side,
    )
}

export function cameraScale(width: number, height: number, ratio: number) {
  // Keep very tall diagrams within mobile canvas dimensions and texture budgets.
  return Math.min(
    Math.max(1, Math.ceil(ratio)),
    2,
    8192 / Math.max(1, width, height),
    Math.sqrt(12_000_000 / Math.max(1, width * height)),
  )
}

// Indices stay under their slots. Only move the values when a single swap can
// be established unambiguously from neighboring frames of a swapping solution.
export function swappedCells(
  previous: ReadonlyMap<string, Cell>,
  cells: Cell[],
  problemId: string | undefined,
) {
  if (problemId !== 'reverse-string' && problemId !== 'sort-colors') return
  const changes = cells.filter(
    (c) => c.id.startsWith('arr:') && previous.get(c.id)?.label !== c.label,
  )
  if (changes.length !== 2) return
  const [a, b] = changes
  if (a.y !== b.y || previous.get(a.id)?.label !== b.label || previous.get(b.id)?.label !== a.label)
    return
  return new Map([
    [a.id, b.x - a.x],
    [b.id, a.x - b.x],
  ])
}
