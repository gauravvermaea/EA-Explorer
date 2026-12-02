---
title: Revoke a token or API key
summary: Stop a credential at once: every call with it is refused from that moment.
group: Access for systems
roles: developer, system-admin, user
screen: #/admin/machine-access
---

## Why do this

When a token or API key may have leaked (pasted into a chat, left in a script on a shared drive, seen on a screen), or the system that used it is retired, revoking it stops every call with it at once. Nothing else is touched: its owner's other credentials and sign-in go on working.

Revoking is the safe first move whenever you are unsure: making a new credential takes a minute, and the change log still shows everything the old one did.

**In TOGAF terms:** Outside the method: this keeps the repository connected to the systems that feed it, so the Architecture Repository stays current. See [[ea-explorer-and-togaf]].

**The goal:** A credential can no longer be used, from now on.

> **Before you start** Your own: anyone. A service account's: an IT Admin or Super Admin.

## Steps

1. Open **Me › My tokens and keys** for your own, or **System Admin › Machine access** for a service account's.
2. Find it by its name and **Last used**.
3. Choose **Revoke** and confirm. It cannot be used again, and cannot be brought back.
4. If a system still needs access, make it a new credential and put the new secret where the old one was.

## Worked example: from a script

```
curl -X POST -H "Authorization: Bearer $EAX_ADMIN_TOKEN" -H "Content-Type: application/json" -d '{}' \
     https://ea.example.com/api/v1/machine-access/credentials/<credential id>/revoke
```

The credential's id is in the list `GET /api/v1/machine-access/credentials` returns.

## What happens after

- Every call with it is refused with `401` and the words "… was revoked."
- It stays in the list, marked revoked, with when and by whom.
- What it did before stays in the change log.

## If something goes wrong

| What you see | Why | What to do |
| --- | --- | --- |
| No **Revoke** on a service account's credential | Only IT Admins and Super Admins manage those | Ask one of them |
| A system stopped working after you revoked | It was still using it | Give it a new credential |

## Related

- [Get a token or API key](get-a-token-or-api-key.md)
- [Make a service account](make-a-service-account.md)
