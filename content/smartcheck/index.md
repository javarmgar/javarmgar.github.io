---
title: SmartCheck | Javier Armenta
description: SmartCheck, a bill-splitting app with live tables on Android and the web. Summary, 2-minute video, case study and architecture.
path: projects/smartcheck/index.html
class: project
accent: #12864a
---
<p class="back"><a href="../../index.html#projects">All projects</a></p>

<p class="eyebrow">Project 1</p>

# SmartCheck

<p class="lede">A bill-splitting app for restaurants. One person scans the receipt, and everyone at the table picks their own items on their phone or in the browser, live.</p>

<ul class="tags"><li>Android</li><li>Kotlin</li><li>Jetpack Compose</li><li>WebSockets</li><li>Django</li><li>Next.js</li><li>GPT vision</li><li>Google Play Billing</li></ul>

<div class="facts">
  <div><strong>My role</strong>Founder, product, system design, Android and web</div>
  <div><strong>Platforms</strong>Android (Google Play), web for guests</div>
  <div><strong>Time</strong>Since 2022, as a side project</div>
  <div><strong>Status</strong>Released on Google Play in 2026</div>
</div>

<div class="video">
  <video controls preload="metadata" playsinline poster="media/video-poster.jpg">
    <source src="media/smartcheck-in-2-minutes.mp4" type="video/mp4">
    Your browser cannot play this video. <a href="media/smartcheck-in-2-minutes.mp4">Download it</a>.
  </video>
</div>
<p class="caption">SmartCheck in 2 minutes: sign in, scan, join by link, pick items live on Android and web, close the table, buy scans. Recorded on the released app. While I move the backend, the demo video shows the full flow.</p>

<div class="links">
  <a class="button" href="case-study.html">Read the case study</a>
  <a class="button secondary" href="architecture.html">See the architecture</a>
</div>

## What it is

SmartCheck is a bill-splitting app for restaurants. One person takes a photo of the receipt, the backend reads the items with GPT, and everyone at the table picks their own items on their phone or in the browser, live. Then each person sees what they owe. It was released on Google Play in 2026, and the demo video shows the released app.

## Why I built it

My main goal was to build my first product from scratch and to improve my software engineering skills. It was a side project, and I worked on it when I had time.

## My role

I'm the founder and owner. I had the idea in 2022 and started it from scratch. I did the research, wrote the software requirements and designed the system, including the real-time sync with WebSockets. I built the Android app (Kotlin, Compose, MVVM, Hilt) and the guest web app (Next.js). Over time I built a team: a colleague helped me with the backend implementation, and designers made the UI and the brand. People joined and left, and I paid them for what they did.

## Two key decisions

The receipt is read in two GPT passes: one only copies the text, one turns it into JSON, and a math check catches errors. The live table sends small changes with an id and an ack, so every phone ends up with the same state, even after a reconnect. On Android I wrote the messages as JSON Schema contracts and built a mock WebSocket server, so I could build the app before the real server was ready.

<div class="shots">
  <figure><img src="media/s02-home.jpg" alt="Home screen with recent tables" loading="lazy"><figcaption>Home</figcaption></figure>
  <figure><img src="media/s04-ai-reading.jpg" alt="The app reading a receipt with AI" loading="lazy"><figcaption>Reading the receipt</figcaption></figure>
  <figure><img src="media/s05-items.jpg" alt="Items read from the receipt" loading="lazy"><figcaption>Items</figcaption></figure>
  <figure><img src="media/s08-guest-picking.jpg" alt="A guest picking items live" loading="lazy"><figcaption>Guest picking live</figcaption></figure>
  <figure><img src="media/s10-admin-totals.jpg" alt="Totals per person for the table owner" loading="lazy"><figcaption>Totals per person</figcaption></figure>
  <figure><img src="media/s12-web-guest-table.jpg" alt="A guest picking items in the web app" loading="lazy"><figcaption>Guest on the web</figcaption></figure>
</div>

## Trade-offs

I knew that market research and validation are key to a business. But my goal was to build my first product, and too much research would not have let me build it. So I did a light round of research and focused on building. Validating it as a business comes after the backend move.

## On my next product

I start from the business side: validate before building, and set a time limit first.

## Where it is now

SmartCheck is on Google Play. Next, I am moving the backend to a new stack that scales with usage. The endpoints and the WebSocket messages are the contract, so the apps keep working.

<div class="links">
  <a class="button" href="case-study.html">Read the case study</a>
  <a class="button secondary" href="architecture.html">See the architecture</a>
</div>
