import { useEffect, useRef, useState } from 'react'
import type { ReactNode } from 'react'

type Props = {
  children: ReactNode
  sectionId: string
  label: string
  active?: boolean
  minHeight?: number
}

export default function DeferredSection({
  children,
  sectionId,
  label,
  active = false,
  minHeight = 320
}: Props) {
  const container = useRef<HTMLDivElement>(null)
  const [visible, setVisible] = useState(false)

  useEffect(() => {
    if (visible) return

    const element = container.current

    if (!element) return

    if (typeof IntersectionObserver === 'undefined') {
      const timer = window.setTimeout(
        () => setVisible(true), 0
      )
      return () => window.clearTimeout(timer)
    }

    const observer = new IntersectionObserver(
      entries => {
        if (entries.some(entry => entry.isIntersecting)) {
          setVisible(true)
          observer.disconnect()
        }
      },
      { rootMargin: '200px' }
    )

    observer.observe(element)

    return () => observer.disconnect()
  }, [visible])

  useEffect(() => {
    if (!active || visible) return

    const timer = window.setTimeout(
      () => setVisible(true), 0
    )

    return () => window.clearTimeout(timer)
  }, [active, visible])

  if (visible || active) {
    return <div ref={container}>{children}</div>
  }

  return (
    <div ref={container}>
      <section
        id={sectionId}
        className="panel"
        style={{ minHeight }}
        aria-label={label}
      >
        <div className="loading">
          {label} — loads when viewed
        </div>
      </section>
    </div>
  )
}
