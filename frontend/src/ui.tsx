import { useEffect, useId, useRef, useState, type ReactNode } from 'react'
import { X } from './icons'
import type { LucideIcon } from 'lucide-react'

export function Panel({
  title,
  tools,
  children,
  cls = '',
}: {
  title: string
  tools?: ReactNode
  children: ReactNode
  cls?: string
}) {
  return (
    <section className={'panel ' + cls}>
      <div className="panelHead">
        <h2>{title}</h2>
        {tools}
      </div>
      {children}
    </section>
  )
}
export function Badge({ children, tone = '' }: { children: ReactNode; tone?: string }) {
  return (
    <span className={'badge ' + tone}>
      <i />
      {children}
    </span>
  )
}
export function Metric({
  icon: Icon,
  label,
  value,
  unit,
  tone = '',
  note,
  plot,
}: {
  icon: LucideIcon
  label: string
  value: ReactNode
  unit?: string
  tone?: string
  note: string
  plot?: number[]
}) {
  return (
    <section className={'panel metric ' + tone}>
      <div className="row">
        <span className="tile">
          <Icon size={17} />
        </span>
        {label}
      </div>
      <div className="figure">
        {value} <small>{unit}</small>
      </div>
      <div className="note">{note}</div>
      {plot && (
        <svg className="spark" viewBox="0 0 84 30" aria-hidden="true">
          {plot.map((p, i) => (
            <rect
              key={i}
              x={(i * 84) / plot.length}
              y={29 - 25 * p}
              width={(84 / plot.length) * 0.66}
              height={1 + 25 * p}
              rx="1.4"
              fill="currentColor"
            />
          ))}
        </svg>
      )}
    </section>
  )
}
export function Modal({ title, close, children }: { title: string; close: () => void; children: ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    ref.current?.showModal()
  }, [])
  return (
    <dialog
      ref={ref}
      aria-label={title}
      onCancel={close}
      onClick={(e) => {
        if (e.target === ref.current) close()
      }}
    >
      <div>
        <div className="panelHead">
          <h2>{title}</h2>
          <button className="icon" aria-label="Close" onClick={close}>
            <X />
          </button>
        </div>
        <div className="details">{children}</div>
      </div>
    </dialog>
  )
}
export function KV({ name, children }: { name: string; children: ReactNode }) {
  return (
    <div className="kv">
      <span>{name}</span>
      <strong>{children}</strong>
    </div>
  )
}
export function Plot({
  values,
  labels,
  unit,
  tone = '',
  times,
}: {
  values: (number | null)[]
  labels: string[]
  unit: string
  tone?: string
  times?: number[]
}) {
  const uid = useId(),
    [hover, set] = useState<number | null>(null)
  const high = Math.max(...values.map((v) => v ?? 0), unit === '%' ? 1 : 0.001) * 1.12
  const i = hover == null ? null : Math.min(hover, values.length - 1)
  if (!values.length || !values.some((v) => v != null))
    return <div className="empty">Waiting for measured samples</div>
  const x = (j: number) =>
    values.length === 1
      ? 300
      : times
        ? 10 + (580 * (times[j] - times[0])) / Math.max(0.001, times.at(-1)! - times[0])
        : 10 + (580 * j) / (values.length - 1)
  const y = (v: number) => 127 - (117 * v) / high
  const points = values.map((v, j) => (v == null ? '' : x(j) + ',' + y(v)))
  const fmt = (v: number) => Number(v.toFixed(unit === 'ms' ? 3 : 2)).toString()
  return (
    <div className={'plot ' + tone}>
      <div className="ticks">
        {[high, high / 2, 0].map((n) => (
          <span key={n}>{fmt(n)}</span>
        ))}
      </div>
      <div
        className="graph"
        onPointerMove={(e) => {
          const rect = e.currentTarget.getBoundingClientRect(),
            u = (600 * (e.clientX - rect.left)) / rect.width
          set(
            values.reduce<number>((best, _, j) => (Math.abs(x(j) - u) < Math.abs(x(best) - u) ? j : best), 0),
          )
        }}
        onPointerLeave={() => set(null)}
      >
        <svg
          viewBox="0 0 600 140"
          preserveAspectRatio="none"
          role="img"
          aria-label={values
            .map((v, j) => labels[j] + ' ' + (v == null ? 'unknown' : fmt(v) + unit))
            .join(', ')}
        >
          <defs>
            <linearGradient id={uid} x2="0" y2="1">
              <stop stopColor="currentColor" stopOpacity=".24" />
              <stop offset="1" stopColor="currentColor" stopOpacity="0" />
            </linearGradient>
          </defs>
          {[10, 68.5, 127].map((n) => (
            <path key={n} d={'M0 ' + n + 'H600'} stroke="var(--line)" strokeDasharray="4 4" />
          ))}
          {points.every(Boolean) && (
            <polygon points={'10,127 ' + points.join(' ') + ' 590,127'} fill={'url(#' + uid + ')'} />
          )}
          {points.map((p, j) =>
            !p ? null : (
              <g key={j}>
                {j > 0 && points[j - 1] && (
                  <line
                    x1={x(j - 1)}
                    y1={y(values[j - 1]!)}
                    x2={x(j)}
                    y2={y(values[j]!)}
                    stroke="currentColor"
                    strokeWidth="2.4"
                    vectorEffect="non-scaling-stroke"
                  />
                )}
                <circle
                  cx={x(j)}
                  cy={y(values[j]!)}
                  r={j === i ? 6 : values.length > 30 ? 1 : 4}
                  fill="currentColor"
                  stroke="var(--card)"
                  strokeWidth={values.length > 30 ? 0 : 1.6}
                />
              </g>
            ),
          )}
        </svg>
        {i != null && (
          <div className="tip" style={{ left: Math.min(80, Math.max(12, x(i) / 6)) + '%' }}>
            {labels[i]} · {values[i] == null ? '—' : fmt(values[i]!) + ' ' + unit}
          </div>
        )}
        <div className="axis">
          {labels
            .filter(
              (_, j) =>
                !j || j === labels.length - 1 || labels.length <= 5 || j === Math.floor(labels.length / 2),
            )
            .map((s, j) => (
              <span key={j}>{s}</span>
            ))}
        </div>
      </div>
    </div>
  )
}
