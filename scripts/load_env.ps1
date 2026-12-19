$envFile = Join-Path $PSScriptRoot '..\.env'
Get-Content $envFile | ForEach-Object {
  if ($_ -match '^\s*([^#=][^=]*)=(.*)$') {
    [Environment]::SetEnvironmentVariable($matches[1].Trim(), $matches[2].Trim(), 'Process')
  }
}
Write-Host "Loaded .env into this terminal"
