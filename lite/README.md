# EA Explorer Lite

EA Explorer for one person on their own Windows desktop (Release 16, D1078, D1083): this computer only
(`https://localhost/`), no sign-in, lighter than the full EA Explorer, with an icon in the system tray. The same
code as the full EA Explorer: Lite is a deployment mode (`EAX_DEPLOYMENT=lite`), not a second product.

| What | Where |
|---|---|
| Its settings | `deploy/templates/eaexplorer.lite.env` (`eax init lite`) |
| What runs, and smaller | `deploy/compose/docker-compose.lite.yml` (no Keycloak) |
| No sign-in | `services/api/eax/api/lite_session.py`, `services/api/eax/auth.py`, `services/web/src/auth.js` |
| What is frozen | `services/web/src/lite.js` (one list; greyed in place, "Not available in Lite") |
| The tray app | `lite/tray/eax_tray.py`, built with `lite/tray/build-tray.ps1` into `lite/dist/EA Explorer Lite.exe` |
| The install | `deploy/repo/downloads/ea-explorer-lite.cmd`, on the deploy page's EA Explorer Lite tile |
| The guide | `docs/guides/lite.md` |

## Building the tray app (the owner, at each release)

```
.\lite\tray\build-tray.ps1
```

Then attach `lite\dist\EA Explorer Lite.exe` to the release on GitHub as `EA-Explorer-Lite.exe`: the Lite install
downloads it from there.
