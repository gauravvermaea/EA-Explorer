---
title: Receive webhooks
summary: A signed message to your system the moment something happens in EA Explorer, checked, retried and logged.
group: Taking data out
roles: developer, system-admin
screen: #/admin/system
---

## Why do this

A webhook sends a message to another system when something happens in EA Explorer: changes committed or sent for review, the metamodel changed, a request made, a model created or retired. The other system acts at once instead of asking every few minutes whether anything changed. See [[bringing-data-in-and-out]].

Each message is signed with a secret only EA Explorer and your system know, so your system can be sure it came from EA Explorer and was not changed on the way. A message your system does not take is sent again, and every attempt is kept.

**In TOGAF terms:** Communicating the architecture: views and data for stakeholders and other systems. See [[ea-explorer-and-togaf]].

**The goal:** Another system is told the moment something changes, and can trust the message.

> **Before you start** An IT Admin or Super Admin adds the webhook. Your system needs an address EA Explorer can reach,
> starting `https://` (or `http://` inside your network).

## Steps

1. Open **System Admin › Settings › System settings**, **Webhooks**, and **Add webhook**.
2. Give it a name, your address, and the kinds it receives: `commit`, `metamodel`, `request`, `model`, `system`, `task`. None ticked means all.
3. **Save**, then copy its secret into your system's configuration.
4. Press **Test**: EA Explorer sends one test message at once and says what your system answered.
5. Make your system check the signature of every message before it acts on it (below).

## What arrives

A `POST` with a JSON body, and these headers:

| Header | Holds |
| --- | --- |
| `X-EAX-Event` | What happened, such as `commit.committed`, or `webhook.test` for the test |
| `X-EAX-Delivery` | This delivery's id: the same if a message is sent again, so your system can ignore one it already handled |
| `X-EAX-Signature` | `sha256=` and the HMAC-SHA256 of the exact body, with the webhook's secret |
| `User-Agent` | `EA-Explorer-Webhook/1` |

The body (the test message as an example):

```
{"id": "test", "kind": "webhook.test", "category": "test", "needs_action": false,
 "title": "Test message from EA Explorer, sent by eaadmin", "body": "", "link": "",
 "actor": "eaadmin", "model": null, "created_at": "2026-12-02T13:45:00Z"}
```

## Worked example: a receiver in Python

```
import hashlib, hmac, json, os
from http.server import BaseHTTPRequestHandler, HTTPServer

SECRET = os.environ["EAX_WEBHOOK_SECRET"].encode()

class Hook(BaseHTTPRequestHandler):
    def do_POST(self):
        raw = self.rfile.read(int(self.headers["Content-Length"]))   # the exact bytes that were signed
        mine = "sha256=" + hmac.new(SECRET, raw, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(mine, self.headers.get("X-EAX-Signature", "")):
            self.send_response(401); self.end_headers(); return      # not from EA Explorer: ignore it
        msg = json.loads(raw)
        print(self.headers["X-EAX-Event"], msg["title"])
        self.send_response(200); self.end_headers()                  # any 2xx means taken

HTTPServer(("0.0.0.0", 8080), Hook).serve_forever()
```

Check the signature on the bytes as they arrived, before reading them as JSON: the same data written again with other spacing has another signature.

## What happens after

- An answer from 200 to 299 means taken. Anything else, or no answer within 10 seconds, and the message is sent again after 1, 2, 4, 8, 16, 32 and 64 minutes: eight tries, about two hours. Then it is marked failed.
- The webhook's deliveries list shows each message, its tries, your system's last answer and the error.
- A webhook can be switched off without deleting it.

## If something goes wrong

| What you see | Why | What to do |
| --- | --- | --- |
| **Test** says "Not delivered: …" with a connection error | EA Explorer cannot reach the address | Check the address, the firewall and the certificate on your side |
| **Test** says "answered HTTP 401" | Your signature check failed | Use the secret shown on the webhook, and the raw body |
| Deliveries show `failed` after eight tries | Your system was down or kept refusing | Put it right; new messages are sent as they happen |

## Related

- [Call the REST API](call-the-rest-api.md)
- [Set up alerts](set-up-alerts.md)
