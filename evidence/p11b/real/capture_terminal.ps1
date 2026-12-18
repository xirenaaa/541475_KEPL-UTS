param([ValidateSet('Red','Green','History','Docker')][string]$Mode)

$ErrorActionPreference = 'Continue'
$env:PAO_DISABLE = 'true'
$env:PATH = "$env:LOCALAPPDATA/Programs/DockerDesktop/resources/bin;$env:PATH"
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$Host.UI.RawUI.WindowTitle = "P11b - $Mode - Eksekusi asli"
try {
    $buffer = $Host.UI.RawUI.BufferSize
    $buffer.Width = 130
    $buffer.Height = 3000
    $Host.UI.RawUI.BufferSize = $buffer
    $window = $Host.UI.RawUI.WindowSize
    $window.Width = 130
    $window.Height = 39
    $Host.UI.RawUI.WindowSize = $window
} catch { }

$repo = 'D:\TRPL UGM\SEM 5\KEPL UTS'
$out = Join-Path $repo 'evidence\p11b\real'
Clear-Host
Write-Host "P11b | Falah Auladi | 24/541475/SV/24912"
Write-Host "Pengambilan ulang bukti: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
if ($Mode -eq 'Red') {
    Set-Location 'D:\tmp\p11b-format-revision\red-checkout\backend'
    Write-Host 'Checkout terpisah sebelum implementasi API:'
    git log -1 --oneline
    Write-Host 'php artisan test --filter=fourth_different_favorite_is_rejected_with_422'
    php artisan test --filter=fourth_different_favorite_is_rejected_with_422 --colors=always
    Write-Host "Exit code: $LASTEXITCODE"
} elseif ($Mode -eq 'Green') {
    Set-Location (Join-Path $repo 'backend')
    Write-Host 'Kode setelah implementasi; file tes sama dengan commit 8e5004e.'
    Write-Host 'php artisan test --filter=FavoriteTest'
    php artisan test --filter=FavoriteTest --colors=always
    Write-Host "Exit code: $LASTEXITCODE"
    Write-Host 'git diff 8e5004e HEAD -- tests/Feature/FavoriteTest.php (harus kosong)'
    git diff 8e5004e HEAD -- tests/Feature/FavoriteTest.php
} elseif ($Mode -eq 'History') {
    Set-Location $repo
    Write-Host 'git log --reverse --oneline d24e456..HEAD'
    git log --reverse --oneline d24e456..HEAD
    Write-Host ''
    Write-Host 'git diff 8e5004e HEAD -- backend/tests/Feature/FavoriteTest.php'
    git diff 8e5004e HEAD -- backend/tests/Feature/FavoriteTest.php
    Write-Host ''
    Write-Host 'File tes merah dan hijau: SHA256'
    (Get-FileHash (Join-Path $repo 'backend/tests/Feature/FavoriteTest.php')).Hash
} else {
    Set-Location $repo
    Write-Host 'docker compose ps'
    docker compose ps --format 'table {{.Name}}\t{{.Service}}\t{{.Status}}'
    Write-Host ''
    Write-Host 'curl.exe http://localhost:8080/api/health'
    curl.exe --silent --show-error http://localhost:8080/api/health
    Write-Host ''
    Write-Host ''
    Write-Host 'docker compose exec -T backend php artisan migrate:status'
    docker compose exec -T backend php artisan migrate:status --no-ansi
}
Write-Host ''
Write-Host 'Eksekusi selesai. Jendela ini dibiarkan terbuka untuk screenshot asli.'
$null = Read-Host 'Tekan Enter setelah pengambilan screenshot selesai'
