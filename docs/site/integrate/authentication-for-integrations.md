---
title: Signing in as a system
summary: Service accounts, tokens, API keys and client certificates: which to use and how to keep them safe.
group: Start here
roles: developer, system-admin
---

## Why systems get their own identities

A connector signed in as a person breaks when that person leaves, does everything that person may do, and makes the
audit trail lie. A **service account** is an identity for one system, with only the rights its job needs, so you can
see what it did and stop it without affecting anyone else. See [[make-a-service-account]].

## The ways to sign in

| Way | Use it for |
| --- | --- |
| Service account API key (Bearer) | Unattended connectors and report refreshes |
| Personal token (Bearer) | Your own scripts, especially when you sign in with single sign-on |
| User name and password (Basic) | OData clients that ask for them |
| Client certificate (port 9443) | Systems that must not hold a shared secret |
| Keycloak access token | Applications that sign people in themselves |

Tokens can be limited to API areas (read or read-write), to some models or projects, and to an end date
([[get-a-token-or-api-key]]). The secret is shown once; keep it in your platform's secret store, never in code.
Revoke it at once if it may have leaked ([[revoke-a-token]]).

## If something goes wrong

- **401**: the key is wrong, expired or revoked; make a new one.
- **403**: the account signed in but lacks the role or area; give it the role on that model, or widen the key's areas.
- **A key may have leaked**: revoke it at once; nothing else is affected.

## A worked example

Protea Insurance's nightly Power BI refresh broke when the analyst who set it up left. The fix: a Super Admin
makes a service account *powerbi-refresh* (**System admin › Machine access**), gives it **Report Viewer** on the
models the reports read, and creates an API key limited to the OData area, read only, with a one-year expiry. The key
is shown once and goes into Power BI's credential store. The refresh no longer depends on a person, and the audit
trail shows every read as *powerbi-refresh*.

## Read next

- [[roles-and-access]]
