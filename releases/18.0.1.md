# EA Explorer 18.0.1

Release of 12 December 2026: **the DNS guide in the printed guides**. Made on 12 Dec 2026.

## What is new

- **Host names, DNS and DR is printed**: the setup guide that came with 18.0.0 (the name people open EA Explorer at, its
  DNS records or a hosts file to try it, the certificate, the DR site's name) is now a chapter of the **Install guide**
  (03, after Certificates) and of **Site pairing for hot-standby DR** (13, after Switching to the DR site and back), in
  EA Explorer's documentation and on the website (D1165).
- A setup guide that is in no printed guide now fails a test, so a new one cannot be left out again (D1165).

## Before you update

- A full EA Explorer upgrades from 18.0.0, backed up first (`eax upgrade`, the deploy page's Upgrade tile). Nothing in
  the database changes but the version.
- EA Explorer Lite: download the install file again from the deploy page's EA Explorer Lite tile.

## Decisions

D1165 and D1166 (docs/decisions.md).
