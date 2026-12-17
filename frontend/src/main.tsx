import { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import {
  Activity,
  BookOpen,
  Boxes,
  CheckCircle2,
  TriangleAlert,
  ChevronRight,
  CircleHelp,
  Clock3,
  History,
  LayoutDashboard,
  Menu,
  Moon,
  Network,
  Pause,
  Play,
  Radio,
  Route,
  Server,
  ShieldAlert,
  Sun,
  Waves,
  X,
} from './icons'
import { frames, phases, time, useLab } from './data'
import { Fleet } from './Fleet'
import { Configs, DataCentre, Devices, Incidents, Performance, Routes } from './Operations'
import { Badge, Modal } from './ui'
import SettingsIcon from 'lucide-react/icons/settings'
import { Settings, Findings, Backups } from './Release'
import './style.css'

const nav = [
  { label: 'Overview', icon: LayoutDashboard },
  { label: 'Topology', icon: Network },
  { label: 'Routing', icon: Route },
  { label: 'Data centre', icon: Server },
  { label: 'Performance', icon: Activity },
  { label: 'Inventory', icon: Boxes },
  { label: 'Incidents', icon: ShieldAlert },
  { label: 'Configurations', icon: History },
  { label: 'Settings', icon: SettingsIcon },
]
function current() {
  const id = location.hash.slice(1)
  return nav.find((n) => anchor(n.label) === id)?.label || 'Overview'
}
const anchor = (s: string) => s.toLowerCase().replace(' ', '-')
function Clock() {
  const [now, set] = useState(Date.now())
  useEffect(() => {
    const t = setInterval(() => set(Date.now()), 1000)
    return () => clearInterval(t)
  }, [])
  return (
    <span className="clock">
      <Clock3 />
      {time(now / 1000)} UTC
    </span>
  )
}

function App() {
  const [page, setPage] = useState(current),
    [light, setLight] = useState(localStorage.getItem('og.theme') === 'light')
  const [drawer, display] = useState(false),
    [help, guide] = useState(false)
  const [stage, setStage] = useState(0),
    [play, animate] = useState(false)
  const [source, select] = useState('current')
  const lab = useLab()
  function toggleTheme() {
    setLight(!light)
    localStorage.setItem('og.theme', light ? 'dark' : 'light')
  }
  const overview = page === 'Overview' || page === 'Topology'
  const replay = overview || page === 'Routing'
  const go = (p: string) => {
    location.hash = anchor(p)
    setPage(p)
    display(false)
    if (!['Topology', 'Overview', 'Routing'].includes(p)) animate(false)
    window.scrollTo(0, 0)
  }
  useEffect(() => {
    const handle = () => {
      setPage(current())
      display(false)
    }
    window.addEventListener('hashchange', handle)
    return () => window.removeEventListener('hashchange', handle)
  }, [])
  useEffect(() => {
    if (!play) return
    const t = window.setTimeout(
      () => {
        if (stage === 1) animate(false)
        setStage((i) => Math.min(2, i + 1))
      },
      stage === 0 ? 2600 : 4800,
    )
    return () => clearTimeout(t)
  }, [stage, play])
  const jump = (n: number) => {
    animate(false)
    setStage(n)
  }
  const view = (id: string) => {
    select(id)
    go('Performance')
  }
  const unresolved = lab.events.filter((e) => e.state !== 'resolved').length
  return (
    <div className={'app ' + (light ? 'light ' : '') + (drawer ? 'drawer' : '')}>
      {drawer && <button className="shade" aria-label="Close navigation" onClick={() => display(false)} />}
      <aside>
        <a href="#overview" className="brand" onClick={() => go('Overview')}>
          <svg width="36" height="36" viewBox="0 0 40 40" aria-hidden="true">
            <path fill="#2de1ce" d="M20 1 37 11V22L29 18V15L20 10 11 15V20L3 16V11Z" />
            <path fill="#2de1ce" d="M3 20 Q11 15 20 21T37 21V27Q29 33 20 27T3 26Z" />
            <path fill="#4c9fff" d="M3 29Q11 24 20 30T37 30L20 40Z" />
          </svg>
          OceanGrid
        </a>
        <nav>
          {nav.map(({ label, icon: Icon }, i) => (
            <div key={label}>
              {(i === 0 || i === 4) && <div className="group">{i ? 'Operations' : 'Network'}</div>}
              <a
                href={'#' + anchor(label)}
                aria-current={page === label ? 'page' : undefined}
                onClick={(e) => {
                  e.preventDefault()
                  if (label === 'Performance') select('current')
                  go(label)
                }}
              >
                <Icon />
                {label}
                {label === 'Incidents' && unresolved > 0 && <em aria-hidden="true">{unresolved}</em>}
              </a>
            </div>
          ))}
        </nav>
        <div className="bottom">
          <button
            className="guide"
            onClick={() => {
              display(false)
              guide(true)
            }}
          >
            <BookOpen />
            Demo guide
            <ChevronRight className="push" />
          </button>
          <button className="connection" onClick={() => view('current')}>
            <Radio />
            <div>
              <b>{lab.signal}</b>
              <small>
                {lab.online ? 'API connected' : lab.online === null ? 'Checking API' : 'Reconnect pending'}
              </small>
            </div>
            <i className={lab.live ? 'bright' : ''} />
          </button>
        </div>
      </aside>
      <div className="shell">
        <header>
          <button className="icon menu" aria-label="Open navigation" onClick={() => display(true)}>
            <Menu />
          </button>
          <div className="crumb">
            <Waves />
            Network operations
            <ChevronRight />
            <b>{page}</b>
          </div>
          <div className="push row">
            <Clock />
            <button className="icon" aria-label="Open demo guide" onClick={() => guide(true)}>
              <CircleHelp />
            </button>
            <button
              className="icon"
              aria-label={'Use ' + (light ? 'dark' : 'light') + ' theme'}
              onClick={toggleTheme}
            >
              {light ? <Moon /> : <Sun />}
            </button>
          </div>
        </header>
        <main>
          <div className="title">
            <div>
              <h1>
                {page === 'Overview'
                  ? 'Fleet overview'
                  : page === 'Topology'
                    ? 'Network topology'
                    : page === 'Performance'
                      ? 'WAN performance'
                      : page}
              </h1>
              <p>
                {replay
                  ? 'Five-vessel enterprise network'
                  : page === 'Performance'
                    ? 'Ship 01 to headquarters · Edge telemetry'
                    : page === 'Data centre'
                      ? 'Redundant eBGP underlay · Six-node lab'
                      : page === 'Configurations'
                        ? 'Configuration history and rollback verification'
                        : page === 'Inventory'
                          ? 'Interfaces, BGP sessions and OSPF adjacency'
                          : page === 'Settings'
                            ? 'Local preferences and operator access'
                            : 'Network alerts and verified recoveries'}
              </p>
            </div>
            <div className="row">
              {replay ? (
                <>
                  <Badge tone="blue">Fleet replay</Badge>
                  <button
                    className="primary"
                    onClick={() => {
                      if (!play) setStage(0)
                      animate(!play)
                    }}
                  >
                    {play ? <Pause /> : <Play />}
                    {play ? 'Stop replay' : 'Play failover'}
                  </button>
                </>
              ) : (
                page !== 'Data centre' &&
                page !== 'Configurations' && <Badge tone={lab.live ? 'green' : ''}>{lab.signal}</Badge>
              )}
            </div>
          </div>
          {replay && (stage > 0 || play) && (
            <div className={'banner ' + (stage === 1 ? 'amber' : '')}>
              {stage === 1 ? <TriangleAlert /> : <CheckCircle2 />}
              <span aria-live="polite">
                <b>{phases[stage]}</b> ·{' '}
                {
                  [
                    '18 sessions established. Watching OG-05.',
                    'OG-05 uses WAN B. Four other vessels remain on A.',
                    'All 18 sessions restored. OG-05 reaches HQ on WAN A.',
                  ][stage]
                }
              </span>
              <button className="icon push" aria-label="Reset replay" onClick={() => jump(0)}>
                <X />
              </button>
            </div>
          )}
          {overview && (
            <Fleet
              frame={frames[stage]}
              jump={jump}
              topology={page === 'Topology'}
              change={(v) => go(v ? 'Topology' : 'Overview')}
              go={go}
            />
          )}
          {page === 'Routing' && <Routes f={frames[stage]} jump={jump} />}
          {page === 'Data centre' && <DataCentre />}
          {page === 'Performance' && <Performance lab={lab} source={source} setSource={select} />}
          {page === 'Inventory' && <Devices lab={lab} />}
          {page === 'Incidents' && <Incidents lab={lab} view={view} />}
          {page === 'Incidents' && <Findings lab={lab} />}
          {page === 'Configurations' && <Configs lab={lab} />}
          {page === 'Configurations' && <Backups />}
          {page === 'Settings' && (
            <Settings lab={lab} light={light} theme={toggleTheme} view={() => view('current')} />
          )}
        </main>
      </div>
      {help && (
        <Modal title="A five-minute tour" close={() => guide(false)}>
          <p>
            OceanGrid runs real routing software in an isolated maritime lab. Positions are illustrative.
            Replay controls never change a network.
          </p>
          {[
            [
              'Overview',
              'Play failover',
              'Watch OG-05 switch to WAN B and recover. Select a vessel to inspect its routes.',
            ],
            [
              'Data centre',
              'Test the recorded fabric',
              'Step through each uplink failure and compare the surviving next hops.',
            ],
            [
              'Performance',
              'Inspect WAN measurements',
              'Choose a recorded run or the live lab. The single-ship lab is separate from the fleet.',
            ],
            [
              'Incidents',
              'Trace an incident',
              'Check when the primary alert cleared, then open its telemetry.',
            ],
            [
              'Configurations',
              'Verify rollback',
              'Compare six router checksums before and after a policy change.',
            ],
          ].map(([p, title, body], i) => (
            <button
              className="tour"
              key={p}
              onClick={() => {
                guide(false)
                go(p)
                if (i === 0) {
                  setStage(0)
                  animate(true)
                }
                if (i === 2) select(lab.live ? 'current' : 'archive')
              }}
            >
              <b>
                {i + 1}. {title}
              </b>
              <small>{body}</small>
            </button>
          ))}
          <p className="muted">
            For live observation, run <code>~/.venvs/oceangrid-api/bin/python lab/collect.py --watch</code> in
            Ubuntu with no lab already deployed.
          </p>
        </Modal>
      )}
    </div>
  )
}
createRoot(document.getElementById('root')!).render(<App />)
