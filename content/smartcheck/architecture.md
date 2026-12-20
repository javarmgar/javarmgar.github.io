---
title: SmartCheck architecture | Javier Armenta
description: How SmartCheck is built: an Android app, a Django backend with WebSockets and a Next.js guest web, with a two-pass GPT receipt reader.
path: projects/smartcheck/architecture.html
accent: #12864a
---
<p class="back"><a href="index.html">SmartCheck</a></p>

<p class="eyebrow">Architecture</p>

# SmartCheck architecture

<p class="lede">By Javier Armenta. How the first version of SmartCheck is built, from the code of the released apps.</p>

SmartCheck is a bill-splitting app. One person photographs a restaurant receipt, the backend reads the items with GPT vision, and everyone at the table picks their own items on their phone or in the browser, live. Each person then sees what they owe.

There are three parts: an Android app, a Django backend and a Next.js web app for guests. The code is private, so this page shows the design and the main classes, not the code.

## 1. Key design decisions

- **Contract first for the live table.** I wrote the WebSocket messages as JSON Schema before the server was ready, generated the Android models from them and built against a mock WebSocket server, so the Android app and the backend moved in parallel. The guest web reused the same messages. In 2026 I wrote the full spec of the REST API and the protocol from the released apps, so a new backend can keep the same contract.
- **Two GPT passes for the receipt.** One pass only copies the receipt as text; a second pass turns the text into JSON; then a math check. I measured it on 100 receipt photos: with one call, 48% passed the math check; with two passes, 87% to 92%.
- **A small, versioned protocol for the live table.** Clients send JSON Patch changes with a transaction id; the server acks every message, bumps a version and broadcasts the change; a full snapshot fixes any drift.
- **A web app only for guests.** People without Android join from a link and pick their items in the browser. No scan and no purchases on the web.
- **The server decides purchases.** The app never grants scans. The backend verifies every Google Play purchase, and the database makes each one count exactly once.

## 2. The big picture

```mermaid
flowchart LR
    subgraph Clients
        A["Android app<br/>Kotlin, Compose, Hilt"]
        W["Guest web<br/>Next.js, React"]
    end

    subgraph Backend["Backend"]
        API["Django + DRF<br/>Daphne ASGI: REST + WebSockets"]
        CW["Celery worker"]
        CB["Celery beat"]
        CRON["Hourly job:<br/>close old tables"]
        WEB["Next.js server"]
        PG[("PostgreSQL")]
        RD[("Redis<br/>broker, channel layer, cache")]
    end

    subgraph External["Outside services"]
        S3[("AWS S3<br/>receipt photos")]
        OAI["OpenAI<br/>GPT vision, 2 passes"]
        GP["Google Play<br/>Billing + Developer API"]
    end

    A -- "HTTPS REST (JWT)" --> API
    A -- "WebSocket (JWT)" --> API
    A -- "upload photo, presigned URL" --> S3
    A -- "buy scan pack" --> GP
    W -- "browser" --> WEB
    WEB -- "REST proxy" --> API
    W -- "WebSocket (JWT)" --> API
    API --> PG
    API <--> RD
    API -- "read receipt" --> OAI
    API -- "verify + consume purchase" --> GP
    CW <--> RD
    CB --> RD
    CW --> PG
    CW -- "retry consume" --> GP
    CRON --> PG
```

In one sentence: two clients talk to one Django server over REST and WebSockets; Redis connects the server's moving parts; Postgres keeps the data; S3, OpenAI and Google Play are outside services.

## 3. Android app

- **One Gradle module** with about 830 Kotlin files, split by feature packages. minSdk 26, target SDK 36. Three build types: debug, qa and release.
- **Packages instead of modules.** Features live under `ui/`: authentication, home, my tables, table detail, camera and receipt reading, monetization, settings. Shared code lives in `core` (result and error types, Retrofit setup, mappers), `network` (WebSocket), `di` (Hilt modules), `systemdesign` (theme and Compose components), `deeplink`, `analytics` and `configflag`.
- **UI.** A single activity with a Compose `NavHost`: an app-entry route, an auth graph and a main shell graph with its own nested `NavController` for the tabs. A few older screens still use Fragments.
- **MVVM.** A ViewModel per screen exposes a `UiState` as `StateFlow`, takes user actions through `onEvent(...)`, and sends one-off effects (navigation, toasts) through `SharedFlow` or `Channel`. Host composables collect effects; the other composables only draw state.
- **Data layer.** ViewModel → Repository → RemoteDataSource → Retrofit service → mapper. Results are wrapped in a typed success or error result.
- **DI.** Hilt. Binder modules map interfaces to implementations; provider modules supply Moshi, coroutine scopes, OkHttp, `SharedPreferences` and `DataStore`.
- **REST.** Retrofit + OkHttp + Moshi. A `TokenManager` adds the JWT access token; on an "expired" error it refreshes the token once, retries, and signs the user out if that fails. Debug builds can answer from local JSON files instead of the server.
- **WebSocket client.** One OkHttp WebSocket with the JWT in the `Authorization` header. It is open only when three things are true at once: the user is signed in, the app is in the foreground, and a screen is watching a table (`WebSocketConnectionGate`). This saves battery and server connections.
  - Reconnect uses exponential backoff, from 1 s up to 16 s.
  - Every message has a `txId`, and the repository waits for the server's `ack` with that `txId`, so a screen can "send and await".
  - `table.snapshot` replaces the table; `table.patch` is applied with a Kotlin JSON Patch library to a `StateFlow<Table>` that the table screens observe.
  - After a reconnect it subscribes again and resends pending actions once.
- **Play Billing.** `GooglePlayBillingManager` and `BillingRepository` launch one-time purchases of scan packs. The app sends the purchase token to the backend, and only the backend grants scans.
- **Also.** Firebase Analytics with typed events and a funnel, Crashlytics, CameraX for the receipt photo, Coil, Google and Facebook sign-in, App Links for invites and a forced update for old versions.
- **Testing.** The backend has about 300 automated tests, mostly on users and purchases, where the money and the data are. On Android I built the flows against a mock WebSocket server and mock REST responses. Next on Android: unit tests for the ViewModels and the WebSocket repository.

## 4. Backend

- **Stack.** Python, Django 4.2, Django REST Framework, SimpleJWT, Channels with Redis, Daphne, Celery, boto3 and the OpenAI SDK. One Docker image runs every backend service; only the start command changes.
- **Django apps:**

| App | What it does |
|---|---|
| `users` | Sign up with an email code, Google sign-in, JWT tokens, password reset, profile, account deletion |
| `tickets` | Receipt photos, the scan pipeline, tickets, groups and items, manual tickets |
| `rooms` | Tables, members, invitations, item assignment, the WebSocket consumer, the home screen, closing old tables |
| `monetization` | Scan balance, scan packs, Google Play purchase checks, scan use |
| `links` | Short links and App Links for invitations and password reset |
| `config` | Feature flags and the app release policy (forced update) |

- **One process for REST and WebSockets.** The ASGI router sends HTTP to normal Django and WebSockets to one route handled by `TableConsumer`. Daphne is an ASGI server, so one process serves both.
- **Real-time model.**
  - The server keeps the current table as a JSON snapshot with a version number, cached in Redis.
  - Client messages: `subscribe`, `unsubscribe`, `table.patch`, `presence.join`, `presence.leave`, `presence.ping`. Every one gets an `ack` with the client's `txId`.
  - A `table.patch` is a JSON Patch (RFC 6902). The server checks its shape (for assignments, only adding or removing a person on an item), applies it, bumps the version and sends it to the table's Channels group, so every phone and browser on that table gets it.
  - Database writes for assignments are batched and flushed about 50 ms later in one transaction. If a write fails, the server reloads the table from Postgres and sends a full snapshot to everyone.
  - Presence ("who is editing now") uses a lease in the cache that expires, so a phone that closes without saying goodbye does not stay "live" forever.
- **WebSocket auth.** The consumer validates the JWT access token when the socket opens. A bad token gets an `error` message and the socket closes.
- **Celery.** Redis is the broker. Jobs: retry failed purchase consumes (every hour), an audit record after an account is deleted, and the cleanup of expired deletion requests. A separate hourly job closes tables that stayed open too long.
- **Purchases.** Verify the token with the Google Play Developer API, then grant the scans inside a database transaction with a row lock. A unique constraint on the purchase token makes a purchase grant scans exactly once, even if the app retries. After the commit, the server tells Google to "consume" the purchase so the user can buy the same pack again; if that fails, a Celery job retries it every hour, up to 5 times.
- **Account deletion.** A user can delete their account in the app (a Google Play rule). One transaction closes the user's open tables (and tells the other members over the WebSocket), wipes the personal data, and keeps only a one-way fingerprint of the email, so nobody can delete and sign up again for free scans.
- **Tests.** About 300 test functions, most of them in `users` and `monetization`.

## 5. The receipt pipeline

1. **Presigned upload.** The app asks the backend for an S3 presigned upload URL, valid for 15 minutes, and uploads the photo straight to S3. The photo never passes through the Django server.
2. **Read with GPT, in two passes.**
   - **Pass 1, transcribe:** a vision model gets the photo and returns the receipt as plain text.
   - **Pass 2, structure:** a text model turns that text into JSON: items, quantity, unit price and total.
   - **Math check:** the sum of quantity × unit price must be within 10% of the printed total (10% covers a normal tip in Mexico). If not, Pass 2 runs once more with the error as context. If it still fails, the ticket is saved with a warning, so the user can fix it by hand.
   - The backend then creates the ticket, its products, groups and items.
3. **Use one scan.** The backend takes one scan from the user's balance. A one-to-one link between the scan use and the ticket makes it once per ticket; manual tickets are free.
4. **Share.** The owner creates a table, invites people with a link, and everyone picks items over the WebSocket.

**Why two passes.** Asking one model to read a photo and produce strict JSON at the same time made more mistakes. I wrote an evaluation command that runs each pipeline on a set of 100 receipt photos and reports the success rate, the math pass rate, the time and the cost. One call passed the math check 48% of the time; two passes passed it 87% of the time, and about 92% with the model pair we kept. Splitting "see" from "structure" also lets each pass use the cheapest model that is good enough, and the models are configuration, so they change without a code deploy.

**Before GPT.** We first tried Nanonets OCR plus GPT. GPT read our receipts better, so we moved to the two passes.

## 6. Guest web

- **Stack.** Next.js 15 (App Router), React 19, TypeScript. No UI or state library: plain React and small hand-written stores.
- **Purpose.** Let people without the Android app join a table from an invite link. It is "guest first", not a copy of the app: sign in or sign up (email code or Google), join from the link, home, my tables, and the table detail with live item picking. No receipt scan and no purchases on the web.
- **REST through a small proxy.** The browser calls Next.js route handlers, and those call the Django API.
- **Real time.** A browser WebSocket client, a reducer that applies the same JSON Patch operations as Android (`add`, `remove`, `replace`), and a small store that holds the table. Same server protocol for both clients.

## 7. Hosting of the first version

The first version runs on Render, from the same Docker image: the API (Daphne), a Celery worker, Celery beat, the hourly job, the Next.js server, managed PostgreSQL and managed Redis. Receipt photos are in AWS S3. Every push to the release branch deploys.

Next, I am moving the backend to a new stack that scales with usage. The contract in section 8 is what the new backend must keep.

## 8. The specification behind it

The sections above say how SmartCheck is built. In 2026 I also wrote a software specification that says what it does, in a way any backend stack could implement. It is the contract a new backend must keep, so the Android app and the guest web keep working.

- **Domain.** A user scans a receipt into a ticket (lines, one item per unit, totals, tip). The ticket becomes one table. Members (one owner, many guests) pick items, and a shared item splits equally. Each person pays their items plus a part of the tip in proportion to what they ate.
- **Life of a table.** Open for 24 hours, then closed by the owner or by the hourly job, as complete (everyone finished) or incomplete. The owner can reopen it.
- **Contract.** About 35 REST endpoints with one error shape, and one WebSocket protocol for the live table: a full snapshot on subscribe, JSON Patch changes, an ack for every message, and presence with a lease.
- **Plan versus build.** The 2023 plan had a group vote on the split method, a tip vote and in-app payments. The build replaced the vote with live item picking. The spec records what changed and what the next backend improves.

## 9. What I would do next

| Topic | Next step |
|---|---|
| The scan runs inside the HTTP request in version 1 | Run it as a background job and push the result over the WebSocket the app already has |
| Scaling | Then run more than one web instance; Redis already lets WebSocket messages cross processes |
| Android modules | Split by feature when the team grows; for one Android developer, packages are enough |
| Android tests | Unit tests for the ViewModels and the WebSocket repository first |
| Infrastructure | Keep the infrastructure as code, in one place, in the new backend |

<div class="links">
  <a class="button" href="case-study.html">Read the case study</a>
  <a class="button secondary" href="index.html">Back to SmartCheck</a>
</div>
