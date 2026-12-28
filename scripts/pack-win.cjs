const { createHash } = require('node:crypto')
const { execFileSync } = require('node:child_process')
const fs = require('node:fs')
const path = require('node:path')

const CLOUDFLARED_URL = 'https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe'
const FORBIDDEN_PATTERNS = [/\.dpapi($|\.)/i, /\.micteacher$/i, /^\.env($|\.)/i, /\.log$/i]

const root = path.resolve(__dirname, '..')
const rootVersion = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8')).version
const outputsDir = path.join(root, 'outputs')
const outputSuffix = process.env.SOIL_VOICE_BUILD_SUFFIX || `v${rootVersion}`
if (!/^[a-z0-9.-]+$/i.test(outputSuffix)) throw new Error('Invalid SOIL_VOICE_BUILD_SUFFIX')
const portableDir = path.join(outputsDir, `SOIL-Voice-Windows-x64-${outputSuffix}`)
const cacheDir = path.join(outputsDir, '.cache')
const cloudflaredCache = path.join(cacheDir, 'cloudflared.exe')
const stageAppDir = path.join(outputsDir, '.stage-app')
const stageZipDir = path.join(outputsDir, '.stage-zip')
const stagedPortableDir = path.join(stageZipDir, 'SOIL-Voice')
const zipPath = path.join(outputsDir, `SOIL-Voice-Windows-x64-${outputSuffix}.zip`)
const shaPath = `${zipPath}.sha256`

function sha256(filePath) {
  const hash = createHash('sha256')
  hash.update(fs.readFileSync(filePath))
  return hash.digest('hex').toUpperCase()
}

function assertCleanTree(dir) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const fullPath = path.join(dir, entry.name)
    if (FORBIDDEN_PATTERNS.some((pattern) => pattern.test(entry.name))) {
      throw new Error(`Refusing to package sensitive or log file: ${fullPath}`)
    }
    if (entry.isDirectory()) assertCleanTree(fullPath)
  }
}

async function ensureCloudflared() {
  fs.mkdirSync(cacheDir, { recursive: true })
  const existing = path.join(portableDir, 'resources', 'cloudflared.exe')
  if (fs.existsSync(existing) && fs.statSync(existing).size > 1_000_000) {
    fs.copyFileSync(existing, cloudflaredCache)
    return cloudflaredCache
  }
  if (fs.existsSync(cloudflaredCache) && fs.statSync(cloudflaredCache).size > 1_000_000) {
    return cloudflaredCache
  }
  console.log('Downloading cloudflared.exe...')
  const response = await fetch(CLOUDFLARED_URL)
  if (!response.ok) {
    throw new Error(`Failed to download cloudflared.exe: HTTP ${response.status}`)
  }
  const tmpPath = `${cloudflaredCache}.tmp`
  fs.writeFileSync(tmpPath, Buffer.from(await response.arrayBuffer()))
  fs.renameSync(tmpPath, cloudflaredCache)
  return cloudflaredCache
}

function resolvePackageDir(fromDir, name) {
  let current = fromDir
  while (true) {
    const candidate = path.join(current, 'node_modules', ...name.split('/'))
    if (fs.existsSync(path.join(candidate, 'package.json'))) return candidate
    const parent = path.dirname(current)
    if (parent === current) return undefined
    current = parent
  }
}

function stageProductionDependencies(rootPkg, destRoot) {
  const queue = Object.keys(rootPkg.dependencies || {}).map((name) => ({ from: root, name, optional: false }))
  const copied = new Set()

  while (queue.length > 0) {
    const { from, name, optional } = queue.shift()
    const sourceDir = resolvePackageDir(from, name)
    if (!sourceDir) {
      if (optional) continue
      throw new Error(`Missing production dependency "${name}" (resolved from ${from})`)
    }
    const realSource = fs.realpathSync(sourceDir)
    const relativeTarget = path.relative(root, sourceDir)
    if (relativeTarget.startsWith('..')) {
      throw new Error(`Dependency outside project root is not supported: ${sourceDir}`)
    }
    if (copied.has(relativeTarget)) continue
    copied.add(relativeTarget)

    const targetDir = path.join(destRoot, relativeTarget)
    fs.mkdirSync(path.dirname(targetDir), { recursive: true })
    fs.cpSync(realSource, targetDir, {
      recursive: true,
      filter: (src) => path.basename(src) !== 'node_modules',
    })

    const pkg = JSON.parse(fs.readFileSync(path.join(realSource, 'package.json'), 'utf8'))
    for (const dep of Object.keys(pkg.dependencies || {})) {
      queue.push({ from: sourceDir, name: dep, optional: false })
    }
    for (const dep of Object.keys(pkg.optionalDependencies || {})) {
      queue.push({ from: sourceDir, name: dep, optional: true })
    }
  }
}

function createZipArchive() {
  fs.rmSync(zipPath, { force: true })
  const py = [
    'import os, sys, zipfile',
    'zip_path, base_dir, folder = sys.argv[1], sys.argv[2], sys.argv[3]',
    'src = os.path.join(base_dir, folder)',
    'with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:',
    '    for dirpath, _, filenames in os.walk(src):',
    '        for fn in sorted(filenames):',
    '            full = os.path.join(dirpath, fn)',
    '            arc = os.path.relpath(full, base_dir).replace(os.sep, "/")',
    '            zf.write(full, arc)',
  ].join('\n')
  execFileSync('python', ['-c', py, zipPath, stageZipDir, 'SOIL-Voice'], {
    stdio: 'inherit',
  })
}

function applyWindowsIcon(executable) {
  const editor = process.env.SOIL_VOICE_RCEDIT
  if (!editor || !fs.existsSync(editor)) throw new Error('Set SOIL_VOICE_RCEDIT to a Windows rcedit.exe path')
  execFileSync(editor, [executable, '--set-icon', path.join(root, 'app', 'soil-voice.ico')], { stdio: 'inherit' })
}

async function main() {
  const asar = require('@electron/asar')
  if (process.platform !== 'win32') {
    throw new Error('scripts/pack-win.cjs must be run on Windows x64.')
  }
  const electronExe = require('electron')
  const electronDist = path.dirname(electronExe)
  if (!fs.existsSync(electronExe)) {
    throw new Error('Electron binary not found. Run "node node_modules/electron/install.js" first.')
  }

  const rootPkg = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8'))
  const cloudflaredPath = await ensureCloudflared()

  fs.rmSync(stageAppDir, { recursive: true, force: true })
  fs.rmSync(stageZipDir, { recursive: true, force: true })
  fs.mkdirSync(stageAppDir, { recursive: true })

  fs.cpSync(path.join(root, 'app'), path.join(stageAppDir, 'app'), { recursive: true })
  const packagedManifest = {
    name: rootPkg.name,
    productName: rootPkg.productName,
    version: rootPkg.version,
    private: true,
    main: rootPkg.main,
    dependencies: rootPkg.dependencies,
  }
  fs.writeFileSync(path.join(stageAppDir, 'package.json'), JSON.stringify(packagedManifest, null, 2) + '\n')
  stageProductionDependencies(rootPkg, stageAppDir)
  assertCleanTree(stageAppDir)

  fs.mkdirSync(stageZipDir, { recursive: true })
  fs.cpSync(electronDist, stagedPortableDir, { recursive: true })
  fs.renameSync(path.join(stagedPortableDir, 'electron.exe'), path.join(stagedPortableDir, 'SOIL-Voice.exe'))
  applyWindowsIcon(path.join(stagedPortableDir, 'SOIL-Voice.exe'))
  fs.rmSync(path.join(stagedPortableDir, 'resources', 'default_app.asar'), { force: true })

  const appAsarPath = path.join(stagedPortableDir, 'resources', 'app.asar')
  await asar.createPackage(stageAppDir, appAsarPath)
  fs.copyFileSync(cloudflaredPath, path.join(stagedPortableDir, 'resources', 'cloudflared.exe'))
  fs.copyFileSync(path.join(root, 'docs', 'SOIL-Voice-使用指南-v2.html'), path.join(stagedPortableDir, 'SOIL-Voice-使用指南.html'))
  fs.writeFileSync(path.join(stagedPortableDir, '使用說明.txt'),
    'SOIL Voice 本機版\r\n請完整解壓縮後執行 SOIL-Voice.exe。\r\n選擇麥克風與目標語言，輸入 Gemini 金鑰後開始翻譯。\r\n此版本沿用同一 Windows 帳戶的原 MicInterpreter 設定。\r\n')

  console.log('Creating SOIL Voice portable ZIP...')
  createZipArchive()

  fs.rmSync(portableDir, { recursive: true, force: true })
  fs.renameSync(stagedPortableDir, portableDir)
  fs.rmSync(stageAppDir, { recursive: true, force: true })
  fs.rmSync(stageZipDir, { recursive: true, force: true })

  const zipHash = sha256(zipPath)
  const asarHash = sha256(path.join(portableDir, 'resources', 'app.asar'))
  fs.writeFileSync(shaPath, `${zipHash}  ${path.basename(zipPath)}\n`)

  const zipSizeMb = (fs.statSync(zipPath).size / (1024 * 1024)).toFixed(1)
  console.log(`Portable folder: ${portableDir}`)
  console.log(`Portable ZIP:    ${zipPath} (${zipSizeMb} MB)`)
  console.log(`app.asar SHA256: ${asarHash}`)
  console.log(`ZIP SHA256:      ${zipHash}`)
}

module.exports = { stageProductionDependencies, assertCleanTree, applyWindowsIcon }

if (require.main === module) {
  main().catch((error) => {
    console.error(error)
    process.exit(1)
  })
}
