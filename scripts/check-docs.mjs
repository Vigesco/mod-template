import { mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const website = process.argv[2] ?? '../Website'
const importer = resolve(website, 'packages/content/import.mjs')
const { collect } = await import(pathToFileURL(importer))

// The importer expects a site home page alongside the mounted mod guides.
const home = mkdtempSync(join(tmpdir(), 'vigesco-docs-'))
try {
	writeFileSync(join(home, 'index.md'), '# Home\n')
	for (const audience of ['players', 'developers']) {
		const pages = collect(home, [{
			checkout: process.cwd(),
			directory: 'docs/' + audience,
			mount: 'mod/preview',
		}])
		console.log(audience, pages.map(page => page.path))
	}
} finally {
	rmSync(home, { recursive: true, force: true })
}
