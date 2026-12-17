import { useEffect, useState } from 'react'
import { date, get, time, type Lab } from './data'
import { Panel, Badge, KV } from './ui'
import evidence from '../../evidence/release-drill.json'

type Finding = Omit<typeof evidence.diagnosis, 'verified_at'> & { verified_at: number | null }
type RecordInfo = { id: string; profile?: string; verified: boolean; sha256?: Record<string, string> }
type Control = { enabled: boolean; state: string }

export function Findings({ lab }: { lab: Lab }) {
  const [data, set] = useState<Finding[] | null>(null)
  const [selected, pick] = useState(0)
  useEffect(() => {
    let active = true
    get<Finding[]>('v1/diagnoses?limit=100')
      .then((rows) => {
        if (active) set(rows)
      })
      .catch(() => {
        if (active) set(null)
      })
    return () => {
      active = false
    }
  }, [lab.status?.last_sample?.measured, lab.online])
  const finding = data?.find((d) => d.incident_id === selected) ?? data?.[0] ?? evidence.diagnosis
  return (
    <Panel
      title="Incident diagnosis"
      tools={
        data?.length ? (
          <select
            aria-label="Diagnose incident"
            value={finding.incident_id}
            onChange={(e) => pick(Number(e.target.value))}
          >
            {data.map((d) => (
              <option key={d.incident_id} value={d.incident_id}>
                #{d.incident_id} · {d.incident} · Run {d.run_id}
              </option>
            ))}
          </select>
        ) : (
          <Badge>Bundled drill · Recorded</Badge>
        )
      }
    >
      <div className="details">
        <div className="row">
          <Badge tone={finding.verified_at ? 'green' : 'amber'}>
            {finding.verified_at ? 'Recovery verified' : 'Unconfirmed'}
          </Badge>
          <b>{finding.incident}</b>
        </div>
        <h3>Probable cause</h3>
        <p>{finding.cause}</p>
        <p className="muted">Affected services · {finding.affected.join(' · ')}</p>
        <h3>Evidence</h3>
        <ul>
          {finding.evidence.map((text) => (
            <li key={text}>{text}</li>
          ))}
        </ul>
        <h3>Recommended action</h3>
        <p>{finding.recommendation}</p>
        <small>
          {finding.source} ·{' '}
          {finding.verified_at
            ? 'Verified ' + date(finding.verified_at) + ' ' + time(finding.verified_at) + ' UTC'
            : 'No confirmed healthy sample after clearance'}
        </small>
      </div>
    </Panel>
  )
}

export function Backups() {
  const [records, set] = useState<RecordInfo[] | null>(null)
  useEffect(() => {
    get<RecordInfo[]>('v1/backups')
      .then(set)
      .catch(() => set(null))
  }, [])
  return (
    <Panel title="Configuration backups" tools={<Badge>Local · Integrity check</Badge>}>
      <div className="details">
        {!records?.length && (
          <p>
            {records
              ? 'No local backup manifests. Run the backup command in an owned lab.'
              : 'No backup records available.'}
          </p>
        )}
        {records?.map((row) => (
          <details key={row.id}>
            <summary>
              {row.id} · {row.verified ? row.profile + ' · Verified' : 'Integrity check failed'}
            </summary>
            {Object.entries(row.sha256 ?? {}).map(([n, h]) => (
              <p key={n}>
                {n} <code>{h}</code>
              </p>
            ))}
          </details>
        ))}
        <small>Up to 20 recent manifests. Raw router configurations stay on disk.</small>
      </div>
    </Panel>
  )
}

export function Settings({
  lab,
  light,
  theme,
  view,
}: {
  lab: Lab
  light: boolean
  theme: () => void
  view: () => void
}) {
  const [control, set] = useState<Control | null>(null)
  const [pending, send] = useState(false),
    [message, tell] = useState('')
  const [checked, confirm] = useState(false)
  useEffect(() => {
    let active = true
    const refresh = () =>
      get<Control>('v1/drills')
        .then((c) => {
          if (active) set(c)
        })
        .catch(() => {
          if (active) set(null)
        })
    refresh()
    const timer = setInterval(refresh, 3500)
    return () => {
      active = false
      clearInterval(timer)
    }
  }, [])
  return (
    <>
      <Panel title="Console settings" tools={<Badge>{lab.signal}</Badge>}>
        <div className="details">
          <KV name="Theme">
            <button className="outline" onClick={theme}>
              Use {light ? 'dark' : 'light'} theme
            </button>
          </KV>
          <KV name="Data source">Local FastAPI · v1</KV>
          <KV name="Network profile">Single ship · HQ · Dual WAN</KV>
          <KV name="Operator control">
            {control?.enabled ? 'Armed · Passphrase required' : control ? 'Viewer only' : 'Unavailable'}
          </KV>
        </div>
      </Panel>
      <Panel
        title="Controlled WAN failure"
        tools={
          <Badge tone={control?.state === 'failed' ? 'amber' : ''}>{control?.state ?? 'Unavailable'}</Badge>
        }
      >
        <div className="details">
          <p>
            This starts an isolated eight-node lab, cuts the ship’s primary uplink, verifies backup
            forwarding, restores the link and removes the deployment. No existing lab can be running.
          </p>
          {control?.enabled ? (
            <form
              onSubmit={async (e) => {
                e.preventDefault()
                const input = e.currentTarget.elements.namedItem('phrase') as HTMLInputElement
                const phrase = input.value
                input.value = ''
                send(true)
                try {
                  const r = await fetch('/api/v1/drills', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + phrase },
                    body: JSON.stringify({ confirm: 'ship-wan-a-drill' }),
                  })
                  if (r.status === 202) {
                    set(await r.json())
                    tell('Drill accepted. Follow the current lab under Performance.')
                  } else
                    tell(
                      r.status === 401
                        ? 'Passphrase rejected.'
                        : r.status === 409
                          ? 'Existing deployment detected.'
                          : 'Request refused. Check the operator terminal.',
                    )
                } catch {
                  tell('Request outcome unknown. Check the lab before retrying.')
                } finally {
                  send(false)
                  confirm(false)
                }
              }}
            >
              <p>
                <input
                  className="search"
                  type="password"
                  aria-label="Operator passphrase"
                  name="phrase"
                  placeholder="Operator passphrase"
                  required
                  autoComplete="off"
                />
              </p>
              <p>
                <label>
                  <input type="checkbox" checked={checked} onChange={(e) => confirm(e.target.checked)} />{' '}
                  Confirm one real lab link failure
                </label>
              </p>
              <button type="submit" className="primary" disabled={!checked || pending || lab.live}>
                Run live drill
              </button>
            </form>
          ) : (
            control?.state !== 'running' && (
              <p className="muted">
                For one authorized run, launch <code>bash scripts/oceangrid.sh operator</code> in Ubuntu. The
                temporary passphrase stays out of storage.
              </p>
            )
          )}
          <p role="status">{message}</p>
          <button className="outline" onClick={view}>
            View current lab
          </button>
        </div>
      </Panel>
    </>
  )
}
