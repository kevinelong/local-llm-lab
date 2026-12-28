# Two-hourly breaking-news poll for the local LLM lab.
# Registered as the Windows scheduled task "omp-release-poll" (every 2 hours).
# Reads only (no downloads, no inference). Writes:
#   logs/release-poll-state.json  last seen state
#   logs/release-poll.log         one line per run
#   logs/release-poll-new.md      deltas since the previous poll (overwritten on change)
# Checks the Tier 0 endpoints from tools/scan-topics.md:
#   - llama.cpp releases (including prereleases; releases/latest skips them) and master commit
#   - Hugging Face newest models by createdAt
param(
  [string]$Repo = 'C:\Users\kevin\local-llm-lab',
  [int]$HfLimit = 40
)

$ErrorActionPreference = 'Stop'
try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12 } catch {}
$logDir = Join-Path $Repo 'logs'
if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir | Out-Null }
$statePath = Join-Path $logDir 'release-poll-state.json'
$logPath = Join-Path $logDir 'release-poll.log'
$newPath = Join-Path $logDir 'release-poll-new.md'
$now = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
$nowIso = (Get-Date).ToString('s')

function Add-Log([string]$line) {
  Add-Content -LiteralPath $logPath -Value ("[$now] $line") -Encoding ASCII
}

function Fetch-Json([string]$uri, [hashtable]$headers) {
  $last = $null
  for ($i = 1; $i -le 4; $i++) {
    try {
      return Invoke-RestMethod -Uri $uri -Headers $headers -TimeoutSec 30
    } catch {
      $last = $_
      Add-Log ("retry $i for $uri : " + $_.Exception.Message)
      Start-Sleep -Seconds (2 * $i)
    }
  }
  $raw = (& curl.exe -s --max-time 40 -H "User-Agent: omp-release-poll" $uri) -join "`n"
  if ($LASTEXITCODE -eq 0 -and $raw) {
    Add-Log ("curl fallback ok for $uri")
    return ($raw | ConvertFrom-Json)
  }
  throw $last
}

try {
  $ghHeaders = @{ 'User-Agent' = 'omp-release-poll'; 'Accept' = 'application/vnd.github+json' }
  $releases = Fetch-Json 'https://api.github.com/repos/ggml-org/llama.cpp/releases?per_page=15' $ghHeaders
  $sorted = @($releases | Sort-Object { [datetime]$_.published_at } -Descending)
  if ($sorted.Count -eq 0) { throw 'no llama.cpp releases returned' }
  $newest = $sorted[0]
  $stageableList = @($sorted | Where-Object { @($_.assets).Count -gt 0 })
  $stageable = $null
  if ($stageableList.Count -gt 0) { $stageable = $stageableList[0] }

  $commit = Fetch-Json 'https://api.github.com/repos/ggml-org/llama.cpp/commits/master' $ghHeaders
  $masterSha = [string]$commit.sha
  if ($masterSha.Length -gt 10) { $masterSha = $masterSha.Substring(0, 10) }
  $masterDate = [string]$commit.commit.committer.date

  $hf = Fetch-Json ("https://huggingface.co/api/models?sort=createdAt&direction=-1&limit=" + $HfLimit) @{ 'User-Agent' = 'omp-release-poll' }
  $hfRows = @($hf | ForEach-Object { @{ id = [string]$_.id; createdAt = [string]$_.createdAt; likes = [int]$_.likes; downloads = [int64]$_.downloads } })

  $cur = @{
    updated       = $nowIso
    newestTag     = [string]$newest.tag_name
    newestPublished = [string]$newest.published_at
    newestPrerelease = [bool]$newest.prerelease
    newestAssets  = @($newest.assets).Count
    stageableTag  = if ($stageable) { [string]$stageable.tag_name } else { '' }
    stageablePublished = if ($stageable) { [string]$stageable.published_at } else { '' }
    stageableAssets = if ($stageable) { @($stageable.assets).Count } else { 0 }
    master        = $masterSha
    masterDate    = $masterDate
    hf            = $hfRows
  }

  $old = $null
  if (Test-Path $statePath) {
    try { $old = Get-Content -Raw -LiteralPath $statePath | ConvertFrom-Json } catch { $old = $null }
  }

  if ($null -eq $old) {
    $cur | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $statePath -Encoding ASCII
    Add-Log ("baseline: newest={0} ({1}, assets={2}) stageable={3} master={4} hf={5}" -f $cur.newestTag, $cur.newestPublished, $cur.newestAssets, $cur.stageableTag, $cur.master, $hfRows.Count)
    exit 0
  }

  $news = New-Object System.Collections.ArrayList
  if ([string]$old.newestTag -ne $cur.newestTag) {
    [void]$news.Add("- llama.cpp release: **$($cur.newestTag)** published $($cur.newestPublished), assets $($cur.newestAssets), prerelease $($cur.newestPrerelease) (was $($old.newestTag))")
  }
  if ([string]$old.stageableTag -ne $cur.stageableTag) {
    [void]$news.Add("- llama.cpp stageable build (has assets): **$($cur.stageableTag)** published $($cur.stageablePublished), assets $($cur.stageableAssets) (was $($old.stageableTag))")
  }
  if ([string]$old.master -ne $cur.master) {
    [void]$news.Add("- llama.cpp master moved: $($old.master) -> **$($cur.master)** at $masterDate")
  }

  $oldIds = @{}
  foreach ($m in @($old.hf)) { $oldIds[[string]$m.id] = $true }
  $newModels = @($hfRows | Where-Object { -not $oldIds.ContainsKey($_.id) })
  if ($newModels.Count -gt 0) {
    [void]$news.Add("- Hugging Face new models since last poll: $($newModels.Count) (of newest $HfLimit)")
    foreach ($m in ($newModels | Select-Object -First 12)) {
      [void]$news.Add("  - $($m.id) - createdAt $($m.createdAt), likes $($m.likes), downloads $($m.downloads)")
    }
  }

  $cur | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $statePath -Encoding ASCII

  if ($news.Count -eq 0) {
    Add-Log ("no change: newest={0} (assets={1}) stageable={2} master={3} hfTop={4}" -f $cur.newestTag, $cur.newestAssets, $cur.stageableTag, $cur.master, $hfRows.Count)
  } else {
    $body = @("# Release poll change - $now", '', "## Deltas since previous poll", '')
    $body += $news
    $body += @('', "State: newest=$($cur.newestTag) ($($cur.newestAssets) assets), stageable=$($cur.stageableTag), master=$($cur.master).")
    Set-Content -LiteralPath $newPath -Value ($body -join "`n") -Encoding UTF8
    foreach ($n in $news) { Add-Log ("change: " + ($n -replace "`r?`n", ' ')) }
  }
  exit 0
} catch {
  Add-Log ("FAIL: " + $_.Exception.Message)
  exit 1
}
