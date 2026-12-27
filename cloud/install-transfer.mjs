import { cpSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const source = fileURLToPath(new URL('.', import.meta.url))
const target = source + '../outputs/SOIL-Voice-Cloud-Windows-x64-logo-v2/'
mkdirSync(target + 'transfer', { recursive: true })
function copyGuide(file) {
  const updated = readFileSync(source + file, 'utf8')
    .replaceAll('MicInterpreterCloud.exe', 'SOIL-Voice-Cloud.exe')
    .replaceAll('麥克風即時翻譯', 'SOIL Voice')
    .replaceAll('MicInterpreter-Cloud-Windows-x64.zip', '舊版 MicInterpreter-Cloud-Windows-x64.zip')
    .replaceAll('<main>', '<main><aside>本包為 SOIL Voice。部分截圖顯示更名前的舊版，請執行本包中的 SOIL-Voice-Cloud.exe。</aside>')
  writeFileSync(target + file, updated)
}
copyGuide('README.md')
cpSync(source + 'guide-images', target + 'guide-images', { recursive: true })
for (const guide of ['01_自己的電腦換機.html', '02_其他老師首次安裝.html']) {
  copyGuide(guide)
}
// Only public deployment inputs. Never copy Wrangler state or teacher settings.
const setup = target + 'cloud-setup/'
cpSync(source + 'public/languages.json', setup + 'app/languages.json')
for (const file of ['worker.js', 'wrangler.jsonc', 'package.json', 'package-lock.json',
  'public/_headers', 'public/index.html', 'public/phone.js', 'public/phone.css', 'public/languages.json']) {
  cpSync(source + file, setup + 'cloud/' + file)
}
cpSync(source + 'transfer/transfer.cjs', target + 'transfer/transfer.cjs')
// Windows PowerShell 5.1 requires a BOM for Traditional Chinese source.
writeFileSync(target + 'transfer/transfer.ps1', '\uFEFF' + readFileSync(source + 'transfer/transfer.ps1', 'utf8').replace(/^\uFEFF/, ''))
for (const [name, action] of [['匯出', 'Export'], ['匯入', 'Import']]) {
  const lines = [
    '@echo off',
    'setlocal',
    'set "PSModulePath=%SystemRoot%\\System32\\WindowsPowerShell\\v1.0\\Modules"',
    '"%SystemRoot%\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0transfer\\transfer.ps1" -Mode ' + action,
    'set "result=%errorlevel%"',
    'pause',
    'exit /b %result%',
  ]
  writeFileSync(target + name + '教師憑證.bat', lines.join('\r\n') + '\r\n', 'ascii')
}
