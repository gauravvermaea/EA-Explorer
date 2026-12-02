---
title: Connect your AI assistant
summary: Your own AI app talks to EA Explorer through MCP, as you, with your permissions: on a server, on a laptop, and from Claude Code.
group: AI
roles: user, developer
screen: #/mcp
---

## Why do this

EA Explorer has no AI of its own: it lets the assistant you already use connect through the Model Context Protocol (MCP) and work with your rights, no more. Once connected you can ask it to explore a model, compare two, find gaps, draft entities or a metamodel change, and it does the searching and cross-checking while you decide. See [[ai-in-ea-explorer]].

Every tool that would change something first answers with a preview and asks for your yes, and the model is tagged before the change, so anything an assistant did can be undone. Every call it makes is kept in your AI activity.

**In TOGAF terms:** Outside the standard's method, but in service of it: AI speeds up gathering content (phases B to D), analysis (E) and reporting to stakeholders, with people reviewing every change. See [[ea-explorer-and-togaf]].

**The goal:** Your own AI assistant works on the repository as you, and you can see everything it did.

> **Before you start** MCP is switched on in your installation (System Admin › Settings › System settings), and your
> AI app can use MCP connectors. On a laptop, a token of your own with the **MCP** area (see
> [Get a token or an API key](get-a-token-or-api-key.md)).

## Which way to connect

| Where EA Explorer runs | Your AI app | How |
| --- | --- | --- |
| A server with a public `https://` address | Claude (web or desktop) or another app with remote connectors | Add `https://<your EA Explorer address>/mcp` as a connector; sign in through the browser |
| A laptop or a server inside your network | Claude Code | `claude mcp add`, with your token |
| A laptop or a server inside your network | Claude Desktop | Its config file, with `mcp-remote` and your token |

A remote connector is called from the AI provider's servers, not your computer, so it cannot reach `localhost` or an address only your network knows. Use Claude Code or the config file for those.

## Steps

1. Open **AI (MCP) › Connect your AI assistant** and copy the address shown.
2. On a server with a public address: add it as a connector in your AI app, and sign in to EA Explorer when the browser asks.
3. Otherwise: make a token with the **MCP** area (and read-write only if the assistant should change things), then add it as below.
4. Ask something simple: *list the models I can see*.
5. Open **AI (MCP) › My AI activity**: the call is there.

## Worked example: Claude Code

In PowerShell (not cmd, which mistakes some signs in a token), with your token in an environment variable:

```
$env:EAX_TOKEN = "eaxt_your_secret"
claude mcp add --transport http eaexplorer https://ea.example.com/mcp --header "Authorization: Bearer $env:EAX_TOKEN"
```

## Worked example: Claude Desktop

Claude Desktop needs Node.js (for `npx`). Open **Settings › Developer › Edit Config** (on Windows the file is `%APPDATA%\Claude\claude_desktop_config.json`) and add:

```
{
  "mcpServers": {
    "eaexplorer": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://ea.example.com/mcp", "--header", "Authorization:${EAX_TOKEN}"],
      "env": { "EAX_TOKEN": "Bearer eaxt_your_secret" }
    }
  }
}
```

Save, quit Claude Desktop completely (from the system tray too) and start it again: **eaexplorer** appears among its tools. The token sits in `env` so that no sign in it is changed on the way.

On a laptop with its own certificate, Node does not read the Windows certificate store: trust the certificate once with `.\eax trust`, then `setx NODE_EXTRA_CA_CERTS "<EA-Enterpise>\work\data\tls\ca.crt"` and open a new window.

## What happens after

- It reads only what you may read and changes only what you may change. A token with the MCP area read only gets the reading tools only.
- A change is shown first, done only after your yes, and the model is tagged before it.
- **AI (MCP) › My AI activity** lists every call; **AI (MCP) › What it can do** lists every tool, as tiles.
- Answers carry links back to the models and entities they talk about.

## If something goes wrong

| What you see | Why | What to do |
| --- | --- | --- |
| The connector cannot reach the address | A remote connector cannot reach `localhost` or an inside address | Use Claude Code or the config file |
| `401` | The token is wrong, revoked or expired | Make a new one |
| `403` "… has no access to MCP." | The token has no MCP area | Make a token with the MCP area |
| A certificate error from Node | Node does not trust the laptop's certificate | `NODE_EXTRA_CA_CERTS`, as above |
| No tools appear in Claude Desktop | It was not restarted completely | Quit it from the system tray and start it again |

## Related

- [Explore a model with AI](explore-a-model-with-ai.md)
- [Get a token or an API key](get-a-token-or-api-key.md)
