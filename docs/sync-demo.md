# Site pairing, shown live: `eax sync-demo`

`eax sync-demo` plays the other site of a site pairing on this computer, so one installation can show pairing working
while you watch, both ways:

- **out (EA Explorer to the utility).** Change something in a model on EA Explorer and commit it. Within seconds the
  utility prints what changed.
- **in (the utility to EA Explorer).** The utility changes values in a model at random. Open the model on EA Explorer
  and watch them change.

It is the demonstration for the manual test **02 Site mirror** (steps 02-18 to 02-20; manual-tests, sheet 02). The
automated tests are `eax test site-mirror` and full site replication (System admin > Self-test > Full site
replication).

The owner asked for it on 29 Nov 2026, 17:15, and said how it should work and be tested at 17:32.

## Before you start

- **EA Explorer running** on this computer, and you signed in as a **Super Admin** (only a Super Admin pairs sites).
- **A model with entities in it**, for example the test model of the manual test:
  1. Model Admin > New model `Protea Claims (02 mirror)`, ArchiMate 4.
  2. Import and export > Upload `manual-tests\02-site-mirror\protea-claims-model.zip`.
  3. Commit.
- **The rebuilt api** (14.10.0 with D1001). An address of `localhost` reaches this computer only from then on.
- **Port 8080 free** for `out`, or choose another with `--port`.

Run it in the EA Explorer folder: `.\eax sync-demo ...` on Windows, `./eax sync-demo ...` on Linux and macOS.

## out: EA Explorer to the utility

**1. Start it.**

```
.\eax sync-demo out
```

It listens on port 8080 and shows what to put on EA Explorer:

```
  Listening on port 8080.

  On EA Explorer: System Admin > Running > Site pairings > Pair with a site:
      Name:                        anything, for example: demo on this laptop
      The other site's address:    https://localhost:8080
      Pairing key:                 eaxp_4f1c...
      What is sent:                Content sync
      What:                        the entire site, or the models you choose
      The other site's certificate: press Read; it shows 3a9e5b0c71d2e4f8...: if it matches, tick It matches: trust it
      Save, then press Sync now on the pairing.
  Waiting for EA Explorer...
```

**2. Pair on EA Explorer.** On System Admin > Running > Site pairings > **Pair with a site**:

| Field | What to put |
|---|---|
| Name | Anything |
| The other site's address | `https://localhost:8080` |
| Pairing key | The key the utility shows |
| What is sent | Content sync |
| What | **The entire site**, or **Chosen models and projects** and tick the ones you want |
| The other site's certificate | Press **Read**; the fingerprint must start as the utility shows; tick **It matches: trust it** |

**3. Save, then press Sync now** on the pairing.

The utility says it is paired. The first batch arrives with every model you chose and what each holds:

```
17:40:12  paired with 'EA Explorer (laptop)' (EA Explorer 14.10.0). Press Sync now.
17:40:20  batch 1 from EA Explorer (laptop): every SHA-256 right
  model Protea Claims (02 mirror) (commit 3):
  holds 32 entities and 34 relationships:
       7  Application Component
       4  Capability
       ...
  From now on, change anything in the model on EA Explorer and commit: it shows here within 10 seconds.
```

**4. Change something and commit.** Change a value, a description or a name. Add or delete an entity, add or remove
a relationship. Commit: only committed changes are sent. Within 10 seconds:

```
17:42:31  batch 2 from EA Explorer (laptop): every SHA-256 right
  model Protea Claims (02 mirror) (commit 4):
  ~ Application Component    ClaimCentre: lifecycle Plan -> Live
  ~ Application Component    ClaimCentre: description '' -> 'Moving to the cloud in 2027'
  + Capability               Claims Analytics
  + Serving: ClaimCentre -> Claims Analytics
```

| Mark | Meaning |
|---|---|
| `+` | Added |
| `~` | Changed: the value's code, before -> after |
| `-` | Removed |

Only what changed is sent, so a batch holds just the models changed since the last one. Every batch is checked as Site 2
checks it (its order, every item's SHA-256) and kept in `work\sync-demo\received`.

**5. Stop it.** Press **Ctrl+C**, and remove the pairing on Site pairings (or run `eax sync-demo clean`).

## in: the utility to EA Explorer

**1. Start it.**

```
.\eax sync-demo in
```

It asks for a key:

```
  On EA Explorer: System Admin > Running > Site pairings > Make a key (any name), and copy it.
  Paste the key here:
```

**2. Make a key on EA Explorer.** On System Admin > Running > Site pairings > **Make a key**, give it any name, then
copy the key (it is shown once).

**3. Paste it in the utility.** It asks which model gets the random values. It lists every model with entities; type
the number or the name. Next time Enter keeps the same one, or name it with `--into "Protea Claims (02 mirror)"`.

```
     1. Fynbos Commercial (705 entities)
     ...
     9. Protea Claims (02 mirror) (32 entities)
  Which model gets the random values (number or name): 9
17:50:02  paired and accepted (as Accept on Site pairings does); the values go to 'Protea Claims (02 mirror)'.
  Open 'Protea Claims (02 mirror)' on EA Explorer: a value changes every 15 seconds.
```

The utility accepts the pairing for you, as a Super Admin pressing **Accept** on Site pairings would.

**4. It sends random values.** Every 15 seconds it takes the model as it is now and changes one entity at random:

- **A number it holds** (a cost, a count, a score) goes up or down by 5 to 25%.
- **Otherwise its description** becomes `Set by eax sync-demo at <time>: <a word> <a number>`.

It sends the model as a batch and commits it at once:

```
17:50:17  -> Application Component Customer Portal: annual_cost 250000 -> 281300  (committed)
17:50:32  -> Capability Fraud Detection: description '' -> 'Set by eax sync-demo at 17:50:32: kestrel 512'  (committed)
```

**5. See it in the model.** Open the model on EA Explorer, and the entity named on the line. Refresh the page to see the
new value. **Changes** (the change log) shows each as a commit by `sync:<the key's name>`. Only the one value changes:
the utility starts from the model as it is each time.

**6. Stop it.** Press **Ctrl+C**, and remove the pairing on Site pairings (or run `eax sync-demo clean`).

## Every option

| Command or option | What it does | Default |
|---|---|---|
| `eax sync-demo` | Asks out or in, then as above | |
| `eax sync-demo out` | EA Explorer to the utility | |
| `--port N` | out: the port it listens on (the address is `https://localhost:N`) | 8080 |
| `--push-every N` | out: send what changed every N seconds | 10 |
| `eax sync-demo in` | The utility to EA Explorer | |
| `--into NAME` | in: the model that gets the values (else asked; the last one kept in `work\sync-demo\demo.json`) | asked |
| `--every N` | in: a random value every N seconds | 15 |
| `--count N` | in: stop after N values (0: until Ctrl+C) | 0 |
| `--commit now\|itself` | in: commit each at once (`now`), or let EA Explorer commit it by itself within the minute | now |
| `--seed N` | in: the same random values every time (a demonstration that can be repeated) | random |
| `eax sync-demo clean` | Removes every pairing with the demo, on either side | |

## What it leaves behind

- **The pairings**, until you remove them on Site pairings or run `eax sync-demo clean`.
- **The values sent stay in the model.** Each is a commit in its change log. Before each, EA Explorer keeps the model as
  it was: a model backup, and a tag "Backup of ... restored". Use a test model, and delete it afterwards.
- **The batches received and the certificate:** `work\sync-demo` and `work\sync-sim`. Delete them when no longer needed.
- **The model chosen for `in`:** `work\sync-demo\demo.json` (never a key).

## How it works

- **out.** The utility is Site 2. It listens on the port, with a certificate EA Explorer makes for it; you trust it by
  its fingerprint.
  - **Reaching it.** An address of `localhost` means this computer. Inside EA Explorer's containers `localhost` is the
    container itself, so EA Explorer reaches it through the computer instead: `host.docker.internal`, or the default
    gateway on Linux (D1001). A second installation on the same laptop is paired at `https://localhost:<its port>` the
    same way.
  - **Sending what changed.** A pairing can send by itself only every 5 minutes or more. To show a change within seconds,
    the utility asks EA Explorer every 10 seconds to send what changed, the step the automatic sync runs.
  - **Showing a change.** Each batch holds each model's backup file. The utility reads its `restore/side.json` (every
    entity with its values, every relationship) and compares it with the one before.
- **in.** The utility is Site 1. It introduces itself with the key; EA Explorer accepts the pairing.
  - **Each value.** The utility sends the model's backup file, taken from EA Explorer seconds before, with one value
    changed.
  - **Committing it.** EA Explorer takes the batch as any batch (in order, checked) and commits it. Committing puts the
    model back as the batch holds it, as a sync from another site does.
- **The installation's side** (pairing, sending, accepting, committing) is EA Explorer's own code (`eax/pairing.py`),
  run in its api container.

## The manual test

Sheet **02 Site mirror**, steps 02-18 to 02-20. Record each on System admin > Self-test > Manual tests.

| Step | What |
|---|---|
| 02-18 | out with the entire site: the first batch, then a change shown |
| 02-19 | out with one chosen model: an entity added, a value changed, an entity deleted |
| 02-20 | in: the key pasted, random values seen in the model |

## When something goes wrong

| What you see | What to do |
|---|---|
| `Port 8080 is in use` | `--port 8091`, and use `https://localhost:8091` on EA Explorer |
| Read the certificate says the site did not answer | The utility must be running. Rebuild the api so `localhost` reaches this computer (D1001). Or use `https://host.docker.internal:8080` |
| Pairing says the certificate changed | The utility makes a new certificate each time it starts: pair again (Read, tick It matches) |
| `Keeping keys needs EAX_REMOTE_SECRET_KEY` | Run `eax test site-mirror` once; it sets it |
| Nothing shows after a change (out) | Commit it: only committed changes are sent |
| `That is not a pairing key` (in) | Copy the whole key from Make a key; it starts with `eaxp_` |
| The value does not show (in) | Refresh the model's page; with `--commit itself` wait up to a minute |
