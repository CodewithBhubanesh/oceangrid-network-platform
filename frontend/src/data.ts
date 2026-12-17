import { useEffect, useState } from 'react'
import fleet from '../../evidence/day1-fleet-5.json'
import baseline from '../../evidence/day2-api.json'
import drill from '../../evidence/monitoring.json'

export type Dict<T> = Record<string, T>
export const time = (ts: number) => new Date(ts * 1000).toISOString().slice(11, 19)
export const date = (ts: number) => new Date(ts * 1000).toISOString().slice(0, 10)
export const utc = (iso: string) => time(Date.parse(iso) / 1000)
export const ms = (n?: number | null) => (n == null ? '—' : n.toFixed(3))
export const wan = (s?: string | null) => (s ? s.toUpperCase().replace('-', ' ') : 'No route')
export const shipId = (i: number) => 'OG-0' + i
export const phases = ['Primary online', 'WAN A lost', 'Primary restored']
export const frames = [fleet.healthy, fleet.cut, fleet.recovered].map((state, index) => {
  const ships = Object.entries(state.data_plane).map(([key, packets], i) => {
    const site = state.sites[key as keyof typeof state.sites]
    const [sent, received] = packets.hq[0].match(/\d+/g)!.map(Number)
    const [min, rtt, max] = packets.hq[1].split(' = ')[1].split('/').map(Number)
    const gateway = (site.installed as Dict<string>)['10.100.50.0/24']
    // Each ship has a /31 to each provider, with A at offset 1 in its block.
    const primary = gateway === '10.254.0.' + (i * 16 + 1)
    return {
      id: shipId(i + 1),
      key,
      i,
      site,
      packets,
      sent,
      received,
      min,
      rtt,
      max,
      gateway,
      primary,
      wan: primary ? 'WAN A' : 'WAN B',
      peers: state.sessions[key as keyof typeof state.sessions],
    }
  })
  const sent = ships.reduce((a, s) => a + s.sent, 0),
    received = ships.reduce((a, s) => a + s.received, 0)
  return {
    ships,
    index,
    state,
    sent,
    received,
    loss: (100 * (sent - received)) / sent,
    count: ships.filter((s) => s.received > 0).length,
    sessions: Object.values(state.sessions).flat().length / 2,
    avg: ships.reduce((sum, s) => sum + s.rtt, 0) / ships.length,
  }
})
export type Frame = (typeof frames)[number]
export type Vessel = Frame['ships'][number]
export interface Device {
  role: string
  asn: number | null
  ports: Dict<string>
  router_id: string | null
}
export interface Sample {
  measured: number
  provider: string | null
  metrics: Dict<number>
  health: string
  alerts: string[] | null
  checks: Dict<boolean>
  containers?: Dict<string>
  bgp?: Dict<Dict<string> | null>
  ospf?: Dict<{ neighbor: string; state: string; route: { dst: string; gateway: string } } | null>
}
export interface Run {
  id: number
  state: string
  mode: string
  started: number
  metadata: { devices: Dict<Device>; config_sha256: Dict<string> }
}
export interface Incident {
  id: number
  run_id: number
  opened: number
  resolved: number | null
  name: string
  opened_provider: string | null
  resolved_provider: string | null
  state: string
}
interface Status {
  live: boolean
  health: string
  mode: string | null
  state: string
  run_id: number | null
  last_sample: Sample | null
}
export const recorded = baseline.run.metadata
export const archive: Sample[] = drill.samples.map((m) => {
  const a = m['og_provider_in_use{provider="wan-a"}']
  return {
    measured: m.og_sample_timestamp_seconds,
    metrics: m,
    provider: a ? 'wan-a' : 'wan-b',
    checks: {},
    health: 'recorded',
    alerts: null,
  }
})
export const providerMetric = (s: Sample, w: string, field: string) =>
  s.metrics['og_' + field + '{provider="' + w + '"}']
export async function get<T>(path: string): Promise<T> {
  const r = await fetch('/api/' + path, { signal: AbortSignal.timeout(4500), cache: 'no-store' })
  if (!r.ok) throw new Error(String(r.status))
  return r.json()
}
export function useLab() {
  const [lab, set] = useState<{
    online: boolean | null
    status?: Status
    runs: Run[]
    events: Incident[]
    inventory?: { run_id: number | null; devices: Dict<Device> }
    rows: Sample[]
  }>({ online: null, runs: [], events: [], rows: [] })
  useEffect(() => {
    let active = true,
      timer: number,
      key = ''
    async function poll() {
      try {
        const s = await get<Status>('status')
        const id = [s.run_id, s.state, s.health, s.last_sample?.measured].join(':')
        if (id !== key) {
          const [runs, events, inventory, rows] = await Promise.all([
            get<Run[]>('runs?limit=30'),
            get<Incident[]>('incidents?limit=100'),
            get<{ run_id: number | null; devices: Dict<Device> }>('devices'),
            s.run_id ? get<Sample[]>('telemetry?limit=100&run_id=' + s.run_id) : [],
          ])
          if (inventory.run_id !== s.run_id || rows[0]?.measured !== s.last_sample?.measured) return
          if (active) set({ online: true, status: s, runs, events, inventory, rows: rows.reverse() })
          key = id
        }
      } catch {
        key = ''
        if (active) set((l) => ({ ...l, online: false }))
      } finally {
        if (active) timer = window.setTimeout(poll, 2200)
      }
    }
    poll()
    return () => {
      active = false
      clearTimeout(timer)
    }
  }, [])
  const live = Boolean(lab.online && lab.status?.live)
  return {
    ...lab,
    live,
    signal:
      lab.online === null
        ? 'Connecting'
        : !lab.online
          ? 'API offline'
          : live
            ? 'Live lab'
            : lab.status?.health === 'stale'
              ? 'Collector stale'
              : lab.status?.health === 'starting'
                ? 'Starting'
                : 'Lab offline',
  }
}
export type Lab = ReturnType<typeof useLab>
