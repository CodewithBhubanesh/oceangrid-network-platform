import { useState } from 'react'
import {
  Activity,
  ArrowUpRight,
  Building2,
  ChevronRight,
  CircleCheck,
  Globe2,
  Maximize2,
  Minimize2,
  Network,
  RadioTower,
  Ship,
  Signal,
  TriangleAlert,
  Workflow,
} from './icons'
import coast from 'virtual:coast'
import { frames, phases, ms, utc, type Frame, type Vessel } from './data'
import { Metric, Badge, Modal, KV, Panel, Plot } from './ui'

const coords = [
  [282, 119, 56],
  [385, 241, -26],
  [599, 161, 65],
  [762, 218, -54],
  [525, 300, 21],
]
const hub = [427, 96]

function Ocean({ frame, open }: { frame: Frame; open: (s: Vessel) => void }) {
  const [focus, set] = useState(-1)
  return (
    <div className="ocean">
      <svg
        viewBox="0 0 900 350"
        preserveAspectRatio="none"
        className="sea"
        aria-label="Simulated vessel locations and logical routes to headquarters"
      >
        <defs>
          <pattern id="grid" width="50" height="50" patternUnits="userSpaceOnUse">
            <path d="M0 50V0H50" fill="none" stroke="#5d96c1" opacity=".22" />
          </pattern>
          <pattern id="landDots" width="4" height="4" patternUnits="userSpaceOnUse">
            <circle cx="1" cy="1" r=".75" fill="#76a5c7" opacity=".45" />
          </pattern>
          <path id="shore" d={coast} />
        </defs>
        <rect width="900" height="350" fill="url(#grid)" />
        <use href="#shore" fill="#213e58" stroke="#41738a" strokeWidth="1" />
        <use href="#shore" fill="url(#landDots)" />
        <g className="oceannames">
          <text x="60" y="186">
            PACIFIC
          </text>
          <text x="337" y="190">
            ATLANTIC
          </text>
          <text x="615" y="267">
            INDIAN OCEAN
          </text>
        </g>
        {coords.map(([x, y], i) => {
          const line =
            'M' +
            hub.join(' ') +
            ' Q' +
            ((x + hub[0]) / 2 + [0, -52, 15, 54, -36][i]) +
            ' ' +
            ((y + hub[1]) / 2 - [58, 32, 61, 53, 6][i]) +
            ' ' +
            x +
            ' ' +
            y
          return (
            <g
              key={i}
              opacity={focus < 0 || focus === i ? 1 : 0.19}
              stroke={frame.ships[i].primary ? '#33e1d3' : '#ffb345'}
              fill="none"
            >
              <path d={line} strokeWidth="6" opacity=".09" />
              <path d={line} strokeWidth={focus === i ? 3 : 1.9} strokeDasharray="6 5" />
            </g>
          )
        })}
      </svg>
      <div className="hub" style={{ left: hub[0] / 9 + '%', top: hub[1] / 3.5 + '%' }}>
        <Building2 size={15} />
        <b>HQ</b>
      </div>
      {frame.ships.map((s) => {
        const [x, y, r] = coords[s.i]
        return (
          <button
            key={s.id}
            className={'marker ' + (s.primary ? '' : 'backup')}
            style={{ left: x / 9 + '%', top: y / 3.5 + '%' }}
            onMouseEnter={() => set(s.i)}
            onMouseLeave={() => set(-1)}
            onClick={() => open(s)}
            aria-label={'Inspect ' + s.id}
          >
            <svg width="21" height="21" viewBox="0 0 24 24" style={{ transform: 'rotate(' + r + 'deg)' }}>
              <path d="M12 1 21 22 12 17 3 22Z" fill="currentColor" stroke="#082538" />
            </svg>
            <b>{s.id}</b>
          </button>
        )
      })}
      <div className="compass">
        N<div>↑</div>
      </div>
    </div>
  )
}

export function Fleet({
  frame,
  jump,
  topology,
  change,
  go,
}: {
  frame: Frame
  jump: (n: number) => void
  topology: boolean
  change: (b: boolean) => void
  go: (n: string) => void
}) {
  const [vessel, setVessel] = useState<number | null>(null),
    [wide, expand] = useState(false)
  const [provider, inspect] = useState<'wan-a' | 'wan-b' | null>(null)
  const [kind, setKind] = useState('Latency')
  const v = vessel == null ? null : frame.ships[vessel]
  const open = (s: Vessel) => setVessel(s.i)
  const loss = kind === 'Packet loss'
  const labels = frame.ships.map((s) => s.id)
  const bars = frame.ships.map((s) => s.rtt / Math.max(...frame.ships.map((t) => t.rtt)))
  return (
    <>
      <div className="metrics">
        <Metric
          icon={Ship}
          label="Vessels online"
          value={frame.count}
          unit={'/ ' + frame.ships.length}
          note="HQ probes answered"
          plot={frame.ships.map((s) => s.received / s.sent)}
        />
        <Metric
          icon={Workflow}
          label="BGP sessions"
          value={frame.sessions}
          unit={'/ ' + frames[0].sessions}
          note="Established peers"
          tone="blue"
          plot={Object.values(frame.state.sessions).map((p) => p.length / 6)}
        />
        <Metric
          icon={Activity}
          label="Mean latency"
          value={ms(frame.avg)}
          unit="ms"
          note="Vessel to HQ"
          tone="violet"
          plot={bars}
        />
        <Metric
          icon={Signal}
          label="Packet loss"
          value={frame.loss}
          unit="%"
          tone="green"
          note={frame.received + ' of ' + frame.sent + ' replies'}
        />
      </div>
      <div className="split">
        <Panel
          title={topology ? 'Network topology' : 'Fleet map'}
          cls={'geo ' + (wide ? 'wide' : '')}
          tools={
            <div className="row">
              <div className="switch">
                {['Map', 'Topology'].map((k, i) => (
                  <button key={k} aria-pressed={topology === !!i} onClick={() => change(!!i)}>
                    {i ? <Network /> : <Globe2 />}
                    {k}
                  </button>
                ))}
              </div>
              <button
                className="icon"
                aria-label={wide ? 'Exit expanded view' : 'Expand view'}
                onClick={() => expand(!wide)}
              >
                {wide ? <Minimize2 /> : <Maximize2 />}
              </button>
            </div>
          }
        >
          {!topology ? (
            <Ocean frame={frame} open={open} />
          ) : (
            <div className="topology">
              <svg viewBox="0 0 100 100" preserveAspectRatio="none">
                {frame.ships.map((s, i) =>
                  [27, 73].map((y, k) => (
                    <line
                      key={s.id + k}
                      x1="13"
                      y1={10 + i * 20}
                      x2="40"
                      y2={y}
                      className={s.primary === !k ? 'path' + k : !s.primary && !k ? 'broken' : ''}
                    />
                  )),
                )}
                <path className="path0" d="M40 27L67 50H89" />
                <path className={frame.index === 1 ? 'path1' : ''} d="M40 73L67 50" />
              </svg>
              {frame.ships.map((s, i) => (
                <button
                  className={'node ' + (!s.primary ? 'amber' : '')}
                  style={{ left: '13%', top: 10 + i * 20 + '%' }}
                  key={i}
                  onClick={() => open(s)}
                >
                  <Ship />
                  {s.id}
                </button>
              ))}
              {[0, 1].map((i) => (
                <button
                  key={i}
                  className="node"
                  style={{ left: '40%', top: i ? '73%' : '27%' }}
                  onClick={() => inspect(i ? 'wan-b' : 'wan-a')}
                >
                  <RadioTower />
                  WAN {i ? 'B' : 'A'}
                </button>
              ))}
              <button className="node" style={{ left: '67%' }} onClick={() => go('Routing')}>
                <Building2 />
                HQ
              </button>
              <button className="node" style={{ left: '89%' }} onClick={() => go('Data centre')}>
                <Network />
                DC
              </button>
            </div>
          )}
          <div className="mapfoot">
            <span>
              <i />
              WAN A
            </span>
            <span>
              <i />
              WAN B
            </span>
            <span className="push">
              {topology ? 'Logical paths · Select a vessel' : 'Simulated positions'}
            </span>
          </div>
        </Panel>
        <Panel
          title="Vessel status"
          tools={
            <Badge tone={frame.index === 1 ? 'amber' : 'green'}>
              {frame.index === 1 ? '1 on backup' : 'All primary'}
            </Badge>
          }
          cls="list"
        >
          <div className="vessels">
            {frame.ships.map((s) => (
              <button key={s.id} className={!s.primary ? 'selected' : ''} onClick={() => open(s)}>
                <span className="vicon">
                  <Ship />
                  <i />
                </span>
                <div>
                  <b>{s.id}</b>
                  <small>{s.site.advertised_lan}</small>
                </div>
                <div className="push">
                  <b className={s.primary ? 'teal' : 'amber'}>{s.wan}</b>
                  <small>{ms(s.rtt)} ms</small>
                </div>
                <ChevronRight />
              </button>
            ))}
          </div>
        </Panel>
        <Panel
          title="Path performance"
          tools={
            <div className="switch">
              {['Latency', 'Packet loss'].map((k) => (
                <button key={k} aria-pressed={kind === k} onClick={() => setKind(k)}>
                  {k}
                </button>
              ))}
            </div>
          }
        >
          <div className="chartNote">
            {loss ? 'Packet loss (%)' : 'Mean round trip (ms)'} · 5 probes per vessel
          </div>
          <Plot
            labels={labels}
            values={frame.ships.map((s) => (loss ? (100 * (s.sent - s.received)) / s.sent : s.rtt))}
            unit={loss ? '%' : 'ms'}
            tone={loss ? 'amber' : ''}
          />
        </Panel>
        <Panel title="Failover timeline" tools={<span className="meta">OG-05 · UTC</span>}>
          <div className="timeline">
            {frames.map((f, i) => (
              <button key={i} className={frame.index === i ? 'current' : ''} onClick={() => jump(i)}>
                <span className={i === 1 ? 'amber' : 'green'}>
                  {i === 1 ? <TriangleAlert /> : <CircleCheck />}
                </span>
                <div>
                  <b>{phases[i]}</b>
                  <small>
                    {i === 1
                      ? 'Backup path via WAN B'
                      : i === 0
                        ? 'All five vessels on WAN A'
                        : 'WAN A verified · 5/5 replies'}
                  </small>
                </div>
                <time className="push">{utc(f.state.utc)}</time>
              </button>
            ))}
          </div>
        </Panel>
      </div>
      <p className="caption">
        Recorded lab · {frame.state.utc.slice(0, 10)} · {utc(frame.state.utc)} UTC · Five vessels, two
        providers and shore infrastructure. Select a checkpoint to inspect its routes.
      </p>
      {provider && (
        <Modal
          title={provider === 'wan-a' ? 'WAN A · Primary' : 'WAN B · Backup'}
          close={() => inspect(null)}
        >
          <Badge>Fleet replay · {utc(frame.state.utc)} UTC</Badge>
          <KV name="Vessels forwarding">
            {frame.ships.filter((s) => s.primary === (provider === 'wan-a')).length} / 5
          </KV>
          <KV name="Established BGP peers">{frame.state.sessions[provider].length} / 6</KV>
          <h3>Provider-side neighbor addresses</h3>
          {frame.state.sessions[provider].map((ip) => (
            <KV key={ip} name={ip}>
              Established
            </KV>
          ))}
        </Modal>
      )}
      {v && (
        <Modal title={v.id + ' · Route detail'} close={() => setVessel(null)}>
          <Badge>{phases[frame.index]} · Replay</Badge>
          <KV name="Access LAN">{v.site.advertised_lan}</KV>
          <KV name="Selected provider">{v.wan}</KV>
          <KV name="OSPF neighbor">{v.site.ospf_full} · Full</KV>
          <KV name="Established BGP peers">{v.peers.join(' / ')}</KV>
          <KV name="HQ probe">
            {v.received}/{v.sent} replies · {ms(v.rtt)} ms
          </KV>
          <h3>Installed routes</h3>
          {Object.entries(v.site.installed).map(([k, val]) => (
            <KV key={k} name={k}>
              {val}
            </KV>
          ))}
          <button
            className="primary"
            onClick={() => {
              setVessel(null)
              go('Routing')
            }}
          >
            <ArrowUpRight />
            Compare fleet routes
          </button>
        </Modal>
      )}
    </>
  )
}
