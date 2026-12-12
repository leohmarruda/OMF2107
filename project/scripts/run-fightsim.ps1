<#
.SYNOPSIS
  Runs the headless fight simulation and its pilot layer (draft, 2026-12-11).

.DESCRIPTION
  Play    A person at the keyboard (side A) against a bot, in real time, in a game window (side view of both mechas:
          hurtboxes, live hitboxes, integrity, timer, projectile charges, event ticker). P or Space pauses, Esc quits.
          With -Terminal the old text-only mode runs in this console instead.
          Side A keys:  d forward, a back, s crouch, w jump, g guard, u S1, i S2, j C1, k C2
          Side B keys:  6 forward, 4 back, 5 crouch, 8 jump, 0 guard, 7 S1, 9 S2, 1 C1, 3 C2   (use -PilotB human)
  Watch   Replays a saved replay in the game window (P pause, Left/Right step while paused, Up/Down speed).
  Bots    Two seeded bots play a full round, no keyboard needed.
  Script  Two drill scripts (one line per tick range, e.g. "1-80 forward") drive the pilots.
  Verify  Re-runs a saved replay and checks that its event log digest matches.
  Test    Runs the simulation, pilot, contact and self-collision tests.

  Every round prints a one-line JSON summary and, for Play, Bots and Script, saves a replay under
  project\dist\fightsim\ (a folder that git ignores).

.EXAMPLE
  .\run-fightsim.ps1                                   # you (A) as Rhino Bastion against a poker bot as Panther Wraith
  .\run-fightsim.ps1 -Mode Play -MechaA forge_ape -MechaB rhino_bastion -PilotB human
  .\run-fightsim.ps1 -Mode Bots -PilotA pressure -PilotB guarder -Seed 3
  .\run-fightsim.ps1 -Mode Script -MechaA rhino_bastion -MechaB forge_ape -ScriptA robots\drills\bulwark_a.txt -ScriptB robots\drills\crouch_b.txt
  .\run-fightsim.ps1 -Mode Watch -Replay project\dist\fightsim\replay.json
  .\run-fightsim.ps1 -Mode Verify -Replay project\dist\fightsim\replay.json
  .\run-fightsim.ps1 -Mode Test
#>
param(
    [ValidateSet('Play', 'Watch', 'Bots', 'Script', 'Verify', 'Test')]
    [string]$Mode = 'Play',
    [ValidateSet('rhino_bastion', 'panther_wraith', 'forge_ape')]
    [string]$MechaA = 'rhino_bastion',
    [ValidateSet('rhino_bastion', 'panther_wraith', 'forge_ape')]
    [string]$MechaB = 'panther_wraith',
    # Play: human or bot:<style>. Bots: pressure, poker or guarder.
    [string]$PilotA,
    [string]$PilotB,
    [int]$Seed = 0,
    [int]$Ticks = 3600,
    [string]$ScriptA,
    [string]$ScriptB,
    [string]$Replay,
    [string]$Out,
    [switch]$Terminal
)

$ErrorActionPreference = 'Stop'
$projectDir = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$robots = Join-Path $projectDir 'robots'
$python = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $python) { throw 'Python 3 was not found on PATH.' }

function Invoke-Py {
    param([string[]]$PyArgs)
    & $python @PyArgs
    if ($LASTEXITCODE -ne 0) { throw "python $($PyArgs -join ' ') failed with exit code $LASTEXITCODE" }
}

function New-ReplayPath {
    $dir = Join-Path $projectDir 'dist\fightsim'
    New-Item -ItemType Directory -Force $dir | Out-Null
    Join-Path $dir ("replay-{0}-{1}-vs-{2}.json" -f (Get-Date -Format 'yyyyMMdd-HHmmss'), $MechaA, $MechaB)
}

Push-Location $projectDir
try {
    switch ($Mode) {
        'Test' {
            Invoke-Py @('-m', 'pytest', '-q', 'robots/test_fight_sim.py', 'robots/test_pilot.py', 'robots/test_viewer.py', 'robots/test_contact.py',
                'robots/test_self_collision.py', 'robots/test_moves.py')
        }
        'Watch' {
            if (-not $Replay) { throw '-Replay <file> is required for Watch.' }
            Invoke-Py @((Join-Path $robots 'viewer.py'), 'watch', (Resolve-Path -LiteralPath $Replay).Path)
        }
        'Verify' {
            if (-not $Replay) { throw '-Replay <file> is required for Verify.' }
            Invoke-Py @((Join-Path $robots 'pilot.py'), 'verify', (Resolve-Path -LiteralPath $Replay).Path)
        }
        'Bots' {
            $a = if ($PilotA) { $PilotA } else { 'pressure' }
            $b = if ($PilotB) { $PilotB } else { 'poker' }
            if (-not $Out) { $Out = New-ReplayPath }
            Invoke-Py @((Join-Path $robots 'pilot.py'), 'bots', $MechaA, $MechaB, $a, $b, '--seed', $Seed, '--ticks', $Ticks, '--out', $Out)
        }
        'Script' {
            if (-not $ScriptA -or -not $ScriptB) { throw '-ScriptA and -ScriptB are required for Script.' }
            if (-not $Out) { $Out = New-ReplayPath }
            Invoke-Py @((Join-Path $robots 'pilot.py'), 'script', $MechaA, $MechaB,
                (Resolve-Path -LiteralPath $ScriptA).Path, (Resolve-Path -LiteralPath $ScriptB).Path, '--out', $Out)
        }
        'Play' {
            if (-not $PilotA) { $PilotA = 'human' }
            if (-not $PilotB) { $PilotB = 'bot:poker' }
            if (-not $Out) { $Out = New-ReplayPath }
            Write-Host "Side A = $MechaA ($PilotA), side B = $MechaB ($PilotB). Esc quits. Keys are listed at the top of this script."
            $tool = if ($Terminal) { 'pilot.py' } else { 'viewer.py' }
            Invoke-Py @((Join-Path $robots $tool), 'play', $MechaA, $MechaB, '--a', $PilotA, '--b', $PilotB, '--seed', $Seed, '--out', $Out)
        }
    }
}
finally {
    Pop-Location
}
