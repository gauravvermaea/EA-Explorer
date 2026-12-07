<# : batch part of the EA Explorer Lite install, the PowerShell is below
@echo off
if /i "%~1"=="/silent" powershell -NoProfile -ExecutionPolicy Bypass -STA -Command "$env:EAX_LITE_SILENT='1'; $env:EAX_LITE_FOLDER='%~2'; $env:EAX_LITE_TEST='%~3'; try { Invoke-Expression ([IO.File]::ReadAllText('%~f0')) } catch { ($_ | Out-String) | Set-Content (Join-Path $env:TEMP 'ea-explorer-lite-error.log'); Write-Host ('STOPPED: ' + $_.Exception.Message); exit 1 }" & exit /b
start "" /min powershell -NoProfile -ExecutionPolicy Bypass -STA -WindowStyle Hidden -Command "try { Invoke-Expression ([IO.File]::ReadAllText('%~f0')) } catch { ($_ | Out-String) | Set-Content (Join-Path $env:TEMP 'ea-explorer-lite-error.log'); Add-Type -AssemblyName System.Windows.Forms; [Windows.Forms.MessageBox]::Show('The EA Explorer Lite install stopped: ' + $_.Exception.Message + [Environment]::NewLine + [Environment]::NewLine + 'The details: ' + (Join-Path $env:TEMP 'ea-explorer-lite-error.log'), 'EA Explorer') | Out-Null; exit 1 }"
exit /b
#>
# EA Explorer 17.0.1: EA Explorer Lite on this computer (Release 16, R27.10; D1078, D1083): one person on their own
# desktop, on localhost only, no sign-in. Written by EA Explorer's deploy page (https://github.com/gauravvermaea/EA-Explorer-Deploy); it holds no password
# and shows none (Lite asks for no sign-in). It finds Docker Desktop (and starts it), or installs it from Docker's own
# installer (never carried inside this file; Docker's terms), checks Docker Compose 2.24.4 or later, gets EA Explorer,
# makes Lite's settings (every password strong and random, never shown), trusts its certificate, gets the images,
# starts it, puts the tray app in the Start menu and opens the browser. No test runs by itself (D1017).
# /silent [folder] (a script of your own): no window, no question, no browser; the exit code 0 when it is running.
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

$Version = "17.0.1"
$Silent = $env:EAX_LITE_SILENT -eq "1"
$RunSmoke = $env:EAX_LITE_TEST -eq "/test"              # the smoke test only when asked (D1017)
$Folder = $(if ($env:EAX_LITE_FOLDER) { $env:EAX_LITE_FOLDER } else { Join-Path $env:USERPROFILE "EA-Explorer-Lite" })
$Zip = "https://github.com/gauravvermaea/EA-Explorer-Deploy/archive/refs/tags/v17.0.1.zip"   # this release exactly (D986)
$MainZip = "https://github.com/gauravvermaea/EA-Explorer-Deploy/archive/refs/heads/main.zip"   # only when the release is not tagged there
$Log = Join-Path $env:TEMP "ea-explorer-lite.log"
Set-Content $Log "EA Explorer $Version Lite install, $(Get-Date)"
# the tray app, built with each release (lite/tray/build-tray.ps1) and attached to its GitHub release
$TrayUrl = "https://github.com/gauravvermaea/EA-Explorer/releases/download/v17.0.1/EA-Explorer-Lite.exe"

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
$h2 = New-Object Windows.Forms.Label; $h2.Text = "EA Explorer Lite on this computer  -  version $Version"; $h2.Font = Font 10.5
$h2.ForeColor = $SC::GrayText; $h2.AutoSize = $true; $h2.Location = (Pt 31 52); $h2.BackColor = "Transparent"
$headLine = New-Object Windows.Forms.Panel; $headLine.Dock = "Bottom"; $headLine.Height = 1; $headLine.BackColor = $Line
$head.Controls.AddRange(@($h1, $h2, $headLine))

# the steps, on the left (Segoe UI Symbol has the marks)
$side = New-Object Windows.Forms.Panel; $side.Dock = "Left"; $side.Width = (Px 270); $side.BackColor = $SC::Window
$StepNames = @("Check this computer", "Docker Desktop", "Get EA Explorer", "Make the settings", "Download the images", "Start EA Explorer", "The tray app", "Ready")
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
if ($mem -lt 8) { Say "Warning: 8 GB of memory or more is advised for EA Explorer Lite." }
if ($free -lt 20) { Fail "There are only $free GB free on this disk: EA Explorer Lite needs about 20 GB." }

Stage 2 "Docker Desktop" "EA Explorer Lite runs in Docker Desktop's containers. Docker Desktop is free for individuals and small organisations; larger ones need Docker's own subscription."
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
  if (-not (Ask "Docker Desktop is not installed. Install it now, from Docker's own installer?`n`nIt is free for individuals and small organisations; larger ones need Docker's own subscription. Windows asks for an administrator's yes, and may ask to restart. Run this file again afterwards.`n`nNo: the install stops and Docker's page opens, to install it yourself." "EA Explorer Lite: Docker Desktop")) {
    if (-not $Silent) { Start-Process "https://docs.docker.com/desktop/setup/install/windows-install/" }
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
# Lite's compose file needs Docker Compose 2.24.4 or later (its !override, D1083)
$cv = "$(cmd /c "docker compose version --short 2>nul")".Trim().TrimStart("v")
Say "Docker Compose: $cv"
try { $tooOld = [version]($cv -replace "[^0-9.].*$", "") -lt [version]"2.24.4" } catch { $tooOld = $true }
if ($tooOld) { Fail "Docker Compose is ${cv}: EA Explorer Lite needs 2.24.4 or later. Update Docker Desktop (its menu: Check for updates), then run this file again." }
# another EA Explorer here (a developer's copy, an earlier install) holds the ports: it is never touched, only named
# (the labels as Docker prints them, read here: no quotes passed to docker, which Windows PowerShell would mangle)
$others = @(cmd /c "docker ps --format {{.Labels}} 2>nul" | ForEach-Object { if ($_ -match "com\.docker\.compose\.project=([^,]+)") { $Matches[1] } } |
  Where-Object { $_ -like "eaexplorer*" -and $_ -notin @("eaexplorer-lite", "eaexplorer-release-test") -and $_ -notlike "*-jenkins" } | Sort-Object -Unique)
if ($others.Count) { Fail "Another EA Explorer is running on this computer (Docker project $($others -join ', ')): EA Explorer Lite and the full EA Explorer are not run at the same time (D1083). Stop it first (eax stop in its folder), then run this file again. It is not touched." }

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

Stage 4 "Making the settings" "Lite's settings: this computer only, no sign-in, every password strong and random (never shown)."
$env:EAX_NONINTERACTIVE = "1"; $env:EAX_NO_BROWSER = "1"
# a Docker project of its own, so it never shares a database with another EA Explorer on this computer
New-Item -ItemType Directory -Force (Join-Path $Folder "work") | Out-Null
$proj = Join-Path $Folder "work\compose-project"
if (-not (Test-Path $proj)) { [IO.File]::WriteAllText($proj, "eaexplorer-lite`n") }
if (-not (Test-Path (Join-Path $Folder "work\eaexplorer.env"))) {
  if ((Run "eax.cmd init lite" $Folder) -ne 0) { Fail "The settings could not be made: the details say why." }
} else { Say "Kept: the settings are already there." }

Stage 5 "Downloading the images" "About 4 GB, once. The next start is quick."
if ((Run "eax.cmd images pull --missing" $Folder) -ne 0) { Fail "The images could not be downloaded: the details say why." }

Stage 6 "Starting EA Explorer" "Each part starts and is checked: several minutes."
if ((Run "eax.cmd up --wait-all" $Folder) -ne 0) { Fail "EA Explorer did not start: the details say why. In its folder, eax.cmd status shows each part." }

Stage 7 "The tray app" "EA Explorer Lite's icon in the system tray: open it, start it, stop it, back it up."
# the browser trusts Lite's own certificate (Windows asks once)
if (-not $Silent) { [void](Run "eax.cmd trust" $Folder) }
$tray = Join-Path $Folder "EA Explorer Lite.exe"
if (-not (Test-Path $tray)) {
  Say "Downloading $TrayUrl"
  try { Invoke-WebRequest $TrayUrl -OutFile $tray -UseBasicParsing }
  catch {
    # a release candidate (v17.0.1-rc.N, a pre-release on GitHub): the newest release of this version with the tray app
    try {
      $api = "https://github.com/gauravvermaea/EA-Explorer".Replace("https://github.com/", "https://api.github.com/repos/") + "/releases?per_page=30"
      $rel = Invoke-RestMethod $api -UseBasicParsing | Where-Object { $_.tag_name -like "v$Version*" } | Select-Object -First 1
      $asset = $rel.assets | Where-Object { $_.name -eq "EA-Explorer-Lite.exe" } | Select-Object -First 1
      if (-not $asset) { throw "no EA-Explorer-Lite.exe in a v$Version release" }
      Say "Downloading $($asset.browser_download_url)"
      Invoke-WebRequest $asset.browser_download_url -OutFile $tray -UseBasicParsing
    } catch { Say "The tray app could not be downloaded ($($_.Exception.Message)): EA Explorer Lite runs without it; eax.cmd up and eax.cmd down in $Folder start and stop it." }
  }
}
if (Test-Path $tray) {
  $shell = New-Object -ComObject WScript.Shell
  $menu = Join-Path ([Environment]::GetFolderPath("Programs")) "EA Explorer Lite.lnk"
  $lnk = $shell.CreateShortcut($menu); $lnk.TargetPath = $tray; $lnk.WorkingDirectory = $Folder; $lnk.Save()
  $start = Join-Path ([Environment]::GetFolderPath("Startup")) "EA Explorer Lite.lnk"
  $lnk = $shell.CreateShortcut($start); $lnk.TargetPath = $tray; $lnk.WorkingDirectory = $Folder; $lnk.Save()
  Say "The tray app is in the Start menu and starts when you sign in to Windows."
  if (-not $Silent) { Start-Process $tray -WorkingDirectory $Folder }
}
if ($Silent) { Write-Host "READY: EA Explorer Lite is running at https://localhost/"; exit 0 }

Stage 8 "EA Explorer is ready"
Mark 7 $Done $Accent "Bold"
$url = "https://localhost/"
$bar.Visible = $false; $logBox.Visible = $false; $toggle.Visible = $false
$status.Text = "EA Explorer Lite is running"
$detail.Text = "No sign-in: it opens straight in. Its icon in the system tray opens it, starts and stops it, and backs it up."
$link = New-Object Windows.Forms.LinkLabel; $link.Text = $url; $link.Font = Font 12 "Bold"; $link.LinkColor = $Accent; $link.AutoSize = $true
$link.Location = (Pt 31 112); $link.Add_LinkClicked({ Start-Process $url }); $body.Controls.Add($link)
$note = New-Object Windows.Forms.Label; $note.Font = Font 9.5; $note.ForeColor = $Muted; $note.Location = (Pt 33 150)
$note.Size = (Sz 530 90)
$note.Text = "Only this computer can reach it. Back it up from the tray icon: Backup folder... picks where (a OneDrive, Google Drive or Dropbox folder takes it off this computer), Daily backup keeps the last 10. Its folder: $Folder"
$note.Anchor = "Top, Left, Right"; $body.Controls.Add($note)
$open = Button "Open EA Explorer" 33 260 $true; $open.Add_Click({ Start-Process $url })
$fold = Button "Open its folder" 213 260 $false 170; $fold.Add_Click({ Start-Process explorer.exe $Folder })
$close = Button "Close" 393 260 $false 120; $close.Add_Click({ $form.Close() })
Start-Process $url
Wait-Close
