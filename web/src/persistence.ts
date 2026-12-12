/** Serialize writes for one problem while allowing unrelated problems to save independently. */
export class SaveQueue {
  private pending = new Map<string, Promise<void>>()
  enqueue(id: string, task: () => Promise<void>): Promise<void> {
    const next = (this.pending.get(id) || Promise.resolve()).catch(() => {}).then(task)
    this.pending.set(id, next)
    void next
      .finally(() => {
        if (this.pending.get(id) === next) this.pending.delete(id)
      })
      .catch(() => {})
    return next
  }
  async drain() {
    await Promise.allSettled([...this.pending.values()])
  }
}
const key = (id: string, field: string) => `algotrace-pending:${id}:${field}`
export function pendingText(id: string, field: string): string | null {
  try {
    return localStorage.getItem(key(id, field))
  } catch {
    return null
  }
}
export function stageText(id: string, field: string, value: string) {
  try {
    localStorage.setItem(key(id, field), value)
  } catch {
    /* Server persistence remains available when browser storage is full. */
  }
}
export function clearText(id: string, field: string, value: string) {
  try {
    if (localStorage.getItem(key(id, field)) === value) localStorage.removeItem(key(id, field))
  } catch {
    /* Nonfatal browser preference error. */
  }
}
export function clearPendingText() {
  for (let i = localStorage.length - 1; i >= 0; i--) {
    const k = localStorage.key(i)
    if (k?.startsWith('algotrace-pending:')) localStorage.removeItem(k)
  }
}
