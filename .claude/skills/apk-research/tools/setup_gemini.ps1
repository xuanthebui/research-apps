# Setup Gemini CLI + extension tao anh nanobanana (dung cho ui-redesign / clone-spec: anh PNG Intro, Premium).
# Chay trong terminal cua PO: & .\.claude\skills\apk-research\tools\setup_gemini.ps1
# Node portable o ~/tools (may khong co winget); API key luu vao bien moi truong User, khong ghi vao repo.
$ErrorActionPreference = 'Stop'
$ver = 'v22.20.0'
$node = Join-Path $HOME "tools\node-$ver-win-x64"
if (-not (Test-Path "$node\node.exe")) {
    New-Item -ItemType Directory -Force (Join-Path $HOME 'tools') | Out-Null
    $zip = Join-Path $HOME 'tools\node.zip'
    Invoke-WebRequest "https://nodejs.org/dist/$ver/node-$ver-win-x64.zip" -OutFile $zip
    Expand-Archive $zip (Join-Path $HOME 'tools') -Force; Remove-Item $zip
}
$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
if ($userPath -notlike "*$node*") { [Environment]::SetEnvironmentVariable('Path', "$node;$userPath", 'User') }
$env:Path = "$node;$env:Path"

if (-not (Get-Command gemini -ErrorAction SilentlyContinue)) { npm i -g @google/gemini-cli }
gemini --version

if (-not [Environment]::GetEnvironmentVariable('GEMINI_API_KEY', 'User')) {
    $sec = Read-Host 'Dan GEMINI_API_KEY (aistudio.google.com/apikey)' -AsSecureString
    $key = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))
    [Environment]::SetEnvironmentVariable('GEMINI_API_KEY', $key, 'User')
    $env:GEMINI_API_KEY = $key
    Write-Host 'Da luu GEMINI_API_KEY vao bien moi truong User.'
}
$env:GEMINI_API_KEY = [Environment]::GetEnvironmentVariable('GEMINI_API_KEY', 'User')

$ErrorActionPreference = 'Continue'   # gemini ghi warning ra stderr -> PS 5.1 coi la loi
$ext = Join-Path $HOME '.gemini/extensions/nanobanana'
if ((Test-Path $ext) -and -not (Test-Path "$ext\gemini-extension.json")) { Remove-Item -Recurse -Force $ext }   # ban cai do dang
if (-not (Test-Path "$ext\gemini-extension.json")) {
    Write-Host 'Extension se hoi lai API Key: dan cung key o tren.'
    gemini extensions install https://github.com/gemini-cli-extensions/nanobanana
}
gemini extensions list
Write-Host 'Gemini setup: OK'
