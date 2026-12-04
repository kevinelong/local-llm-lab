# Registers the Watch Later harvest as a nightly scheduled task that needs no browser.
#
# Why a cookies FILE and not --cookies-from-browser: measured 2026-12-04 (harness-lab/tools/watch-later-harvest/README.md)
# Chrome and Edge hold their cookie database open exclusively while running, so --cookies-from-browser fails with
# "Could not copy Chrome cookie database" even after the windows are closed, a copied profile works only when no browser
# process holds the file, and Chrome 158's App-Bound Encryption means yt-dlp cannot decrypt a Chrome jar at all. A
# Netscape cookies.txt exported once is the only form that runs at 02:40 with no browser open, no desktop and no prompt.
#
# The task is registered from XML rather than with `/Create /SC DAILY` because the two properties that make the schedule
# mean anything are not expressible on that command line: StartWhenAvailable (a 02:40 start missed because the machine
# slept runs when it next wakes, instead of being silently lost) and the battery gate (off, or a laptop would skip it).
#
# Usage:
#   powershell -NoProfile -File scripts/register-harvest-task.ps1 -DryRun          # print the task, change nothing
#   powershell -NoProfile -File scripts/register-harvest-task.ps1                  # register, then verify by query
#   powershell -NoProfile -File scripts/register-harvest-task.ps1 -Preflight       # register, then run one --list-only
#   powershell -NoProfile -File scripts/register-harvest-task.ps1 -ImportCookies C:\Users\kevin\Downloads\cookies.txt
#   powershell -NoProfile -File scripts/register-harvest-task.ps1 -Unregister
#
# Exit 0 only when the registered task, read back from Windows, carries the 02:40 trigger and the harvest command with
# --cookies-file. A registration that cannot be read back is a failure, not a success with a caveat. Exit 1 means the
# task does not read back as declared; exit 3 means it does, and the harvest itself failed in -Preflight (a cookies
# problem, not a schedule one) - the two are never folded together.

[CmdletBinding()]
param(
    [string]$TaskName = 'omp-watch-later-harvest',
    [string]$Time = '02:40',
    [string]$Harvest = 'C:\Users\kevin\harness-lab\tools\watch-later-harvest\harvest.py',
    [string]$CookiesFile = (Join-Path $env:LOCALAPPDATA 'omp\watch-later\cookies.txt'),
    [string]$LogFile = (Join-Path $env:LOCALAPPDATA 'omp\watch-later\harvest.log'),
    [string]$ZipDir = (Join-Path $env:USERPROFILE 'Downloads'),
    [int]$Limit = 40,
    [string]$Python = '',
    [string]$ImportCookies = '',
    [switch]$Preflight,
    [switch]$AsSystem,
    [switch]$Unregister,
    [switch]$SelfTest,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'

function Say([string]$Text) { Write-Output $Text }

# The interpreter is resolved once and named, because a scheduled task inherits no shell profile: `python` on PATH is the
# WindowsApps stub on this machine unless the real interpreter is written out in full.
function Resolve-Python([string]$Named) {
    if ($Named) {
        if (-not (Test-Path -LiteralPath $Named)) { throw "the named interpreter does not exist: $Named" }
        return $Named
    }
    foreach ($candidate in @('C:\Program Files\Python311\python.exe')) {
        if (Test-Path -LiteralPath $candidate) { return $candidate }
    }
    $found = @(Get-Command python.exe -All -ErrorAction SilentlyContinue | Where-Object { $_.Source -notlike '*WindowsApps*' })
    if ($found.Count) { return $found[0].Source }
    throw 'no python.exe found outside the WindowsApps stub - pass -Python <path to python.exe>'
}

function Get-AuthCookieCount([string]$Path) {
    # Netscape cookies.txt: 7 tab-separated fields, the 6th the cookie name. Counted by NAME only - a value is a credential
    # and this file is never read into a report.
    $auth = 0
    $total = 0
    foreach ($line in [System.IO.File]::ReadAllLines($Path)) {
        if (-not $line -or $line.StartsWith('#')) { continue }
        $f = $line -split "`t"
        if ($f.Count -lt 7) { continue }
        $total++
        if ($f[5] -match '^(SID|__Secure-1PSID|__Secure-3PSID|SAPISID|__Secure-1PAPISID|__Secure-3PAPISID|LOGIN_INFO)$') { $auth++ }
    }
    return @{ total = $total; auth = $auth }
}

function Get-HarvestArguments([bool]$ForTask) {
    # ONE builder for the registered command and the preflight, so a preflight that passes cannot be a different command
    # from the one the schedule runs. -ForTask adds the redirect the task needs (a scheduled task has no console) and the
    # harvest limit; the probe is --list-only so it reads the playlist and writes nothing.
    $parts = @("`"$script:PythonPath`"", "`"$Harvest`"", '--cookies-file', "`"$CookiesFile`"")
    if ($ForTask) {
        $parts += @('--limit', "$Limit", '--zip-dir', "`"$ZipDir`"", '>>', "`"$LogFile`"", '2>&1')
    } else {
        $parts += @('--limit', '1', '--list-only')
    }
    return ($parts -join ' ')
}

function Get-TaskCommand([bool]$ForTask) {
    # cmd.exe is the action because a scheduled task has no console: it is the shell that creates the log file and merges
    # stderr into it. The quoting is cmd's own - an outer pair around the whole command line so the first quoted path is
    # not stripped.
    return ('/c "' + (Get-HarvestArguments -ForTask $ForTask) + '"')
}

function Get-TaskXml([string]$Command) {
    $esc = { param($s) [System.Security.SecurityElement]::Escape($s) }
    $start = (Get-Date).ToString('yyyy-MM-dd') + 'T' + $Time + ':00'
    $user = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
    $logon = if ($AsSystem) { 'ServiceAccount' } else { 'InteractiveToken' }
    $principalUser = if ($AsSystem) { 'SYSTEM' } else { $user }
    $runLevel = if ($AsSystem) { 'HighestAvailable' } else { 'LeastPrivilege' }
    $comspec = "$env:SystemRoot\System32\cmd.exe"
    return @"
<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Author>$(& $esc $user)</Author>
    <Description>Watch Later harvest: reads the playlist with a cookies file, fetches only the new videos' captions, zips them to Downloads. No browser is opened or read.</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>$start</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByDay>
        <DaysInterval>1</DaysInterval>
      </ScheduleByDay>
    </CalendarTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <UserId>$(& $esc $principalUser)</UserId>
      <LogonType>$logon</LogonType>
      <RunLevel>$runLevel</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>true</RunOnlyIfNetworkAvailable>
    <IdleSettings>
      <StopOnIdleEnd>false</StopOnIdleEnd>
      <RestartOnIdle>false</RestartOnIdle>
    </IdleSettings>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <ExecutionTimeLimit>PT1H</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>$(& $esc $comspec)</Command>
      <Arguments>$(& $esc $Command)</Arguments>
      <WorkingDirectory>$(& $esc (Split-Path -Parent $Harvest))</WorkingDirectory>
    </Exec>
  </Actions>
</Task>
"@
}

function Invoke-SchTasks([string[]]$Arguments) {
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $out = @(& schtasks.exe @Arguments 2>&1)
        $code = $LASTEXITCODE
    } finally { $ErrorActionPreference = $previous }
    return @{ code = $code; text = (($out | ForEach-Object { "$_" }) -join "`n") }
}

# The read-back is XML, not prose: /FO LIST shows the task's name and its next 02:40 run, and only the XML carries the
# action and the setting that a person would otherwise have to trust. Both are asserted, because the acceptance names the
# LIST query and the command lives in the XML.
function Get-RegistrationProblems([xml]$Doc, [string]$Command, [string]$Clock) {
    # Split out of the live query so the same assertions can be pointed at a deliberately wrong document (-SelfTest): a
    # verifier that has only ever been seen to pass is indistinguishable from one that cannot fail.
    $problems = @()

    $trigger = ''
    try { $trigger = "$($Doc.Task.Triggers.CalendarTrigger.StartBoundary)" } catch { }
    if (-not $trigger) { $problems += 'no CalendarTrigger StartBoundary' }
    elseif (-not $trigger.EndsWith('T' + $Clock + ':00')) { $problems += ("the trigger starts at {0}, not {1}" -f $trigger, $Clock) }

    $exec = $null
    try { $exec = $Doc.Task.Actions.Exec } catch { }
    if (-not $exec) { $problems += 'no Exec action' }
    else {
        $arguments = "$($exec.Arguments)"
        if ($arguments -ne $Command) { $problems += 'the registered arguments differ from the command this script builds' }
        if ($arguments -notmatch '--cookies-file') { $problems += 'the registered command carries no --cookies-file' }
        if ($arguments -notmatch [regex]::Escape($CookiesFile)) { $problems += ("the registered command does not name {0}" -f $CookiesFile) }
        if ("$($exec.Command)" -notmatch 'cmd\.exe$') { $problems += ("the action is {0}, not cmd.exe" -f $exec.Command) }
    }

    $whenAvailable = "$($Doc.Task.Settings.StartWhenAvailable)"
    if ($whenAvailable -ne 'true') { $problems += ("StartWhenAvailable is '{0}'" -f $whenAvailable) }
    return $problems
}

function Assert-Registered([string]$Name, [string]$Command, [string]$Clock) {
    $xml = Invoke-SchTasks @('/Query', '/TN', $Name, '/XML')
    if ($xml.code -ne 0) { throw ("schtasks could not read back {0}: {1}" -f $Name, $xml.text.Trim()) }
    $doc = [xml]$xml.text
    $problems = @(Get-RegistrationProblems $doc $Command $Clock)

    $list = Invoke-SchTasks @('/Query', '/TN', $Name, '/FO', 'LIST')
    if ($list.code -ne 0) { $problems += '/FO LIST could not read the task' }
    else {
        if ($list.text -notmatch [regex]::Escape($Name)) { $problems += '/FO LIST does not name the task' }
        # /FO LIST prints "Next Run Time: 12/5/2026 2:40:00 AM" - the clock without its leading zero.
        $loose = $Clock -replace '^0', ''
        if ($list.text -notmatch [regex]::Escape($loose)) {
            $problems += ('/FO LIST shows no ' + $Clock + ' run: ' + $list.text.Trim())
        }
    }

    $trigger = ''
    try { $trigger = "$($doc.Task.Triggers.CalendarTrigger.StartBoundary)" } catch { }
    $exec = $null
    try { $exec = $doc.Task.Actions.Exec } catch { }
    return @{ problems = $problems; list = $list.text.Trim(); xml = $xml.text
        trigger = $trigger; arguments = if ($exec) { "$($exec.Arguments)" } else { '' } }
}

# --- main -----------------------------------------------------------------------------------------------------

if ($Unregister) {
    $r = Invoke-SchTasks @('/Delete', '/TN', $TaskName, '/F')
    if ($r.code -ne 0) { throw ("schtasks could not delete {0}: {1}" -f $TaskName, $r.text.Trim()) }
    Say ("removed: {0}" -f $TaskName)
    exit 0
}

if (-not (Test-Path -LiteralPath $Harvest)) { throw "the harvest script is missing: $Harvest" }
$script:PythonPath = Resolve-Python $Python

if ($SelfTest) {
    # The verifier is pointed at one correct document and three wrong ones, one per assertion, and the check passes only if
    # each defect is caught BY NAME. No task is registered and nothing is queried, so this is safe to run anywhere.
    $goodCommand = Get-TaskCommand -ForTask $true
    $goodXml = Get-TaskXml $goodCommand
    $goodProblems = @(Get-RegistrationProblems ([xml]$goodXml) $goodCommand $Time)
    Say ("selftest: a correct registration raises {0} problem(s)" -f $goodProblems.Count)
    $cases = @(
        @{ what = 'trigger moved to 03:10'
            xml = ($goodXml -replace ('T' + $Time + ':00'), 'T03:10:00'); expect = 'the trigger starts at' }
        @{ what = '--cookies-file replaced by a browser source'
            xml = ($goodXml -replace '--cookies-file', '--browser'); expect = 'no --cookies-file' }
        @{ what = 'StartWhenAvailable turned off'
            xml = ($goodXml -replace '<StartWhenAvailable>true</StartWhenAvailable>', '<StartWhenAvailable>false</StartWhenAvailable>'); expect = 'StartWhenAvailable is' }
        @{ what = 'the action is not cmd.exe'
            xml = ($goodXml -replace 'cmd\.exe', 'python.exe'); expect = 'not cmd.exe' }
    )
    $missed = 0
    foreach ($case in $cases) {
        $problems = @(Get-RegistrationProblems ([xml]$case.xml) $goodCommand $Time)
        $hit = @($problems | Where-Object { $_ -like ('*' + $case.expect + '*') })
        if ($hit.Count) { Say ("  ok   {0} -> {1}" -f $case.what, $hit[0]) }
        else { Say ("  FAIL {0} was not caught (problems seen: {1})" -f $case.what, ($problems -join '; ')); $missed++ }
    }
    if ($goodProblems.Count) { Say 'selftest: FAIL - a correct document was not accepted'; exit 1 }
    if ($missed) { Say ("selftest: FAIL - {0} defect(s) went uncaught" -f $missed); exit 1 }
    Say 'selftest: ok - the correct document passes and each defect is refused by name'
    exit 0
}

if ($ImportCookies) {
    # An export lands in Downloads (a browser's own choice); the schedule needs one fixed path, so this copies it there and
    # reports its SHAPE - how many cookies, and whether any is an authentication cookie. It never prints a value.
    if (-not (Test-Path -LiteralPath $ImportCookies)) { throw "no cookies file to import at $ImportCookies" }
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $CookiesFile) | Out-Null
    Copy-Item -LiteralPath $ImportCookies -Destination $CookiesFile -Force
    $shape = Get-AuthCookieCount $CookiesFile
    Say ("cookies: imported {0} -> {1} ({2} cookie(s), {3} authentication cookie(s))" -f $ImportCookies, $CookiesFile, $shape.total, $shape.auth)
    if ($shape.auth -eq 0) {
        Say 'cookies: WARNING - no SID/__Secure-*-PSID/SAPISID cookie in this jar. Watch Later is a private playlist, so yt-dlp reads an anonymous jar as "The playlist does not exist" (measured 2026-12-04, exit 1 in 1 s). Re-export while logged in.'
    }
}

if (-not (Test-Path -LiteralPath $CookiesFile)) {
    Say ("cookies: MISSING - {0} does not exist yet. The task is still registered (the schedule is the deliverable), but every run will fail until an authenticated jar is exported there." -f $CookiesFile)
} else {
    $shape = Get-AuthCookieCount $CookiesFile
    Say ("cookies: {0} carries {1} cookie(s), {2} authentication cookie(s)" -f $CookiesFile, $shape.total, $shape.auth)
    if ($shape.auth -eq 0) {
        Say 'cookies: WARNING - anonymous jar: Watch Later will read as "The playlist does not exist" until an authenticated export replaces it.'
    }
}

New-Item -ItemType Directory -Force -Path (Split-Path -Parent $LogFile) | Out-Null

$taskCommand = Get-TaskCommand -ForTask $true
$probeCommand = Get-TaskCommand -ForTask $false
$xmlText = Get-TaskXml $taskCommand

Say ("task: {0} daily at {1}" -f $TaskName, $Time)
Say ("harvest: {0}" -f $Harvest)
Say ("python: {0}" -f $script:PythonPath)
Say ("command: {0} {1}" -f "$env:SystemRoot\System32\cmd.exe", $taskCommand)
Say ("log: {0}" -f $LogFile)

if ($DryRun) {
    Say 'xml:'
    Say $xmlText
    Say 'dry run: nothing registered'
    exit 0
}

if ($AsSystem -and -not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw '-AsSystem registers a task that runs whether or not anyone is logged on, and that needs an elevated shell. Run this from an administrator prompt, or drop -AsSystem to register an interactive-token task.'
}

$xmlPath = Join-Path ([System.IO.Path]::GetTempPath()) ("harvest-task-{0}.xml" -f $PID)
try {
    # schtasks /Create /XML reads Unicode; a UTF-8 file with a BOM is refused on some builds, so the encoding is explicit.
    [System.IO.File]::WriteAllText($xmlPath, $xmlText, (New-Object System.Text.UnicodeEncoding($false, $true)))
    $created = Invoke-SchTasks @('/Create', '/TN', $TaskName, '/XML', $xmlPath, '/F')
    if ($created.code -ne 0) { throw ("schtasks could not register {0}: {1}" -f $TaskName, $created.text.Trim()) }
    Say ("registered: {0}" -f $created.text.Trim())
} finally {
    Remove-Item -LiteralPath $xmlPath -Force -ErrorAction SilentlyContinue
}

$check = Assert-Registered $TaskName $taskCommand $Time
Say '/FO LIST:'
Say $check.list
Say ("verified: trigger {0}, StartWhenAvailable true, action {1}" -f $check.trigger, $check.arguments)
if ($check.problems.Count) {
    foreach ($p in $check.problems) { Say ("FAIL {0}" -f $p) }
    exit 1
}
Say 'verified: /FO LIST names the task and its 02:40 run; the registered action carries --cookies-file'

if ($Preflight) {
    # The same arguments, with --list-only in place of the harvest: proves the quoting, the interpreter path and the
    # cookies file outside the scheduler before a person waits a night for a log.
    $probeArguments = Get-HarvestArguments -ForTask $false
    Say ("preflight: cmd /c {0}" -f $probeArguments)
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $out = @(& "$env:SystemRoot\System32\cmd.exe" /c $probeArguments 2>&1)
        $code = $LASTEXITCODE
    } finally { $ErrorActionPreference = $previous }
    foreach ($line in @($out | Select-Object -Last 6)) { Say ("  {0}" -f "$line") }
    Say ("preflight: exit {0}" -f $code)
    if ($code -ne 0) {
        Say 'preflight: the registration is correct and the harvest is not - the cookies file is the cause, not the schedule'
        exit 3
    }
}

exit 0
