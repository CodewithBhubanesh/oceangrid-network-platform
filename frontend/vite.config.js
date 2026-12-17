import { defineConfig } from 'vite'
import { geoEquirectangular, geoPath } from 'd3-geo'
import { feature } from 'topojson-client'
import { createRequire } from 'node:module'
const require = createRequire(import.meta.url)
const atlas = require('world-atlas/land-110m.json')
const projection = geoEquirectangular()
  .scale(450 / Math.PI)
  .translate([450, 192])
  .clipExtent([
    [0, 0],
    [900, 350],
  ])
  .precision(0.5)
const land = geoPath(projection).digits(1)(feature(atlas, atlas.objects.land))
export default defineConfig({
  plugins: [
    {
      name: 'coastline',
      resolveId(id) {
        if (id === 'virtual:coast') return '\0' + id
      },
      load(id) {
        if (id === '\0virtual:coast') return 'export default ' + JSON.stringify(land)
      },
    },
  ],
  server: { proxy: { '/api': 'http://127.0.0.1:8766' } },
})
