export function Brand({ compact = false }: { compact?: boolean }) {
  return (
    <div className="brand">
      <img src="/favicon.svg" width="39" height="39" alt="" />
      {!compact && <span>算法有迹</span>}
    </div>
  )
}
