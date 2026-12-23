import { spawnSync } from 'node:child_process'
import { resolve, sep } from 'node:path'
import { defineConfig, type Plugin } from 'vite'
import react from '@vitejs/plugin-react'

// The document lives outside Vite's root. Rebuild only the web index on save.
const notebook: Plugin = {
  name: 'kactl-content',
  configureServer(server) {
    if (server.config.server.middlewareMode) return
    const repo = resolve(server.config.root, '..')
    const content = resolve(repo, 'content')
    server.watcher.add(content)
    server.watcher.on('all', (_, path) => {
      if (!path.startsWith(content + sep)) return
      const build = spawnSync('make', ['web-index'], { cwd: repo, encoding: 'utf8' })
      if (build.status === 0) {
        server.ws.send({ type: 'full-reload' })
      } else {
        const message = build.error?.message || build.stderr
        server.config.logger.error(message)
        server.ws.send({ type: 'error', err: { message, stack: '' } })
      }
    })
  },
}

// Project Pages URL: https://<user>.github.io/kactl/
// Override with VITE_BASE=/ for a custom domain or user site root.
export default defineConfig({
  plugins: [react(), notebook],
  base: process.env.VITE_BASE || '/kactl/',
})
