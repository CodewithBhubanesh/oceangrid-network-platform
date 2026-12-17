// Integration test against the built, local viewer. Uses an ephemeral profile.
import { chromium } from 'playwright-core'
import { strict as assert } from 'node:assert'
import { mkdir } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'

const port = Number(process.env.OCEANGRID_PORT || 8766)
const url = 'http://127.0.0.1:' + port
const shots = process.env.OG_SHOTS || fileURLToPath(new URL('../docs/screenshots/', import.meta.url))
const capture = process.argv.includes('--screenshots')
if (capture) await mkdir(shots, { recursive: true })
const browser = await chromium.launch({ channel: process.env.OG_BROWSER || 'msedge', headless: true })
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1060 } })
  const errors = []
  page.on('pageerror', e => errors.push(e.name))
  page.on('response', r => { if (r.status() >= 400) errors.push(new URL(r.url()).pathname) })
  page.setDefaultTimeout(10000)
  await page.route('**/*', route => new URL(route.request().url()).origin === url
    ? route.continue() : route.abort())
  const see = text => page.getByText(text, {exact:true}).first().waitFor()
  const go = name => page.getByRole('link',{name,exact:true}).click()
  const click = name => page.getByRole('button',{name,exact:true}).click()
  const picture = async name => {
    if (capture) await page.screenshot({ path: shots+name+'.png', fullPage:true })
  }
  await page.goto(url)
  await see('API connected')
  await see('Fleet overview')
  await page.evaluate(() => document.fonts.ready)
  await picture('fleet')
  await click('Play failover')
  await see('1 on backup')
  await see('18 / 18')
  await click('Inspect OG-05')
  await see('10.254.0.65 / 10.254.0.69')
  await page.keyboard.press('Escape')
  await go('Topology')
  await click('WAN B')
  await see('Provider-side neighbor addresses')
  await page.keyboard.press('Escape')
  await go('Data centre')
  await click('Cut spine 2')
  await see('1 path')
  await click('Restore 2')
  await see('2 paths')
  await go('Inventory')
  await page.getByRole('textbox',{name:'Search inventory'}).fill('ship-edge')
  await click('ship-edge')
  await see('IP assignments')
  await page.keyboard.press('Escape')
  await go('Incidents')
  await see('Probable cause')
  await see('Recommended action')
  await go('Configurations')
  await see('Configuration backups')
  await see('6 / 6 routers')
  await go('Settings')
  await see('Viewer only')
  await page.getByRole('button',{name:'Use light theme'}).first().click()
  await see('Controlled WAN failure')
  await go('Performance')
  await page.getByLabel('Telemetry source').selectOption('archive')
  await see('WAN interfaces')
  await picture('performance')
  await page.setViewportSize({width:375,height:820})
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  assert.deepEqual(errors,[])
  console.log('PASS viewer, replay, provider, ECMP, inventory, diagnosis, backups, settings, WAN graphs, mobile width')
} finally {
  await browser.close()
}
