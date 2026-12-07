"""The Windows installers fit every screen (owner, 7 Dec 2026, 17:37: "The lite installer has poor resolution on different
machines, it only looks nice on my machine. Is it possible for it to be resised and works at different resolutions?";
17:38: "yes go for it"; D1116). The window told Windows it scales itself but placed everything in 100% pixels, so at
125% or 150% the words outgrew their boxes. Every position and size now goes through the computer's scale, the window
can be resized and maximised, and it never opens bigger than the screen."""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
NAMES = ("ea-explorer-lite.cmd", "ea-explorer-basic.cmd")


def _text(name: str) -> str:
    raw = (REPO / "deploy/repo/downloads" / name).read_bytes()
    assert raw.isascii() and b"\r\n" in raw, name               # cmd.exe reads it: ASCII, Windows line ends
    return raw.decode().replace("\r\n", "\n")


def test_the_scale_is_the_computers_own():
    for name in NAMES:
        s = _text(name)
        assert "SetProcessDPIAware" in s                                        # drawn sharp, not stretched by Windows
        assert "$Scale = [Math]::Max(1.0, $g.DpiX / 96.0)" in s, name           # 96 dots an inch is 100%
        assert "function Px([double]$V) { [int][Math]::Round($V * $Scale) }" in s
        assert "function Pt([double]$X, [double]$Y) { New-Object Drawing.Point((Px $X), (Px $Y)) }" in s
        assert "function Sz([double]$W, [double]$H) { New-Object Drawing.Size((Px $W), (Px $H)) }" in s
        assert '$form.AutoScaleMode = "None"' in s and '"Dpi"' not in s         # scaled once, here


def test_every_position_and_size_goes_through_the_scale():
    for name in NAMES:
        s = _text(name)
        raw = re.findall(r"New-Object Drawing\.(?:Point|Size)\(", s)
        assert len(raw) == 3, (name, raw)          # the two helpers and the screen's own size (already in pixels)
        assert "New-Object Drawing.Size([Math]::Min($form.Width, $wa.Width), [Math]::Min($form.Height, $wa.Height))" in s
        assert not re.findall(r"\.(?:Height|Width) = \d{2,}", s), name         # a bare number of pixels
        assert not re.findall(r"Columns\.Add\(\"[^\"]+\", \d+\)", s), name
        assert "$b.Location = (Pt $X $Y); $b.Size = (Sz $W 38)" in s           # every button
        assert "$form.ClientSize = (Sz 860 660)" in s


def test_the_window_can_be_resized_and_fits_the_screen():
    for name in NAMES:
        s = _text(name)
        assert '$form.FormBorderStyle = "Sizable"; $form.MaximizeBox = $true' in s and '"FixedSingle"; $form.MaximizeBox' not in s
        assert "$form.MinimumSize = $form.Size" in s and "[Windows.Forms.Screen]::PrimaryScreen.WorkingArea" in s
        assert "$form.Size = $form.MinimumSize" in s
        assert '$body.AutoScroll = $true' in s                                  # a small screen scrolls, nothing is lost
        assert 'foreach ($c in @($status, $detail, $bar, $logBox)) { $c.Anchor = "Top, Left, Right" }' in s
        # the anchors are set once the window has its size (set before, the lines would widen by the panel's first size)
        assert s.index("$form.Controls.Add($body)") < s.index("$form.PerformLayout(); foreach ($c in")
        assert '$note.Anchor = "Top, Left, Right"; $body.Controls.Add($note)' in s


def test_at_100_percent_it_is_the_window_the_owner_liked():
    """Every place and size is the one it had (scale 1): only multiplied now."""
    for name in NAMES:
        s = _text(name)
        assert "$status.Location = (Pt 32 26); $status.Size = (Sz 530 34)" in s
        assert "$logBox.Location = (Pt 33 166); $logBox.Size = (Sz 530 330)" in s
        assert '$head.Height = (Px 84)' in s and '$side.Width = (Px 270)' in s
        for x, y, w, h in [tuple(map(int, m)) for m in re.findall(r"\(Pt (\d+) (\d+)\); \$\w+\.Size = \(Sz (\d+) (\d+)\)", s)]:
            assert x + w <= 860 - 270 and y + h <= 660 - 84, (name, x, y, w, h)  # inside the work area at 100%
