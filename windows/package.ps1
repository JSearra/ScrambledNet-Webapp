# Builds the Microsoft Store upload (.msixbundle) from the Tauri executables.
#
# Run on Windows after:
#   npm run build
#   python windows/make_assets.py public/assets/logo.png build/windows/Assets src-tauri/icons/icon.ico
#   npx @tauri-apps/cli build --no-bundle --target x86_64-pc-windows-msvc
#   npx @tauri-apps/cli build --no-bundle --target i686-pc-windows-msvc
#   npx @tauri-apps/cli build --no-bundle --target aarch64-pc-windows-msvc
#
# The bundle is unsigned: the Store signs it. To install it locally, sign a copy
# with a certificate whose subject matches the manifest's Publisher.
param(
    [string[]]$Architectures = @('x64', 'x86', 'arm64'),
    [string]$OutDir = 'build/windows',
    # Raise this to resubmit the same game version with a different package.
    [ValidateRange(0, 99)][int]$Revision = 0
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

# The Store needs four version parts with the last one 0, and never accepts a version
# twice. Game version X.Y.Z becomes X.Y.(Z*100 + Revision).0, e.g. 1.3.2 -> 1.3.200.0.
$gameVersion = [version](Get-Content package.json -Raw | ConvertFrom-Json).version
$version = '{0}.{1}.{2}.0' -f $gameVersion.Major, $gameVersion.Minor, ($gameVersion.Build * 100 + $Revision)
Write-Host "Game version $gameVersion, package version $version"


$sdkBin = Get-ChildItem 'C:\Program Files (x86)\Windows Kits\10\bin\10.*\x64\makeappx.exe' |
    Sort-Object { [version]$_.Directory.Parent.Name } | Select-Object -Last 1 | ForEach-Object Directory
if (-not $sdkBin) { throw 'Windows SDK (makeappx.exe) not found' }
$makeappx = Join-Path $sdkBin 'makeappx.exe'
$makepri = Join-Path $sdkBin 'makepri.exe'
Write-Host "Windows SDK tools: $sdkBin"

function Invoke-Tool([string]$exe, [string[]]$arguments) {
    & $exe @arguments
    if ($LASTEXITCODE -ne 0) { throw "$(Split-Path -Leaf $exe) failed with exit code $LASTEXITCODE" }
}

$assets = Join-Path $OutDir 'Assets'
if (-not (Test-Path (Join-Path $assets 'StoreLogo.scale-100.png'))) { throw "Images missing in ${assets}: run make_assets.py first" }

# MakePri config: the default one, without the <packaging> section, which would
# split the images into separate resource packages.
$priConfig = Join-Path $OutDir 'priconfig.xml'
Invoke-Tool $makepri @('createconfig', '/cf', $priConfig, '/dq', 'en-US', '/pv', '10.0.0', '/o')
[xml]$cfg = Get-Content $priConfig
$packaging = $cfg.SelectSingleNode('/resources/packaging')
if ($packaging) { [void]$cfg.resources.RemoveChild($packaging) }
$cfg.Save((Resolve-Path $priConfig))

$triples = @{ x64 = 'x86_64-pc-windows-msvc'; x86 = 'i686-pc-windows-msvc'; arm64 = 'aarch64-pc-windows-msvc' }
$msixDir = Join-Path $OutDir 'msix'
Remove-Item $msixDir -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory $msixDir | Out-Null

foreach ($arch in $Architectures) {
    $exe = "src-tauri/target/$($triples[$arch])/release/scrambled-net.exe"
    if (-not (Test-Path $exe)) { throw "$exe not found: build it with tauri first" }

    $layout = Join-Path $OutDir "layout-$arch"
    Remove-Item $layout -Recurse -Force -ErrorAction SilentlyContinue
    New-Item -ItemType Directory $layout | Out-Null
    Copy-Item $exe $layout
    Copy-Item $assets (Join-Path $layout 'Assets') -Recurse
    (Get-Content windows/AppxManifest.xml -Raw).Replace('@VERSION@', $version).Replace('@ARCH@', $arch) |
        Set-Content (Join-Path $layout 'AppxManifest.xml') -Encoding UTF8

    Invoke-Tool $makepri @('new', '/pr', $layout, '/cf', $priConfig, '/mn', (Join-Path $layout 'AppxManifest.xml'),
        '/of', (Join-Path $layout 'resources.pri'), '/o')
    Invoke-Tool $makeappx @('pack', '/d', $layout, '/p', (Join-Path $msixDir "ScrambledNet_${version}_$arch.msix"), '/o')
}

$bundle = Join-Path $OutDir "ScrambledNet_$version.msixbundle"
Invoke-Tool $makeappx @('bundle', '/d', $msixDir, '/p', $bundle, '/bv', $version, '/o')
Write-Host "Built $bundle"
