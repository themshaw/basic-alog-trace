import { describe, expect, it } from 'vitest'
import { minimumCanvasHeight, minimumCanvasWidth } from './scene-layout'
import { sceneModel } from './scene-model'
import { palette } from './scene-colors'
import { cameraScale, swappedCells } from './scene-paint'
import type { TraceState } from '../types'

const preceding = (state: TraceState) => ({ state, index: 0, line: 1, message: '刚才' })

describe('trace-driven concept diagrams', () => {
  it('keeps the eliminated half visible at the answer, without guessing unvisited exclusions', () => {
    const a = [2, 5, 8, 12, 17]
    const context = {
      problemId: 'binary-search',
      previous: preceding({ array: a, pointers: { left: 3, right: 4, mid: 3 } }),
    }
    const m = sceneModel({ array: a, result: 3 }, 'array', 740, 320, context)
    expect(m.cells.filter((c) => c.excluded).map((c) => c.label)).toEqual(['2', '5', '8'])
    expect(m.cells[3].fill).toBe(palette.done)
    expect(m.shapes).toHaveLength(0)
    const notFound = sceneModel({ array: a, result: -1 }, 'array', 740, 320, context)
    expect(notFound.cells.every((c) => c.excluded)).toBe(true)
  })
  it('explains a custom sliding window using its prior trace frame even on direct seek', () => {
    const array = ['x', 'z', 'p', 'x', 'p', 't']
    const context = {
      topic: 'sliding-window' as const,
      previous: preceding({ array, pointers: { left: 1, right: 3 } }),
    }
    const model = sceneModel({ array, pointers: { left: 3, right: 4 } }, 'array', 740, 320, context)
    expect(model.labels.find((l) => l.id === 'concept-title')?.text).toContain('左侧移出 2 个')
    expect(model.labels.find((l) => l.id === 'concept-title')?.text).toContain('右侧移入 1 个')
    expect(model.cells.filter((c) => c.excluded)).toHaveLength(0)
    const empty = sceneModel({ array, pointers: { left: 5, right: 4 } }, 'array', 740, 320, context)
    expect(empty.shapes).toHaveLength(0)
  })
  it('shows the index of an earlier duplicate only when a lookup actually succeeds', () => {
    const context = { problemId: 'two-sum', input: { target: 6 } }
    const first = sceneModel(
      { array: [3, 3], active: [0], variables: { value: 3, need: 3, found: false, seen: {} } },
      'array',
      354,
      320,
      context,
    )
    expect(first.cells.every((c) => c.fill !== palette.done)).toBe(true)
    const second = sceneModel(
      {
        array: [3, 3],
        active: [1],
        variables: { value: 3, need: 3, found: true, seen: { '3': 0 } },
      },
      'array',
      354,
      320,
      context,
    )
    expect(second.cells[0].fill).toBe(palette.done)
    expect(second.cells[1].fill).toBe(palette.amber)
  })
  it('highlights the exact LCS dependencies for both recurrences', () => {
    const context = { problemId: 'longest-common-subsequence', input: { text1: 'x', text2: 'yx' } }
    const state = {
      matrix: [
        [0, 0, 0],
        [0, 0, 1],
      ],
    }
    const first = sceneModel(
      { ...state, cell: [1, 1], variables: { leftCharacter: 'x', rightCharacter: 'y' } },
      'dp',
      354,
      320,
      context,
    )
    expect(first.cells.filter((c) => c.fill === palette.pointer).map((c) => c.id)).toEqual([
      'matrix:0:1',
      'matrix:1:0',
    ])
    const second = sceneModel(
      { ...state, cell: [1, 2], variables: { leftCharacter: 'x', rightCharacter: 'x' } },
      'dp',
      354,
      320,
      context,
    )
    expect(second.cells.filter((c) => c.fill === palette.pointer).map((c) => c.id)).toEqual([
      'matrix:0:1',
    ])
    expect(second.labels.find((l) => l.id === 'matrix-label')?.text).toContain('0 + 1 = 1')
  })
  it('tracks postorder depth by position when the input has repeated values', () => {
    const state = { array: [3, 3, 3, '∅', 3], variables: { leftDepth: 0, rightDepth: 1, depth: 2 } }
    const second = sceneModel(state, 'tree', 560, 320, {
      problemId: 'maximum-depth-of-binary-tree',
      step: 2,
    })
    expect(second.cells.find((c) => c.fill === palette.amber)?.id).toBe('node:1')
    expect(second.cells.find((c) => c.fill === palette.done)?.id).toBe('node:4')
    expect(second.labels.find((l) => l.id === 'depth-rule')?.text).toContain(
      'max(左 0, 右 1) + 1 = 2',
    )
    const earlier = sceneModel(
      { ...state, variables: { leftDepth: 0, rightDepth: 0, depth: 1 } },
      'tree',
      560,
      320,
      { problemId: 'maximum-depth-of-binary-tree', step: 1 },
    )
    expect(earlier.cells.find((c) => c.fill === palette.amber)?.id).toBe('node:4')
    expect(earlier.cells.some((c) => c.fill === palette.done)).toBe(false)
  })
  it.each([
    ['preorder', 'node:0'],
    ['inorder', 'node:1'],
    ['postorder', 'node:4'],
  ])('follows actual %s visits for equal-valued nodes', (name, expected) => {
    const scene = sceneModel(
      { array: [1, 1, 1, '∅', 1], result: [1], variables: { value: 1, order: name } },
      'tree',
      500,
      320,
      { problemId: 'binary-tree-' + name + '-traversal' },
    )
    expect(scene.cells.find((c) => c.fill === palette.amber)?.id).toBe(expected)
  })
  it('distinguishes a sorted input array from the tree it builds', () => {
    const context = { problemId: 'convert-sorted-array-bst' }
    const input = sceneModel({ array: [1, 2, 3], pointers: { mid: 1 } }, 'tree', 500, 320, context)
    expect(input.links).toHaveLength(0)
    expect(input.cells[1].id).toBe('arr:1')
    const result = sceneModel({ array: [1, 2, 3], result: [2, 1, 3] }, 'tree', 500, 320, context)
    expect(result.cells[0].label).toBe('2')
    expect(result.links).toHaveLength(2)
  })
  it('moves only a confirmed swap and ignores ordinary in-place overwrites', () => {
    const before = sceneModel({ array: ['x', 'y', 'z'] }, 'array', 420, 320)
    const prior = new Map(before.cells.map((c) => [c.id, c]))
    const swapped = sceneModel({ array: ['z', 'y', 'x'] }, 'array', 420, 320)
    const overwritten = sceneModel({ array: ['x', 'y', 'x'] }, 'array', 420, 320)
    const changes = swappedCells(prior, swapped.cells, 'reverse-string')!
    expect(changes.get('arr:0')).toBeGreaterThan(0)
    expect(changes.get('arr:2')).toBeLessThan(0)
    expect(swappedCells(prior, overwritten.cells, 'reverse-string')).toBeUndefined()
    expect(swappedCells(prior, swapped.cells, 'move-zeroes')).toBeUndefined()
  })
  it('keeps graph tracks, wide DP tables and deep tree levels readable inside a scroller', () => {
    const matrix = { matrix: Array.from({ length: 12 }, () => Array(18).fill(0)) }
    const width = minimumCanvasWidth(matrix, 310, {}, 'dp')
    const height = minimumCanvasHeight(matrix, 'dp', width)
    const scene = sceneModel(matrix, 'dp', width, height)
    expect(
      scene.cells.every(
        (c) =>
          c.width >= 25 &&
          c.x - c.width / 2 >= 0 &&
          c.x + c.width / 2 <= width &&
          c.y + c.height / 2 < height,
      ),
    ).toBe(true)
    const queue = { array: [1, 2], queue: Array.from({ length: 40 }, (_, i) => i) }
    const w = minimumCanvasWidth(queue, 310, {}, 'array')
    expect(sceneModel(queue, 'array', w, 420).cells.every((c) => c.width >= 20)).toBe(true)
    const tree = { array: [1, ...Array.from({ length: 32 }, () => ['∅', 1]).flat()] }
    const tw = minimumCanvasWidth(tree, 310, {}, 'tree'),
      th = minimumCanvasHeight(tree, 'tree', tw)
    const chain = sceneModel(tree, 'tree', tw, th)
    expect(chain.cells.every((c, i) => i === 0 || c.y - chain.cells[i - 1].y > c.height)).toBe(true)
    expect(cameraScale(740, 320, 3)).toBe(2)
    expect(cameraScale(740, 16000, 2) * 16000).toBeLessThanOrEqual(8192)
  })
})
