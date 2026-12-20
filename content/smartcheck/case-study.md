---
title: SmartCheck case study | Javier Armenta
description: How I built SmartCheck, a bill-splitting app with live tables: my role, the team, key decisions and trade-offs.
path: projects/smartcheck/case-study.html
accent: #12864a
---
<p class="back"><a href="index.html">SmartCheck</a></p>

<p class="eyebrow">Case study</p>

# SmartCheck: case study

<p class="lede">By Javier Armenta.</p>

## In short

SmartCheck is a bill-splitting app. I had the idea in 2022, started it from scratch, and released it on Google Play in 2026. One person takes a photo of the restaurant receipt, the backend reads the items with GPT, and everyone at the table picks their own items on their phone or in the browser, live. Then each person sees what they owe.

I'm the founder and owner. I did the research and the product, wrote the software requirements, designed the system, and built the Android app and the web app. Over time I built a team to help me: a backend colleague and designers.

The full flow works, from sign in to closing the table. My goal was to build the product and grow as an engineer; validating it as a business comes after the backend move.

## The problem

When a group eats at a restaurant in Mexico, there is usually one bill for the whole table. Someone has to go through the receipt, work out who ate what, add the tip and tell everyone how much they owe. I wanted to make that fast and fair.

## Why I built it

My main goal was to build my first product from scratch and to improve my software engineering skills: research, requirements, design, building and release, the whole cycle. So I started with research, not with code. It was a side project, and I worked on it when I had time.

## My role

- **Founder and product.** I started the project alone. I did the research, wrote the requirements and the specs, defined the user flows and the metrics, and released the app on Google Play. I also set up the Google services (Play Console, Firebase, Google Cloud).
- **Software requirements and system design.** I proposed the business logic, the API endpoints and the real-time sync with WebSockets, and I designed the live table protocol.
- **Android.** I built the Android app: Kotlin, Jetpack Compose, MVVM, Hilt, Retrofit, an OkHttp WebSocket, Google Play Billing, Firebase Analytics, App Links for invites and a forced update for old versions.
- **Web.** I built the guest web app: Next.js, React, TypeScript.

## Building the team

I started alone. Then I built a team around the idea: a colleague who helped me with the backend implementation and the servers, and designers for the UI and the brand identity. People joined and people left over the years, and I paid them for what they did.

## Timeline

| When | What happened |
|---|---|
| 2022 | I had the idea. |
| 2023 | Research: a survey in April 2023 (with small prizes for the people who answered), user personas, user stories, requirements and wireframes. The first code is from April 2023. |
| End of 2023 | I started building the team; the backend work started. |
| 2024 | Backend basics: sign-up, tables, invitations, photo upload to S3. Android work when I had time. |
| 2025 | UI design and brand identity with the designers. From June, much work on Android: item picking, the tip, the live table protocol (June to August), receipt reading with GPT and analytics (December). |
| Jan to Apr 2026 | Getting ready to release: invite links, forced update, Google Play Billing, the guest web (March), the landing page, privacy policy, terms and FAQ. Google gave the app production access on 29 Apr 2026. |
| End of 2026 | I recorded demo videos of the released app and wrote a stack-independent spec of the system, to move the backend to a new stack. |

## How it works

Three parts: an Android app, a Django backend and a Next.js web app for guests. The first backend version was hosted on Render with Postgres, Redis, Celery and a cron job. Receipt photos go to AWS S3, and OpenAI GPT reads them. The full write-up, with a diagram, is on the [architecture page](architecture.html).

## Key decisions

### 1. Read the receipt with two GPT passes

We started with Nanonets OCR plus GPT. GPT read our receipts better, so we moved to GPT only. One GPT call that had to read the photo and return strict JSON at the same time made more mistakes. So we split it in two:

- Pass 1: a vision model only copies the receipt as plain text.
- Pass 2: a text model turns that text into JSON: items, quantities, prices and total.

Then a math check: the items must add up to within 10% of the printed total, because in Mexico the tip is usually 10%. If the check fails, pass 2 runs once more with the error. If it still fails, the ticket is saved with a warning and the user fixes it by hand. I tested it on 100 receipt photos: with one call, 48% passed the math check; with two passes, 87% to 92%.

### 2. A protocol for the live table

Many people pick items on the same table at the same time, so every phone must see the same state. I proposed WebSockets for this and designed the protocol, and my backend colleague implemented the server. It works like this:

- When someone picks an item, the client sends a small change (a JSON Patch), for example "add me to item 3".
- The server checks it, applies it, increases the table version and sends the change to everyone at the table.
- Every message has a transaction id, and the server answers with an ack with the same id. After a reconnect, the app resends only what was never acked.
- If something goes wrong, the server sends a full snapshot of the table, so all phones end up the same.

On Android I wrote the messages as JSON Schema contracts and generated the models from them. I also built a mock WebSocket server inside the app, so I could build the Android side before the real server was ready. The WebSocket is only open when the user is logged in, the app is in the foreground and a screen shows a table, to save battery and server connections.

### 3. A web app only for guests

Not everyone at the table has Android, or wants to install an app to pay one bill. So the web app does only the guest part: open the link, join the table, pick your items. It is not a copy of the whole app. I built it in March 2026 with Codex as my coding assistant, using the Android app and the API contracts as the reference.

### 4. Scan packs with Google Play Billing

Users buy scan packs with Google Play Billing. The app does not decide anything: the backend checks the purchase with Google before it adds the scans, and the same purchase can only add scans once.

### 5. Measure the funnel

I added Firebase Analytics with typed events, a funnel from "receipt scanned" to "bill split", and one main metric: completed split sessions.

## What worked

- The full flow works from start to end on the released app: sign in, scan, join by link, pick items live on Android and web, close the table, buy scans. All of them are in the demo videos.
- Designing the API and the WebSocket messages first, as a contract, let Android and the backend move in parallel, and the web app reused the same contract.
- I went through the whole cycle once: research, design, building a team, release on Google Play, and building with AI tools (ChatGPT, then Codex).

## Trade-offs I chose

- **Building over research.** I knew that market research and validation are key to a business. But my main goal was to build my first product and grow as an engineer, and spending too much time on research would not have let me build it. So in 2023 I did a light round (a survey, personas, user stories) and then focused on building.
- **Product over marketing.** For the same reason, I put my time into the product and left marketing for later. The first users came from our own network and a LinkedIn post.
- **A solid core first.** I put the effort into the core: the scan, the live table and the guest web. Some things are left for later: a guest mode on Android so people can join without an account, notifications and more UX polish.

## Facts

| | |
|---|---|
| Time | Since 2022, as a side project |
| Platforms | Android (Google Play), web for guests |
| Android | 829 Kotlin files in one Gradle module, split by feature packages: fine for one developer, and easy to split into modules when the team grows |

## On my next product

Now that I have built one product from scratch, the next one starts from the business side:

- Talk to real users and test if they would pay before building, and build the smallest version that tests that.
- Set a time limit before starting, and decide at the limit: continue, change or stop.
- Use hosting that scales with usage.
- Keep the specs (endpoints and WebSocket messages) as the contract, so the backend can change without touching the apps.

## Where it is now

SmartCheck is on Google Play. The next step is moving the backend to a new stack that scales with usage. The endpoints and the WebSocket messages are the contract, so the Android app and the web keep working with the new backend. After that, I want to validate it as a business: talk to users and test if they would pay.

<div class="links">
  <a class="button" href="architecture.html">See the architecture</a>
  <a class="button secondary" href="index.html">Back to SmartCheck</a>
</div>
