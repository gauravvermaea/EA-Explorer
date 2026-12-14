# The EA Explorer Lab

**Your EA Explorer's link is in OPEN-EA-EXPLORER.md**, open beside this file: click it (it says *Starting* until EA
Explorer is ready, then turns into it by itself). Or: the **Ports** tab below, **EA Explorer (open this)**, port 8000.

EA Explorer to try in your browser, with the Protea Insurance sample data: your own private copy, in a GitHub
Codespace on your own GitHub account. Nothing is installed on your computer.

## While it starts

You do not need this editor: EA Explorer starts by itself in the background and **opens in a new tab** as soon
as its screens answer (several minutes the first time, a minute or two after that). Reports, Documents and the sample
data come in while you look around: amber in the status at the top right until they are up. If the editor says
*Reconnecting*, ignore it: EA Explorer runs anyway.

If no tab opens (a pop-up blocker, say): the **Ports** tab below, **EA Explorer (open this)**, port 8000, the globe
icon. Reports (8001) and Documents (8002) open from EA Explorer's own screens. The terminal shows how far the start has
got; from your own computer: `gh codespace ssh`, then `tail -f work/lab-start.log`.

Coming back later: github.com/codespaces, your codespace, **Open in browser**: EA Explorer starts again by itself.

There is no sign-in: you are the Lab's one user, with full admin rights.

## What to do in it

- Follow the tutorials: https://gauravvermaea.github.io/EA-Explorer/tutorials/index.html (most of them work in the
  Lab; each says so).
- Watch the videos: https://gauravvermaea.github.io/EA-Explorer/videos.html
- Look around: every screen of EA Explorer is there. What the Lab does not run is greyed and says **Not available in
  the Lab**: backups and restores, updates and upgrades, certificate and password rotation, the self-test, Jenkins and
  SonarQube. Documents keeps your files but does not read their text (OCR).

## What it costs, and when you are done

The Lab uses your GitHub account's free Codespaces allowance (each month: 120 core hours, which is 30 hours on the
Lab's 4-core machine, and 15 GB-months of storage). GitHub stops it when the allowance runs out; nothing is charged
unless you have added a payment method. It stops by itself after 30 minutes without use.

**When you are done, delete the codespace** (github.com/codespaces, the ... menu, Delete): a stopped codespace keeps
using your free storage. Do not put real data in the Lab.

## The full EA Explorer

To install EA Explorer for real (a laptop, a server or the cloud): https://gauravvermaea.github.io/EA-Explorer-Deploy/
