import { useEffect, useState } from 'react'
import { Activity, CheckCheck, ChevronRight, Clock3, RadioTower, Search, Signal, Waypoints } from './icons'
import {
  archive,
  date,
  get,
  ms,
  phases,
  providerMetric,
  recorded,
  time,
  utc,
  wan,
  type Dict,
  type Frame,
  type Lab,
  type Sample,
} from './data'
import { Panel, Badge, Metric, Plot, Modal, KV } from './ui'
import dc from '../../evidence/day1-fabric.json'
import change from '../../evidence/day2-automation.json'

export function Routes({ f, jump }: { f: Frame; jump: (i: number) => void }) {
  return (
    <>
      <Panel
        title="WAN routing"
        tools={
          <div className="switch">
            {phases.map((p, i) => (
              <button key={p} aria-pressed={i === f.index} onClick={() => jump(i)}>
                {p}
              </button>
            ))}
          </div>
        }
      >
        <div className="scroll">
          <table>
            <thead>
              <tr>
                {[
                  'Vessel',
                  'Advertised prefix',
                  'Provider',
                  'HQ next hop',
                  'HQ return hop',
                  'OSPF neighbor',
                  'BGP peers',
                ].map((n) => (
                  <th key={n}>{n}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {f.ships.map((s) => (
                <tr key={s.key}>
                  <td>{s.id}</td>
                  <td>{s.site.advertised_lan}</td>
                  <td>
                    <Badge tone={s.primary ? '' : 'amber'}>{s.wan}</Badge>
                  </td>
                  <td>{s.gateway}</td>
                  <td>{(f.state.sites.hq.installed as Dict<string>)[s.site.advertised_lan]}</td>
                  <td>{s.site.ospf_full} · Full</td>
                  <td>{s.peers.length} / 2</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
      <div className="duo">
        {['wan-a', 'wan-b'].map((id) => (
          <Panel key={id} title={wan(id)} tools={<Badge>{id === 'wan-a' ? 'Preferred' : 'Backup'}</Badge>}>
            <div className="details">
              <KV name="Recorded at">{utc(f.state.utc)} UTC</KV>
              <h3>Established peers</h3>
              {f.state.sessions[id as 'wan-a' | 'wan-b'].map((ip) => (
                <KV key={ip} name={ip}>
                  Established
                </KV>
              ))}
            </div>
          </Panel>
        ))}
      </div>
    </>
  )
}

export function Devices({ lab }: { lab: Lab }) {
  const [q, search] = useState(''),
    [name, select] = useState('')
  const fromAPI = !!lab.inventory?.run_id
  const inventory = fromAPI ? lab.inventory!.devices : recorded.devices
  const s = fromAPI ? lab.status?.last_sample : null
  const detail = inventory[name as keyof typeof inventory]
  const devices = Object.entries(inventory).filter(([n, d]) =>
    [n, d.role, d.router_id, ...Object.values(d.ports)].join(' ').toLowerCase().includes(q.toLowerCase()),
  )
  const bgp = s?.bgp?.[name],
    ospf = s?.ospf?.[name]
  return (
    <>
      <Panel
        title="Network inventory"
        tools={
          <label className="search">
            <Search />
            <input
              placeholder="Find a device or IP"
              aria-label="Search inventory"
              value={q}
              onChange={(e) => search(e.target.value)}
            />
          </label>
        }
      >
        <div className="notice">
          {fromAPI ? 'Run #' + lab.inventory?.run_id : 'Bundled inventory'} ·{' '}
          {lab.live ? 'Live sample' : 'Recorded only'}
          {s ? ' · ' + date(s.measured) + ' ' + time(s.measured) + ' UTC' : ''} · Single-ship lab
        </div>
        <div className="scroll">
          <table>
            <thead>
              <tr>
                {[
                  'Device',
                  'Role',
                  lab.live ? 'Container' : 'Container at sample',
                  'BGP established',
                  'OSPF',
                  'Interfaces',
                  '',
                ].map((n) => (
                  <th key={n}>{n}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {devices.map(([n, d]) => {
                const peers = s?.bgp?.[n],
                  adj = s?.ospf?.[n],
                  states = Object.values(peers ?? {})
                return (
                  <tr key={n} className="clickable" onClick={() => select(n)}>
                    <td>
                      <button className="plain">{n}</button>
                    </td>
                    <td>{d.role}</td>
                    <td>
                      {s?.containers?.[n] ? <Badge tone="green">{s.containers[n]}</Badge> : 'Unmeasured'}
                    </td>
                    <td>
                      {peers ? (
                        <span className={states.some((p) => p !== 'Established') ? 'amber' : ''}>
                          {states.filter((p) => p === 'Established').length} / {states.length}
                        </span>
                      ) : d.asn ? (
                        'Unknown'
                      ) : (
                        '—'
                      )}
                    </td>
                    <td>
                      {adj?.state.split('/')[0] ?? (d.role === 'lan' || d.role === 'edge' ? 'Unknown' : '—')}
                    </td>
                    <td>{Object.keys(d.ports).length}</td>
                    <td>
                      <ChevronRight size={16} />
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
        {!devices.length && <div className="empty">No matching devices</div>}
      </Panel>
      {detail && (
        <Modal title={name} close={() => select('')}>
          <Badge>{lab.live ? 'Live lab' : 'Recorded inventory'}</Badge>
          <KV name="Router ID">{detail.router_id ?? 'Endpoint'}</KV>
          <KV name="Autonomous system">{detail.asn ?? '—'}</KV>
          <h3>IP assignments</h3>
          {Object.entries(detail.ports).map(([k, val]) => (
            <KV key={k} name={k}>
              {val}
            </KV>
          ))}
          {bgp && (
            <>
              <h3>BGP sessions</h3>
              {Object.entries(bgp).map(([k, val]) => (
                <KV key={k} name={k}>
                  {val}
                </KV>
              ))}
            </>
          )}
          {ospf && (
            <>
              <h3>OSPF</h3>
              <KV name={ospf.neighbor}>{ospf.state}</KV>
              <KV name={ospf.route.dst}>via {ospf.route.gateway}</KV>
            </>
          )}
        </Modal>
      )}
    </>
  )
}

export function Performance({
  lab,
  source,
  setSource,
}: {
  lab: Lab
  source: string
  setSource: (s: string) => void
}) {
  const [past, setPast] = useState<{ id: string; rows: Sample[]; error?: boolean }>()
  const id = Number(source)
  useEffect(() => {
    let active = true
    if (id)
      get<Sample[]>('telemetry?limit=200&run_id=' + id)
        .then((r) => {
          if (active) setPast({ id: source, rows: r.reverse() })
        })
        .catch(() => {
          if (active) setPast({ id: source, rows: [], error: true })
        })
    return () => {
      active = false
    }
  }, [source, id])
  const latest = source === 'current'
  const rows = source === 'archive' ? archive : latest ? lab.rows : past?.id === source ? past.rows : []
  const last = rows.at(-1),
    times = rows.map((r) => r.measured),
    labels = times.map(time)
  const live = latest && lab.live
  const cut = rows.findIndex((r) => r.provider === 'wan-b')
  const recovery =
    cut < 0
      ? undefined
      : rows.find(
          (r, j) =>
            j > cut &&
            r.provider === 'wan-a' &&
            r.health === 'healthy' &&
            r.alerts?.length === 0 &&
            r.metrics.og_probe_success === 1,
        )
  const transitions = rows.filter(
    (r, j) =>
      !j ||
      r.provider !== rows[j - 1].provider ||
      r.health !== rows[j - 1].health ||
      r.alerts?.join() !== rows[j - 1].alerts?.join() ||
      r === recovery,
  )
  const values = (k: string) => rows.map((r) => r.metrics[k] ?? null)
  function rate(dir: string) {
    return rows.map((r, j) => {
      if (!j) return null
      const elapsed = r.measured - times[j - 1]
      const delta = ['wan-a', 'wan-b'].map(
        (w) =>
          providerMetric(r, w, 'wan_' + dir + '_bytes_total') -
          providerMetric(rows[j - 1], w, 'wan_' + dir + '_bytes_total'),
      )
      return elapsed <= 0 || delta.some((v) => !Number.isFinite(v) || v < 0)
        ? null
        : (delta.reduce((s, v) => s + v, 0) * 8) / 1000 / elapsed
    })
  }
  return (
    <>
      <div className="toolbar">
        <select aria-label="Telemetry source" value={source} onChange={(e) => setSource(e.target.value)}>
          <option value="current">Current lab · {lab.signal}</option>
          <option value="archive">WAN replay · 7 samples</option>
          {!!id && !lab.runs.some((r) => r.id === id) && <option value={id}>Run #{id}</option>}
          {lab.runs
            .filter((r) => r.state !== 'running')
            .map((r) => (
              <option value={r.id} key={r.id}>
                Run #{r.id} · {r.mode} · {time(r.started)} UTC
              </option>
            ))}
        </select>
        {last && (
          <span>
            {live ? 'Live' : 'Recorded'} · {date(last.measured)} · {time(last.measured)} UTC · {rows.length}{' '}
            {rows.length === 1 ? 'sample' : 'samples'}
          </span>
        )}
      </div>
      {!last ? (
        <div className="empty panel">
          {latest
            ? 'No current samples. Select WAN replay to explore the recorded drill.'
            : past?.id !== source
              ? 'Loading samples…'
              : past.error
                ? 'API unavailable'
                : 'Samples outside retention'}
        </div>
      ) : (
        <>
          <div className="metrics">
            <Metric icon={RadioTower} label="Forwarding" value={wan(last.provider)} note="Ship edge to HQ" />
            <Metric
              icon={Activity}
              label="Round trip"
              value={ms(last.metrics.og_rtt_ms)}
              unit="ms"
              tone="blue"
              note="Mean per window"
            />
            <Metric
              icon={Signal}
              label="Packet loss"
              value={last.metrics.og_loss_percent}
              unit="%"
              tone="violet"
              note="5 probes per window"
            />
            <Metric
              icon={Clock3}
              label="Jitter"
              value={ms(last.metrics.og_jitter_ms)}
              unit="ms"
              tone="green"
              note="Mean absolute change"
            />
          </div>
          <div className="duo">
            {['Round-trip latency', 'Packet loss', 'Inbound traffic', 'Outbound traffic'].map((label, i) => (
              <Panel
                key={label}
                title={label}
                tools={<small>{i >= 2 ? 'Both WANs · kb/s' : i ? '%' : 'ms'} · UTC</small>}
              >
                <Plot
                  unit={['ms', '%', 'kb/s', 'kb/s'][i]}
                  times={times}
                  labels={labels}
                  tone={['', 'amber', 'blue', 'violet'][i]}
                  values={i < 2 ? values(i ? 'og_loss_percent' : 'og_rtt_ms') : rate(i === 2 ? 'rx' : 'tx')}
                />
              </Panel>
            ))}
          </div>
          <Panel
            title="Path changes"
            tools={
              cut >= 0 && (
                <Badge tone={recovery ? 'green' : 'amber'}>
                  {recovery ? 'Recovery verified' : 'Backup observed'}
                </Badge>
              )
            }
          >
            {cut >= 0 && (
              <div className="notice">
                {recovery
                  ? 'WAN A passed health and reachability checks at ' +
                    time(recovery.measured) +
                    ' UTC after forwarding on B.'
                  : 'No later healthy WAN A sample with confirmed alert clearance in this window.'}
              </div>
            )}
            <div className="scroll">
              <table>
                <thead>
                  <tr>
                    <th>Sample · UTC</th>
                    <th>Forwarding</th>
                    <th>Reachability</th>
                    <th>Network</th>
                    <th>Alertmanager</th>
                  </tr>
                </thead>
                <tbody>
                  {transitions.map((r) => (
                    <tr key={r.measured}>
                      <td>{time(r.measured)}</td>
                      <td>{wan(r.provider)}</td>
                      <td>{r.metrics.og_probe_success ? 'Reachable' : 'Failed'}</td>
                      <td>{r.health}</td>
                      <td>{r.alerts === null ? 'Not sampled' : r.alerts.join(', ') || 'Clear'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Panel>
          <Panel title="WAN interfaces" tools={<Badge>{live ? 'Live' : 'Last recorded sample'}</Badge>}>
            <div className="scroll">
              <table>
                <thead>
                  <tr>
                    <th>Provider</th>
                    <th>Ship BGP</th>
                    <th>Interface</th>
                    <th>Forwarding</th>
                    <th>Received</th>
                    <th>Transmitted</th>
                  </tr>
                </thead>
                <tbody>
                  {['wan-a', 'wan-b'].map((w) => (
                    <tr key={w}>
                      <td>{wan(w)}</td>
                      <td>{providerMetric(last, w, 'bgp_established') ? 'Established' : 'Down'}</td>
                      <td>
                        {providerMetric(last, w, 'interface_up') == null
                          ? 'Unmeasured'
                          : providerMetric(last, w, 'interface_up')
                            ? 'Up'
                            : 'Down'}
                      </td>
                      <td>{last.provider === w ? 'Selected' : 'Inactive'}</td>
                      {['rx', 'tx'].map((dir) => (
                        <td key={dir}>
                          {providerMetric(last, w, 'wan_' + dir + '_bytes_total').toLocaleString()} B
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Panel>
          {Object.keys(last.checks).length > 0 && (
            <Panel
              title="Health checks"
              tools={
                <Badge tone={last.health === 'healthy' ? 'green' : 'amber'}>
                  {last.health} · {live ? 'live' : 'recorded'}
                </Badge>
              }
            >
              <div className="checks">
                {Object.entries(last.checks).map(([k, v]) => (
                  <div className="kv" key={k}>
                    {k.replaceAll('_', ' ')}
                    <Badge tone={v ? 'green' : 'amber'}>{v ? 'Pass' : 'Check'}</Badge>
                  </div>
                ))}
              </div>
            </Panel>
          )}
        </>
      )}
    </>
  )
}

export function Incidents({ lab, view }: { lab: Lab; view: (r: string) => void }) {
  const [filter, set] = useState('All')
  const [review, mark] = useState<Dict<boolean>>(() => JSON.parse(localStorage.getItem('og.review') || '{}'))
  const list = lab.events.filter(
    (e) => filter === 'All' || (filter === 'Resolved' ? e.state === 'resolved' : e.state !== 'resolved'),
  )
  return (
    <Panel
      title="Incident history"
      tools={
        <div className="switch">
          {['All', 'Unresolved', 'Resolved'].map((f) => (
            <button key={f} aria-pressed={filter === f} onClick={() => set(f)}>
              {f}
            </button>
          ))}
        </div>
      }
    >
      <div className="notice">
        Alertmanager · Single-ship lab · {lab.online ? 'Stored history' : 'API unavailable'} · Reviews are
        saved in this browser only. An alert can clear before routing recovers. Open telemetry to verify the
        path.
      </div>
      {list.map((e) => {
        const key = e.id + '-' + e.opened
        return (
          <div className="event" key={key}>
            <div className="row">
              <Badge tone={e.state === 'resolved' ? 'green' : 'amber'}>{e.state}</Badge>
              <b>{e.name}</b>
              <small className="push">
                #{e.id} · Run {e.run_id}
              </small>
            </div>
            <div className="muted">
              {date(e.opened)} · Opened {time(e.opened)} UTC on {wan(e.opened_provider)}
              {e.resolved
                ? ' · Cleared ' +
                  time(e.resolved) +
                  ' UTC · Last sampled path ' +
                  wan(e.resolved_provider) +
                  ' · ' +
                  (e.resolved - e.opened).toFixed(1) +
                  ' s observed'
                : ' · No recovery confirmed'}
            </div>
            <div className="row">
              <button
                className="outline"
                onClick={() =>
                  view(lab.live && lab.status?.run_id === e.run_id ? 'current' : String(e.run_id))
                }
              >
                <Activity />
                View telemetry
              </button>
              <button
                className="outline"
                aria-pressed={!!review[key]}
                onClick={() => {
                  const next = { ...review, [key]: !review[key] }
                  mark(next)
                  localStorage.setItem('og.review', JSON.stringify(next))
                }}
              >
                <CheckCheck />
                {review[key] ? 'Reviewed' : 'Mark reviewed'}
              </button>
            </div>
          </div>
        )
      })}
      {!list.length && (
        <div className="empty">{lab.online ? 'No matching incidents' : 'No history available'}</div>
      )}
    </Panel>
  )
}

export function Configs({ lab }: { lab: Lab }) {
  const [selected, pick] = useState(0)
  const snapshots = lab.runs.filter((r) => r.metadata.config_sha256)
  const run = snapshots.find((r) => r.id === selected) ?? snapshots[0]
  const earlier = run && snapshots.find((r) => r.id < run.id)
  const matched = Object.entries(change.backup_sha256).filter(
    ([n, h]) => h === (change.restored_sha256 as Dict<string>)[n],
  )
  return (
    <>
      <Panel title="Configuration rollback" tools={<Badge tone="green">Recorded · Segmented</Badge>}>
        <div className="details">
          <h3>
            {change.drift.node} / {change.drift.map}
          </h3>
          <KV name="Rehearsal">
            {change.utc.slice(0, 10)} · {utc(change.utc)} UTC
          </KV>
          <KV name="Local preference">
            {change.drift.before} → {change.drift.during} → {change.drift.before}
          </KV>
          <KV name="Ship next hop">
            {change.before.ship.gateway} → {change.during.gateway} → {change.after.ship.gateway}
          </KV>
          <KV name="SHA-256 restored">
            {matched.length} / {Object.keys(change.backup_sha256).length} routers
          </KV>
          <details>
            <summary>Compare policy hashes</summary>
            {[
              change.backup_sha256['ship-edge'],
              change.drift.sha256,
              change.restored_sha256['ship-edge'],
            ].map((h, i) => (
              <p key={i}>
                {['Backup', 'Changed', 'Restored'][i]} <code>{h}</code>
              </p>
            ))}
          </details>
        </div>
      </Panel>
      <Panel
        title="Startup snapshots"
        tools={
          run && (
            <select aria-label="Snapshot run" value={run.id} onChange={(e) => pick(Number(e.target.value))}>
              {snapshots.map((r) => (
                <option key={r.id} value={r.id}>
                  Run #{r.id} · {time(r.started)} UTC
                </option>
              ))}
            </select>
          )
        }
      >
        <div className="notice">
          Single-ship lab · Running configuration hashes{' '}
          {earlier ? 'compared with run #' + earlier.id : 'at startup'}
        </div>
        {run ? (
          <div className="scroll">
            <table>
              <thead>
                <tr>
                  <th>Router</th>
                  <th>SHA-256</th>
                  <th>Change</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(run.metadata.config_sha256).map(([n, h]) => (
                  <tr key={n}>
                    <td>{n}</td>
                    <td>
                      <code>{h}</code>
                    </td>
                    <td>
                      {!earlier
                        ? 'Baseline'
                        : earlier.metadata.config_sha256[n] === h
                          ? 'Unchanged'
                          : 'Changed'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="empty">No stored lab snapshots</div>
        )}
      </Panel>
    </>
  )
}

export function DataCentre() {
  const [idx, pick] = useState(0)
  const states = [dc.before, dc.during, dc.restored, dc.second_link.during, dc.second_link.restored]
  const current = states[idx],
    lost = idx === 1 ? 1 : idx === 3 ? 2 : 0
  return (
    <>
      <Panel title="Leaf–spine fabric" tools={<Badge>Recorded ECMP test</Badge>}>
        <div className="stages">
          {['Both paths', 'Cut spine 1', 'Restore 1', 'Cut spine 2', 'Restore 2'].map((k, i) => (
            <button key={k} className="outline" aria-pressed={idx === i} onClick={() => pick(i)}>
              {k}
            </button>
          ))}
        </div>
        <div className="fabric">
          <svg viewBox="0 0 100 100" preserveAspectRatio="none">
            {[27, 73].map((x, i) =>
              [27, 73].map((y) => (
                <line
                  key={x + '-' + y}
                  x1={x}
                  x2={y}
                  y1="18"
                  y2="82"
                  className={lost === i + 1 && y === 27 ? 'broken' : 'path0'}
                />
              )),
            )}
          </svg>
          {['Spine 1', 'Spine 2', 'Leaf 1', 'Leaf 2'].map((k, i) => (
            <div key={k} className="node" style={{ left: i % 2 ? '73%' : '27%', top: i < 2 ? '18%' : '82%' }}>
              <Waypoints />
              {k}
            </div>
          ))}
        </div>
        <div className="notice">
          {utc(current.utc)} UTC ·{' '}
          {lost ? 'Leaf 1 uplink to spine ' + lost + ' down' : 'Both uplinks available'} · Stable probes after
          convergence
        </div>
      </Panel>
      <div className="duo">
        {(['leaf1', 'leaf2'] as const).map((n) => (
          <Panel
            key={n}
            title={n + ' → ' + current.routing[n].destination}
            tools={
              <Badge>
                {current.routing[n].fib_gateway_device_weight.length}{' '}
                {current.routing[n].fib_gateway_device_weight.length === 1 ? 'path' : 'paths'}
              </Badge>
            }
          >
            <div className="details">
              {current.routing[n].fib_gateway_device_weight.map(([hop, dev, w]) => (
                <KV key={hop} name={String(dev)}>
                  {hop} · weight {w}
                </KV>
              ))}
              <p>{current.icmp[n][0]}</p>
            </div>
          </Panel>
        ))}
      </div>
    </>
  )
}
