import { describe, it, expect, vi, afterEach } from 'vitest'
import { SaveQueue, clearPendingText, stageText, pendingText } from './persistence'
afterEach(() => vi.unstubAllGlobals())
describe('progress write order', () => {
  it('does not let a newer draft reach the server before the previous draft finishes', async () => {
    const q = new SaveQueue(),
      events: string[] = []
    let release = () => {}
    const first = new Promise<void>((r) => (release = r))
    const a = q.enqueue('one', async () => {
      events.push('old-start')
      await first
      events.push('old-end')
    })
    const b = q.enqueue('one', async () => {
      events.push('new')
    })
    const c = q.enqueue('two', async () => {
      events.push('unrelated')
    })
    await c
    expect(events).toEqual(['old-start', 'unrelated'])
    release()
    await Promise.all([a, b])
    expect(events).toEqual(['old-start', 'unrelated', 'old-end', 'new'])
  })
  it('allows a failed save to be followed by a successful retry', async () => {
    const q = new SaveQueue()
    let saved = false
    const bad = q.enqueue('one', async () => {
      throw Error('offline')
    })
    const good = q.enqueue('one', async () => {
      saved = true
    })
    await expect(bad).rejects.toThrow('offline')
    await good
    expect(saved).toBe(true)
  })
  it('clears stale staged edits after restore while preserving unrelated browser settings', () => {
    const values = new Map<string, string>([
      ['algotrace-preferences', '{}'],
      ['other-app', 'keep'],
    ])
    vi.stubGlobal('localStorage', {
      get length() {
        return values.size
      },
      key: (i: number) => [...values.keys()][i],
      getItem: (k: string) => values.get(k) ?? null,
      setItem: (k: string, v: string) => values.set(k, v),
      removeItem: (k: string) => values.delete(k),
    })
    stageText('one', 'draft', 'old code')
    stageText('two', 'note', 'old note')
    clearPendingText()
    expect(pendingText('one', 'draft')).toBeNull()
    expect(pendingText('two', 'note')).toBeNull()
    expect(values.get('algotrace-preferences')).toBe('{}')
    expect(values.get('other-app')).toBe('keep')
  })
})
