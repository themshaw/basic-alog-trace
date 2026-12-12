import { useEffect, useRef, useState } from 'react'
import Phaser from 'phaser'
import type { Problem, TraceFrame } from '../types'
import { sceneModel } from './scene-model'
import { cameraScale, drawCell, drawLink, swappedCells } from './scene-paint'
import { palette } from './scene-colors'
import { treeSource } from './tree-layout'
import type { Cell, SceneModel } from './scene-model'
import type { SceneContext } from './scene-decorations'
import { minimumCanvasHeight, minimumCanvasWidth } from './scene-layout'
type Props = {
  frame?: TraceFrame
  kind: Problem['visualization']
  reducedMotion?: boolean
} & SceneContext
class AlgorithmScene extends Phaser.Scene {
  private frame?: TraceFrame
  private lastStep?: number
  private kind: Problem['visualization'] = 'array'
  private reduced = false
  private context: SceneContext = {}
  private lastCells = new Map<string, Cell>()
  private items = new Map<string, Phaser.GameObjects.Container>()
  private labels = new Map<string, Phaser.GameObjects.Text>()
  private lines!: Phaser.GameObjects.Graphics
  private dots!: Phaser.GameObjects.Graphics
  private bands = new Map<string, NonNullable<SceneModel['shapes']>[number]>()
  private flow!: Phaser.GameObjects.Graphics
  private flowProgress = { value: 0 }
  private width = 0
  private height = 0
  private viewport?: HTMLElement
  constructor() {
    super('algorithm')
  }
  create() {
    this.dots = this.add.graphics()
    this.lines = this.add.graphics()
    this.flow = this.add.graphics()
    this.resize()
    this.paint()
  }
  resize() {
    if (!this.lines) return
    const element = this.game.canvas.parentElement
    if (!element || !element.clientWidth || !element.clientHeight) return
    this.viewport = element.parentElement ?? undefined
    this.width = element.clientWidth
    this.height = element.clientHeight
    const ratio = cameraScale(this.width, this.height, window.devicePixelRatio || 1)
    const w = Math.round(this.width * ratio),
      h = Math.round(this.height * ratio)
    if (w !== this.scale.width || h !== this.scale.height) {
      this.scale.resize(w, h)
      this.game.canvas.style.width = '100%'
      this.game.canvas.style.height = '100%'
    }
    this.cameras.main
      .setSize(w, h)
      .setZoom(ratio)
      .setScroll((this.width - w) / 2, (this.height - h) / 2)
  }
  setFrame(
    frame: TraceFrame | undefined,
    kind: Problem['visualization'],
    reduced: boolean,
    context: SceneContext = {},
  ) {
    this.frame = frame
    this.kind = kind
    this.reduced = reduced
    this.context = { ...context, step: frame?.index }
    if (this.lines) {
      this.resize()
      this.paint()
    }
  }
  paint() {
    const { width, height } = this
    if (!width || !height) return
    this.dots.clear()
    this.lines.clear()
    const model = sceneModel(this.frame?.state || {}, this.kind, width, height, this.context)
    const active =
      model.cells.find((c) => c.fill === palette.amber) ??
      model.cells.find((c) => c.id === 'arr:' + this.frame?.state.pointers?.right)
    const pane = this.viewport
    if (active && pane) {
      const x = active.x - pane.scrollLeft,
        y = active.y - pane.scrollTop
      const left =
        x < active.width / 2 || x > pane.clientWidth - active.width / 2
          ? active.x - pane.clientWidth / 2
          : pane.scrollLeft
      const top =
        y < active.height / 2 + 20 || y > pane.clientHeight - active.height / 2 - 40
          ? active.y - pane.clientHeight / 2
          : pane.scrollTop
      if (left !== pane.scrollLeft || top !== pane.scrollTop)
        pane.scrollTo({ left, top, behavior: this.reduced ? 'instant' : 'smooth' })
    }
    const shapeIds = new Set(model.shapes?.map((s) => s.id))
    this.bands.forEach((shape, id) => {
      if (!shapeIds.has(id)) {
        this.tweens.killTweensOf(shape)
        this.bands.delete(id)
      }
    })
    model.shapes?.forEach((s) => {
      const old = this.bands.get(s.id)
      if (!old || this.reduced) {
        if (old) this.tweens.killTweensOf(old)
        this.bands.set(s.id, { ...s })
      } else {
        this.tweens.killTweensOf(old)
        old.fill = s.fill
        old.stroke = s.stroke
        old.alpha = s.alpha
        this.tweens.add({
          targets: old,
          x: s.x,
          y: s.y,
          width: s.width,
          height: s.height,
          duration: 350,
          ease: 'Sine.easeOut',
          onUpdate: () => this.paintBands(),
        })
      }
    })
    this.paintBands()
    this.flow.clear()
    this.tweens.killTweensOf(this.flowProgress)
    if (!this.reduced && model.links.some((l) => l.flow)) {
      this.flowProgress.value = 0
      this.tweens.add({
        targets: this.flowProgress,
        value: 1,
        duration: 550,
        onUpdate: () => {
          this.flow.clear().fillStyle(palette.flow, 1)
          model.links
            .filter((l) => l.flow)
            .forEach((l) =>
              this.flow.fillCircle(
                l.x1 + (l.x2 - l.x1) * this.flowProgress.value,
                l.y1 + (l.y2 - l.y1) * this.flowProgress.value,
                4,
              ),
            )
        },
        onComplete: () => this.flow.clear(),
      })
    }
    const used = new Set<string>()
    model.links.forEach((l) => drawLink(this.lines, l))
    const step = this.frame?.index
    const swaps =
      !this.reduced &&
      step !== undefined &&
      this.lastStep !== undefined &&
      Math.abs(step - this.lastStep) === 1
        ? swappedCells(this.lastCells, model.cells, this.context.problemId)
        : undefined
    this.lastStep = step
    model.cells.forEach((c) => {
      used.add(c.id)
      this.paintCell(c, swaps?.get(c.id))
    })
    this.items.forEach((c, id) => {
      if (!used.has(id)) {
        this.tweens.killTweensOf(c)
        this.tweens.killTweensOf(c.list[1])
        c.destroy()
        this.items.delete(id)
        this.lastCells.delete(id)
      }
    })
    const labelIds = new Set<string>()
    for (const l of model.labels) {
      labelIds.add(l.id)
      let obj = this.labels.get(l.id)
      if (!obj) {
        obj = this.add
          .text(l.x, l.y, l.text, {
            fontFamily: '"PingFang SC",sans-serif',
            fontSize: l.size,
            fontStyle: /^(pointer:|range:|.*-title$|comparison$|depth-rule)/.test(l.id)
              ? 'bold'
              : 'normal',
            color: l.color,
            backgroundColor: l.id.startsWith('edge-label:') ? '#ffffff' : undefined,
            padding: l.id.startsWith('edge-label:') ? { x: 4, y: 2 } : undefined,
            wordWrap: l.id.startsWith('edge-label:')
              ? { width: 140, useAdvancedWrap: true }
              : undefined,
            align: 'center',
          })
          .setOrigin(0.5)
          .setResolution(2)
          .setDepth(5)
        this.labels.set(l.id, obj)
      } else {
        obj.setText(l.text).setColor(l.color).setFontSize(l.size)
        this.tweens.killTweensOf(obj)
        if (this.reduced) obj.setPosition(l.x, l.y)
        else
          this.tweens.add({
            targets: obj,
            x: l.x,
            y: l.y,
            duration: 340,
            ease: 'Sine.easeOut',
          })
      }
      const span = l.id.startsWith('pointer:')
        ? Math.min(100, Math.max(38, (model.cells[0]?.width ?? 64) + 8))
        : Math.max(32, 2 * Math.min(l.x, width - l.x) - 12)
      obj.setScale(Math.min(1, span / Math.max(1, obj.width)))
    }
    this.labels.forEach((obj, id) => {
      if (!labelIds.has(id)) {
        this.tweens.killTweensOf(obj)
        obj.destroy()
        this.labels.delete(id)
      }
    })
  }
  private paintBands() {
    this.dots.clear()
    this.bands.forEach((s) => {
      const radius = Math.min(s.id === 'water' ? 2 : 17, s.width / 2, s.height / 2)
      this.dots.fillStyle(s.fill, s.alpha ?? 1).fillRoundedRect(s.x, s.y, s.width, s.height, radius)
      if (s.stroke !== undefined)
        this.dots
          .lineStyle(1.7, s.stroke, 0.92)
          .strokeRoundedRect(s.x, s.y, s.width, s.height, radius)
    })
  }
  paintCell(c: Cell, swapOffset?: number) {
    let container = this.items.get(c.id)
    if (!container) {
      const box = this.add.graphics()
      const text = this.add
        .text(0, 0, '', {
          fontFamily: '"SFMono-Regular",Consolas,"PingFang SC",monospace',
          fontSize: '18px',
          fontStyle: 'bold',
        })
        .setOrigin(0.5)
        .setResolution(2)
      const index = this.add
        .text(0, 0, '', { fontFamily: 'monospace', fontSize: '12px', color: palette.muted })
        .setOrigin(0.5)
        .setResolution(2)
      container = this.add.container(c.x, c.y, [box, text, index])
      this.items.set(c.id, container)
      if (!this.reduced) container.setAlpha(0)
    }
    const box = container.list[0] as Phaser.GameObjects.Graphics,
      text = container.list[1] as Phaser.GameObjects.Text,
      index = container.list[2] as Phaser.GameObjects.Text
    const previous = this.lastCells.get(c.id)
    this.lastCells.set(c.id, c)
    drawCell(box, c)
    this.tweens.killTweensOf(text)
    container.setDepth(swapOffset ? 3 : 1)
    text.setPosition(c.linked ? -c.width * 0.12 : 0, 0).setStroke('', 0)
    text
      .setText(c.label)
      .setColor(c.ink)
      .setFontSize(
        Math.max(10, Math.min(27, c.height * 0.4, c.width / (Math.max(1, c.label.length) * 0.62))),
      )
    text.setScale(Math.min(1, (c.width * (c.linked ? 0.57 : 0.88)) / Math.max(1, text.width)))
    index.setText(c.index || '').setPosition(0, -c.height / 2 - 20)
    index.setColor(c.fill === palette.pointer ? palette.accent : palette.muted)
    this.tweens.killTweensOf(container)
    if (this.reduced) {
      container
        .setPosition(c.x, c.y)
        .setAlpha(c.alpha ?? 1)
        .setScale(1)
      return
    }
    const changed = previous && (previous.label !== c.label || previous.fill !== c.fill)
    const focus =
      changed &&
      !c.excluded &&
      (previous.label !== c.label || c.fill === palette.done || c.fill === palette.amber)
    if (changed && c.excluded) container.setAlpha(0.36)
    if (swapOffset) {
      container.setScale(1)
      text.setX(swapOffset).setStroke(c.ink === '#ffffff' ? palette.accent : '#ffffff', 3)
      this.tweens.add({
        targets: text,
        x: 0,
        duration: 525,
        ease: 'Sine.easeInOut',
        onUpdate: (tween: Phaser.Tweens.Tween) =>
          text.setY(Math.sign(swapOffset) * Math.sin(Math.PI * tween.progress) * c.height * 0.6),
        onComplete: () => text.setY(0).setStroke('', 0),
      })
    } else if (focus) container.setScale(0.86)
    this.tweens.add({
      targets: container,
      scaleX: 1,
      scaleY: 1,
      x: c.x,
      y: c.y,
      alpha: c.alpha ?? 1,
      duration: focus ? 390 : 320,
      ease: focus ? 'Back.easeOut' : 'Sine.easeOut',
    })
  }
}
function reduced(requested: boolean) {
  return (
    requested ||
    document.documentElement.dataset.motion === 'reduced' ||
    window.matchMedia('(prefers-reduced-motion: reduce)').matches
  )
}

function layout(element: HTMLElement, context: Props) {
  const viewport = element.parentElement?.clientWidth || element.clientWidth
  const raw = context.frame?.state || {}
  const source =
    context.kind === 'tree' ? treeSource(raw, context.problemId, context.frame?.index) : undefined
  const state = source?.state ?? raw,
    kind = source?.kind ?? context.kind
  const width = minimumCanvasWidth(state, viewport, context, kind)
  element.style.width = `${width}px`
  element.style.minHeight = `${minimumCanvasHeight(state, kind, width, context)}px`
}

export default function AlgorithmCanvas(props: Props) {
  const { frame, kind, reducedMotion = false, topic, problemId, input, previous } = props
  const host = useRef<HTMLDivElement>(null),
    scene = useRef<AlgorithmScene | null>(null)
  const [failed, setFailed] = useState(false)
  const current = useRef(props)
  current.current = props
  useEffect(() => {
    if (!host.current) return
    const element = host.current
    let game: Phaser.Game | undefined
    try {
      const s = new AlgorithmScene()
      scene.current = s
      layout(element, current.current)
      game = new Phaser.Game({
        type: Phaser.AUTO,
        parent: element,
        width: element.clientWidth || 600,
        height: element.clientHeight || 320,
        transparent: true,
        antialias: true,
        scene: s,
        banner: false,
        audio: { noAudio: true },
        fps: { target: 60, forceSetTimeOut: false },
      })
      const resize = new ResizeObserver(() => {
        layout(element, current.current)
        s.resize()
        if (s.scene?.isActive()) s.paint()
      })
      resize.observe(element)
      if (element.parentElement) resize.observe(element.parentElement)
      return () => {
        resize.disconnect()
        scene.current = null
        game?.destroy(true)
      }
    } catch {
      setFailed(true)
      game?.destroy(true)
    }
  }, [])
  useEffect(() => {
    if (host.current) layout(host.current, current.current)
    scene.current?.setFrame(frame, kind, reduced(reducedMotion), {
      topic,
      problemId,
      input,
      previous,
    })
  }, [frame, kind, reducedMotion, topic, problemId, input, previous])
  return (
    <div className="algorithm-canvas-wrapper" style={{ overflow: 'auto' }}>
      <div
        ref={host}
        className="algorithm-canvas"
        role="img"
        aria-label={frame?.message || '算法可视化画布'}
      />
      {failed && (
        <div className="canvas-fallback">
          当前浏览器无法加载动画画布。你仍可使用状态表和逐步说明学习。
        </div>
      )}
    </div>
  )
}
