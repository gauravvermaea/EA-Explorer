<# : batch part of the EA Explorer basic install, the PowerShell is below
@echo off
if /i "%~1"=="/silent" powershell -NoProfile -ExecutionPolicy Bypass -STA -Command "$env:EAX_BASIC_SILENT='1'; $env:EAX_BASIC_FOLDER='%~2'; $env:EAX_BASIC_TEST='%~3'; try { Invoke-Expression ([IO.File]::ReadAllText('%~f0')) } catch { ($_ | Out-String) | Set-Content (Join-Path $env:TEMP 'ea-explorer-basic-error.log'); Write-Host ('STOPPED: ' + $_.Exception.Message); exit 1 }" & exit /b
start "" /min powershell -NoProfile -ExecutionPolicy Bypass -STA -WindowStyle Hidden -Command "try { Invoke-Expression ([IO.File]::ReadAllText('%~f0')) } catch { ($_ | Out-String) | Set-Content (Join-Path $env:TEMP 'ea-explorer-basic-error.log'); Add-Type -AssemblyName System.Windows.Forms; [Windows.Forms.MessageBox]::Show('The EA Explorer basic install stopped: ' + $_.Exception.Message + [Environment]::NewLine + [Environment]::NewLine + 'The details: ' + (Join-Path $env:TEMP 'ea-explorer-basic-error.log'), 'EA Explorer') | Out-Null; exit 1 }"
exit /b
#>
# EA Explorer 19.6.0: the basic install on this computer (the laptop setup, no questions). Written by EA Explorer's
# deploy page (https://github.com/gauravvermaea/EA-Explorer-Deploy); it holds no password. It installs what is missing, gets EA Explorer, starts it, runs
# shows the passwords and opens the browser. No test runs by itself (owner, 30 Nov 2026, 13:22: "post install auto
# tests" off by default, D1017): the smoke and full tests are on System admin > Self-test, or eax.cmd test.
# /silent [folder] [/test] (eax test release, D980; a script of your own): no window, no question, no browser; each step
# written here, the passwords never; /test runs the smoke test at the end; the exit code 0 when everything asked for
# passed, 1 when anything stopped it.
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
try { Add-Type -Namespace EaxWin -Name Native -MemberDefinition '[DllImport("user32.dll")] public static extern bool SetProcessDPIAware();'; [EaxWin.Native]::SetProcessDPIAware() | Out-Null } catch { }
[Windows.Forms.Application]::EnableVisualStyles()
# the window at this computer's display scale (owner, 7 Dec 2026: "has poor resolution on different machines, it only
# looks nice on my machine", D1116): every position and size here is written at 100% and multiplied by $Scale (125% is
# 1.25); the fonts are in points, which Windows already draws at the scale, so the boxes now grow with their words
$Scale = 1.0
try { $g = [Drawing.Graphics]::FromHwnd([IntPtr]::Zero); $Scale = [Math]::Max(1.0, $g.DpiX / 96.0); $g.Dispose() } catch { }
function Px([double]$V) { [int][Math]::Round($V * $Scale) }
function Pt([double]$X, [double]$Y) { New-Object Drawing.Point((Px $X), (Px $Y)) }
function Sz([double]$W, [double]$H) { New-Object Drawing.Size((Px $W), (Px $H)) }

$Version = "19.6.0"
$Silent = $env:EAX_BASIC_SILENT -eq "1"
$RunSmoke = $env:EAX_BASIC_TEST -eq "/test"              # the smoke test only when asked (D1017)
$Folder = $(if ($env:EAX_BASIC_FOLDER) { $env:EAX_BASIC_FOLDER } else { Join-Path $env:USERPROFILE "EA-Explorer" })
$Zip = "https://github.com/gauravvermaea/EA-Explorer-Deploy/archive/refs/tags/v19.6.0.zip"   # this release exactly (D986)
$MainZip = "https://github.com/gauravvermaea/EA-Explorer-Deploy/archive/refs/heads/main.zip"   # only when the release is not tagged there
$Log = Join-Path $env:TEMP "ea-explorer-basic.log"
Set-Content $Log "EA Explorer $Version basic install, $(Get-Date)"

# ---------------------------------------------------------------- the look
# Windows' own colours (the person's theme and accent): nothing of EA Explorer's own
$SC = [Drawing.SystemColors]
$Accent = $SC::Highlight                                 # the accent: what is done, links
$Ink = $SC::ControlText; $Muted = $SC::GrayText; $Line = $SC::ControlDark; $Paper = $SC::Control
$Red = [Drawing.Color]::FromArgb(196, 43, 28)
function Font([float]$Size, [string]$Style = "Regular", [string]$Name = "Segoe UI") { New-Object Drawing.Font($Name, $Size, [Drawing.FontStyle]$Style) }

$form = New-Object Windows.Forms.Form
$form.AutoScaleMode = "None"                              # sized here, by the scale; Windows must not scale it a second time
$form.FormBorderStyle = "Sizable"; $form.MaximizeBox = $true   # it can be made bigger or maximised (D1116)
$form.Text = "EA Explorer $Version"; $form.ClientSize = (Sz 860 660); $form.StartPosition = "CenterScreen"
$form.BackColor = $Paper; $form.Font = Font 10
$form.MinimumSize = $form.Size                            # never smaller than its normal size, nor bigger than the screen:
$wa = [Windows.Forms.Screen]::PrimaryScreen.WorkingArea   # on a small screen as big as fits, and the work area scrolls
if ($form.Width -gt $wa.Width -or $form.Height -gt $wa.Height) {
  $form.MinimumSize = New-Object Drawing.Size([Math]::Min($form.Width, $wa.Width), [Math]::Min($form.Height, $wa.Height))
  $form.Size = $form.MinimumSize
}

# the header band
$head = New-Object Windows.Forms.Panel; $head.Dock = "Top"; $head.Height = (Px 84); $head.BackColor = $SC::Window
$h1 = New-Object Windows.Forms.Label; $h1.Text = "EA Explorer"; $h1.Font = Font 20 "Bold"; $h1.ForeColor = $SC::WindowText
$h1.AutoSize = $true; $h1.Location = (Pt 28 12); $h1.BackColor = "Transparent"
$h2 = New-Object Windows.Forms.Label; $h2.Text = "Basic install on this computer  -  version $Version"; $h2.Font = Font 10.5
$h2.ForeColor = $SC::GrayText; $h2.AutoSize = $true; $h2.Location = (Pt 31 52); $h2.BackColor = "Transparent"
$headLine = New-Object Windows.Forms.Panel; $headLine.Dock = "Bottom"; $headLine.Height = 1; $headLine.BackColor = $Line
$head.Controls.AddRange(@($h1, $h2, $headLine))

# the steps, on the left (Segoe UI Symbol has the marks)
$side = New-Object Windows.Forms.Panel; $side.Dock = "Left"; $side.Width = (Px 270); $side.BackColor = $SC::Window
$StepNames = @("Check this computer", "Docker Desktop", "Get EA Explorer", "Make the settings", "Download the images", "Start EA Explorer", "The smoke test", "Ready")
$StepLabels = @()
for ($i = 0; $i -lt $StepNames.Count; $i++) {
  $l = New-Object Windows.Forms.Label; $l.AutoSize = $false; $l.Size = (Sz 240 34)
  $l.Location = (Pt 24 (26 + $i * 44)); $l.Font = Font 11 "Regular" "Segoe UI Symbol"; $l.ForeColor = $Muted
  $l.Text = [string][char]0x25CB + "   " + $StepNames[$i]; $side.Controls.Add($l); $StepLabels += $l
}
$sep = New-Object Windows.Forms.Panel; $sep.Dock = "Left"; $sep.Width = 1; $sep.BackColor = $Line
$Open = [string][char]0x25CB; $Now = [string][char]0x25CF; $Done = [string][char]0x2714; $Bad = [string][char]0x2716

# the work area, on the right
$body = New-Object Windows.Forms.Panel; $body.Dock = "Fill"; $body.AutoScroll = $true   # scrolls when the window is small
$status = New-Object Windows.Forms.Label; $status.Font = Font 15 "Bold"; $status.ForeColor = $Ink
$status.Location = (Pt 32 26); $status.Size = (Sz 530 34); $status.Text = "Getting ready..."
$detail = New-Object Windows.Forms.Label; $detail.Font = Font 10; $detail.ForeColor = $Muted
$detail.Location = (Pt 33 64); $detail.Size = (Sz 530 44); $detail.Text = "This takes 10 to 20 minutes the first time. You can leave it running."
$bar = New-Object Windows.Forms.ProgressBar; $bar.Location = (Pt 33 116); $bar.Size = (Sz 530 10)
$bar.Style = "Marquee"; $bar.MarqueeAnimationSpeed = 30
$toggle = New-Object Windows.Forms.LinkLabel; $toggle.Text = "Show details"; $toggle.Location = (Pt 31 140); $toggle.AutoSize = $true
$toggle.LinkColor = $Accent; $toggle.ActiveLinkColor = $Accent
$logBox = New-Object Windows.Forms.TextBox; $logBox.Multiline = $true; $logBox.ReadOnly = $true; $logBox.ScrollBars = "Vertical"
$logBox.Location = (Pt 33 166); $logBox.Size = (Sz 530 330); $logBox.Visible = $false
$logBox.BackColor = $SC::Window; $logBox.ForeColor = $SC::WindowText; $logBox.Font = Font 9 "Regular" "Consolas"
$logBox.BorderStyle = "FixedSingle"
$toggle.Add_LinkClicked({ $logBox.Visible = -not $logBox.Visible; $toggle.Text = $(if ($logBox.Visible) { "Hide details" } else { "Show details" }) })
$body.Controls.AddRange(@($status, $detail, $bar, $toggle, $logBox))

$form.Controls.Add($body); $form.Controls.Add($sep); $form.Controls.Add($side); $form.Controls.Add($head)
# the work area's lines widen with the window (set once it has its size, so they keep their margins)
$form.PerformLayout(); foreach ($c in @($status, $detail, $bar, $logBox)) { $c.Anchor = "Top, Left, Right" }
if (-not $Silent) { $form.Show() }; [Windows.Forms.Application]::DoEvents()

# a button as Windows draws it
function Button([string]$Text, [int]$X, [int]$Y, [bool]$Primary = $false, [int]$W = 170) {
  $b = New-Object Windows.Forms.Button; $b.Text = $Text; $b.Location = (Pt $X $Y); $b.Size = (Sz $W 38)
  $b.FlatStyle = "System"; $b.Font = Font 10 $(if ($Primary) { "Bold" } else { "Regular" }); $b.UseVisualStyleBackColor = $true
  if ($Primary) { $form.AcceptButton = $b }               # the default button: Enter presses it
  $body.Controls.Add($b); return $b
}

# ---------------------------------------------------------------- the helpers
$global:Current = -1
function Pump { [Windows.Forms.Application]::DoEvents() }
function Say([string]$Text) { $logBox.AppendText($Text + [Environment]::NewLine); Add-Content $Log $Text; if ($Silent) { Write-Host $Text }; Pump }
function Mark([int]$I, [string]$Sign, $Color, [string]$Style = "Regular") {
  $StepLabels[$I].Text = $Sign + "   " + $StepNames[$I]; $StepLabels[$I].ForeColor = $Color; $StepLabels[$I].Font = Font 11 $Style "Segoe UI Symbol"
}
function Stage([int]$N, [string]$Text, [string]$Hint = "") {
  if ($global:Current -ge 0) { Mark $global:Current $Done $Accent }
  $global:Current = $N - 1; Mark $global:Current $Now $Ink "Bold"
  $status.Text = $Text; if ($Hint) { $detail.Text = $Hint }
  Say ""; Say "== $Text"
}
function Wait-Close { while ($form.Visible) { Pump; Start-Sleep -Milliseconds 80 } }
function Fail([string]$Text) {
  Mark $global:Current $Bad $Red "Bold"
  $bar.Visible = $false; $status.Text = "Something stopped the install"; $status.ForeColor = $Red; $detail.Text = $Text
  $logBox.Visible = $true; $toggle.Text = "Hide details"; Say ""; Say "STOPPED: $Text"
  $b = Button "Open the full log" 33 510; $b.Add_Click({ Start-Process notepad.exe $Log })
  $c = Button "Close" 213 510 $true 120; $c.Add_Click({ $form.Close() })
  Wait-Close; exit 1
}
# Run: one command in the background; its output into the details as it comes, the window kept alive
function Run([string]$Command, [string]$Where = $env:TEMP) {
  $out = Join-Path $env:TEMP "ea-explorer-step.log"; Set-Content $out ""
  $p = Start-Process cmd.exe -ArgumentList "/c $Command > ""$out"" 2>&1" -WorkingDirectory $Where -WindowStyle Hidden -PassThru
  $null = $p.Handle                                # without it Windows PowerShell never learns the exit code
  $seen = 0; $esc = [char]27
  while ($true) {
    $finished = $p.HasExited
    $lines = @(Get-Content $out -ErrorAction SilentlyContinue)
    for ($i = $seen; $i -lt $lines.Count; $i++) {
      $t = ($lines[$i] -replace "$esc\[[0-9;]*[A-Za-z]", "").Trim(); Say $t
      if ($t) { $detail.Text = $t.Substring(0, [Math]::Min(150, $t.Length)) }
    }
    $seen = $lines.Count
    if ($finished) { break }
    for ($k = 0; $k -lt 4; $k++) { Pump; Start-Sleep -Milliseconds 80 }
  }
  $p.WaitForExit()
  return [int]$p.ExitCode
}
function DockerUp { cmd /c "docker info >nul 2>&1"; return ($LASTEXITCODE -eq 0) }
function Ask([string]$Text, [string]$Title) { if ($Silent) { return $false }; return [Windows.Forms.MessageBox]::Show($form, $Text, $Title, "YesNo", "Question") -eq "Yes" }

# ---------------------------------------------------------------- the steps
Stage 1 "Checking this computer"
$mem = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)
$free = [math]::Round((Get-PSDrive ($env:USERPROFILE.Substring(0, 1))).Free / 1GB)
Say "Memory: $mem GB   Free disk: $free GB"
if ($mem -lt 15) { Say "Warning: 16 GB of memory or more is advised." }
if ($free -lt 30) { Fail "There are only $free GB free on this disk: EA Explorer needs about 30 GB." }

Stage 2 "Docker Desktop" "EA Explorer runs in Docker Desktop's containers."
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
  if (-not (Ask "Docker Desktop is not installed. Install it now?`n`nWindows asks for an administrator's yes, and may ask to restart. Run this file again afterwards." "EA Explorer: Docker Desktop")) {
    Fail "EA Explorer needs Docker Desktop: https://docs.docker.com/desktop/setup/install/windows-install/" }
  if (-not (Get-Command winget -ErrorAction SilentlyContinue)) { Fail "winget is missing: install Docker Desktop from https://docs.docker.com/desktop/setup/install/windows-install/ and run this file again." }
  $status.Text = "Installing Docker Desktop"; $detail.Text = "Windows may ask for an administrator's yes."
  if ((Run "winget install -e --id Docker.DockerDesktop --accept-package-agreements --accept-source-agreements") -ne 0) { Fail "Docker Desktop could not be installed: the details say why." }
  $bar.Visible = $false; $status.Text = "Docker Desktop is installed"
  $detail.Text = "Restart Windows if it asks, start Docker Desktop once and accept its terms, then run this file again."
  $c = Button "Close" 33 510 $true 120; $c.Add_Click({ $form.Close() }); Wait-Close; exit 0
}
if (-not (DockerUp)) {
  $status.Text = "Starting Docker Desktop"; $detail.Text = "Up to three minutes."
  $dd = Join-Path $env:ProgramFiles "Docker\Docker\Docker Desktop.exe"
  if (Test-Path $dd) { Start-Process $dd }
  for ($i = 0; $i -lt 90 -and -not (DockerUp); $i++) { for ($k = 0; $k -lt 25; $k++) { Pump; Start-Sleep -Milliseconds 80 } }
  if (-not (DockerUp)) { Fail "Docker Desktop does not answer. Start it, wait until it says it is running, and run this file again." }
}
Say "Docker is running."
# another EA Explorer here (a developer's copy, an earlier install) holds the ports: it is never touched, only named
# (the labels as Docker prints them, read here: no quotes passed to docker, which Windows PowerShell would mangle)
$others = @(cmd /c "docker ps --format {{.Labels}} 2>nul" | ForEach-Object { if ($_ -match "com\.docker\.compose\.project=([^,]+)") { $Matches[1] } } |
  Where-Object { $_ -like "eaexplorer*" -and $_ -notin @("eaexplorer-basic", "eaexplorer-release-test") -and $_ -notlike "*-jenkins" } | Sort-Object -Unique)
if ($others.Count) { Fail "Another EA Explorer is running on this computer (Docker project $($others -join ', ')). Stop it first (eax stop in its folder), then run this file again. It is not touched." }

Stage 3 "Getting EA Explorer" "Into $Folder"
if (-not (Test-Path (Join-Path $Folder "eax.cmd"))) {
  $z = Join-Path $env:TEMP "ea-explorer.zip"; $x = Join-Path $env:TEMP "ea-explorer-unzip"
  Say "Downloading $Zip"
  [Net.ServicePointManager]::SecurityProtocol = "Tls12"; $ProgressPreference = "SilentlyContinue"
  try { Invoke-WebRequest $Zip -OutFile $z -UseBasicParsing }
  catch {
    Say "Version $Version is not tagged in the deploy repository: taking its newest (main)"
    try { Invoke-WebRequest $MainZip -OutFile $z -UseBasicParsing }
    catch { Fail "EA Explorer could not be downloaded: $($_.Exception.Message)" }
  }
  if (Test-Path $x) { Remove-Item $x -Recurse -Force }
  Expand-Archive $z $x -Force
  $inner = Get-ChildItem $x -Directory | Select-Object -First 1
  New-Item -ItemType Directory -Force $Folder | Out-Null
  Copy-Item (Join-Path $inner.FullName "*") $Folder -Recurse -Force
  Remove-Item $z, $x -Recurse -Force
} else { Say "Already here: $Folder" }

Stage 4 "Making the settings" "The laptop settings: simple passwords, for trying it out on this computer."
$env:EAX_NONINTERACTIVE = "1"; $env:EAX_NO_BROWSER = "1"
# a Docker project of its own, so it never shares a database with another EA Explorer on this computer
New-Item -ItemType Directory -Force (Join-Path $Folder "work") | Out-Null
$proj = Join-Path $Folder "work\compose-project"
if (-not (Test-Path $proj)) { [IO.File]::WriteAllText($proj, "eaexplorer-basic`n") }
if (-not (Test-Path (Join-Path $Folder "work\eaexplorer.env"))) {
  if ((Run "eax.cmd init laptop --password" $Folder) -ne 0) { Fail "The settings could not be made: the details say why." }
} else { Say "Kept: the settings are already there." }

Stage 5 "Downloading the images" "About 5 GB, once. The next start is quick."
# the test runner too when the smoke test is asked for (D1197; the full test of 15 Dec 2026: without it /test ended
# "READY, but the smoke test failed" at once, as a release installation has nothing to build it from)
$Pull = if ($RunSmoke) { "eax.cmd images pull --missing --with-tests" } else { "eax.cmd images pull --missing" }
if ((Run $Pull $Folder) -ne 0) { Fail "The images could not be downloaded: the details say why." }

Stage 6 "Starting EA Explorer" "Each part starts and is checked: several minutes."
if ((Run "eax.cmd up --wait-all" $Folder) -ne 0) { Fail "EA Explorer did not start: the details say why. In its folder, eax.cmd status shows each part." }

$smoke = -1                                       # not run: no test runs unless asked (D1017)
if ($RunSmoke) {
  Stage 7 "The smoke test" "A few minutes: signing in, the screens, a model, a report."
  $smoke = Run "eax.cmd test smoke" $Folder
} else {
  Stage 7 "The smoke test" "Not run: run it when you want, on System admin > Self-test or with eax.cmd test."
}
if ($Silent) {                                     # the address and the result; the passwords: eax.cmd logins there
  cmd /c "cd /d ""$Folder"" && eax.cmd url"
  Write-Host $(if ($smoke -eq 0) { "READY: the smoke test passed. The passwords: eax.cmd logins in $Folder" } elseif ($smoke -lt 0) { "READY (no test run; add /test for the smoke test). The passwords: eax.cmd logins in $Folder" } else { "READY, but the smoke test failed: its report is in $Folder\work\tests" })
  exit $(if ($smoke -le 0) { 0 } else { 1 })
}

Stage 8 "EA Explorer is ready"
Mark 7 $Done $Accent "Bold"
$out = Join-Path $env:TEMP "ea-explorer-logins.txt"
cmd /c "cd /d ""$Folder"" && eax.cmd url > ""$out"" 2>&1 && eax.cmd logins --admins > ""$out.2"" 2>&1"
$esc = [char]27
$urlText = (Get-Content $out -ErrorAction SilentlyContinue) -replace "$esc\[[0-9;]*[A-Za-z]", ""
$loginText = (Get-Content "$out.2" -ErrorAction SilentlyContinue) -replace "$esc\[[0-9;]*[A-Za-z]", ""
Remove-Item $out, "$out.2" -ErrorAction SilentlyContinue
$url = ([regex]::Match(($urlText -join " "), "https?://localhost[^\s,)]*")).Value; if (-not $url) { $url = "https://localhost" }

# the finish page: the address, the passwords in a table, the buttons
$bar.Visible = $false; $logBox.Visible = $false; $toggle.Visible = $false
$status.Text = "EA Explorer is running"
$detail.Text = $(if ($smoke -eq 0) { "The smoke test passed. Sign in with the first line below." } elseif ($smoke -lt 0) { "Sign in with the first line below. To check it, run the smoke test on System admin > Self-test." } else { "Running, but the smoke test found a problem: its report is on the Self-test screen." })
$link = New-Object Windows.Forms.LinkLabel; $link.Text = $url; $link.Font = Font 12 "Bold"; $link.LinkColor = $Accent; $link.AutoSize = $true
$link.Location = (Pt 31 112); $link.Add_LinkClicked({ Start-Process $url }); $body.Controls.Add($link)
$grid = New-Object Windows.Forms.ListView; $grid.View = "Details"; $grid.FullRowSelect = $true; $grid.HeaderStyle = "Nonclickable"
$grid.Location = (Pt 33 148); $grid.Size = (Sz 530 190); $grid.BorderStyle = "FixedSingle"; $grid.Font = Font 10
[void]$grid.Columns.Add("Account", (Px 230)); [void]$grid.Columns.Add("User", (Px 120)); [void]$grid.Columns.Add("Password", (Px 170))
$global:Plain = @()
foreach ($l in $loginText) {
  $m = [regex]::Match($l, '^(\S.*?)\s{2,}(\S+)\s+(\S+)(\s{2,}.*)?$')
  if ($m.Success -and $m.Groups[1].Value -ne "Account" -and $l -notmatch "^=+|Save the admin") {
    $it = New-Object Windows.Forms.ListViewItem($m.Groups[1].Value.Trim()); [void]$it.SubItems.Add($m.Groups[2].Value); [void]$it.SubItems.Add($m.Groups[3].Value)
    [void]$grid.Items.Add($it); $global:Plain += "$($m.Groups[1].Value.Trim()): $($m.Groups[2].Value) / $($m.Groups[3].Value)"
  }
}
if ($grid.Items.Count -eq 0) { $grid.Visible = $false; $detail.Text = "Running. The passwords: open a command prompt in $Folder and type eax.cmd logins" }
$grid.Anchor = "Top, Left, Right"; $body.Controls.Add($grid)
$note = New-Object Windows.Forms.Label; $note.Font = Font 9.5; $note.ForeColor = $Muted; $note.Location = (Pt 33 346)
$note.Size = (Sz 530 52)
$note.Text = "Laptop passwords, for trying it out only. Every login: eax.cmd logins in $Folder. If the browser warns about the certificate, run eax.cmd trust there once."
$note.Anchor = "Top, Left, Right"; $body.Controls.Add($note)
$open = Button "Open EA Explorer" 33 404 $true; $open.Add_Click({ Start-Process $url })
$copy = Button "Copy the passwords" 213 404; $copy.Add_Click({ if ($global:Plain.Count) { [Windows.Forms.Clipboard]::SetText(($global:Plain -join [Environment]::NewLine)); $copy.Text = "Copied" } })
$fold = Button "Open its folder" 393 404 $false 170; $fold.Add_Click({ Start-Process explorer.exe $Folder })
$fullNote = New-Object Windows.Forms.Label; $fullNote.Font = Font 10; $fullNote.ForeColor = $Ink; $fullNote.Location = (Pt 33 462)
$fullNote.Size = (Sz 530 42)
$fullNote.Text = "Want to test everything? The full test checks every part, backups and DR included. It takes a few hours; EA Explorer is slower meanwhile."
$fullNote.Anchor = "Top, Left, Right"; $body.Controls.Add($fullNote)
$full = Button "Run the full test" 33 510; $full.Add_Click({
  Start-Process cmd.exe -ArgumentList "/k cd /d ""$Folder"" && title EA Explorer: the full test && eax.cmd test full" -WorkingDirectory $Folder
  $full.Enabled = $false; $full.Text = "Full test started" })
$close = Button "Close" 213 510 $false 120; $close.Add_Click({ $form.Close() })
Start-Process $url
Wait-Close
