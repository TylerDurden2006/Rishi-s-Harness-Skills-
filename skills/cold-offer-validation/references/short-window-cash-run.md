# Short-Window Full-Payment Run

Use this reference when the mission is one full buyer-side payment within a fixed deadline and the offer, segment, channel, or sequence may be changed to improve close probability.

## 1. Start with the success predicate

Write the success event before optimizing copy or volume:

`full amount · USD · selected lane · processor state COMPLETED · transaction ID · completion timestamp · receipt evidence`

A reply, preview, page open, quote, authorization, pending state, hold, release, spendable balance, or promise is not a sale. Keep settlement and availability states separate from completion.

## 2. Choose one active lane

Use current evidence, not nominal price:

| Evidence state | Decision |
|---|---|
| No verified buyer, capacity, or full-payment acceptance for the high-ticket offer | Keep it conditional; do not run it as a cold primary |
| Lower-ticket offer has a written contract, timed prototype, truthful capacity, and a viable payment/refund rail | Use it as the single active lane after gates pass |
| Any lane lacks identity, sender, payment, refund, scope, or recipient evidence | Hold that lane; do not compensate with volume |
| Two offers would split the operator’s attention and list capacity | Choose one; reserve the other for a separate warm exception or a separately gated fallback |

A high-ticket lane needs a buyer already in hand, the required operational fit, a fixed new scope, and explicit willingness to pay the full amount before delivery. Never turn the smaller deliverable into a higher-priced promise by changing its label.

## 3. Freeze one contract

Before writing buyer-facing copy, make one source of truth containing:

- exact amount, currency, one-time/full-payment structure;
- exact buyer inputs and exclusions;
- exact output and row count;
- clock-start event, delivery deadline, timezone, and holidays;
- current capacity and truthful queue status;
- fees, taxes/FX treatment, refund trigger, refund cost, and same-rail boundary;
- seller identity, address, support contact, descriptor, and terms URL;
- payment-state and evidence rules.

Give each load-bearing line an ID or stable field. Render the money message, terms, payment page, ledger, and copy pack from the same frozen values. Reconcile outputs from parallel writers before handoff. A price, scope, row-count, clock, refund, descriptor, identity, or state mismatch is a stop-send defect.

## 4. Compress the proof-to-payment path

Use the smallest permitted input that proves buyer-specific value:

1. Linkless, price-free first touch with a truthful opt-out and no prohibited data request.
2. On a substantive reply, request one de-identified buyer row or equivalent minimal input.
3. Build a free artifact from the buyer’s actual input and a current source; use `UNKNOWN` rather than guessing.
4. Require a concrete document and a concrete next administrative step before any money ask.
5. If the gates are green, put the free artifact, exact terms, verified fee/refund sentence, and full-payment link in the same message. This removes an avoidable buyer-dependent round-trip without removing proof.
6. After a full payment, collect the canonical paid intake and start the delivery clock only on the specified completion event.

Do not send a payment link merely because a buyer expressed interest. Do not ask for customer exports, credentials, PII, or a login to make the offer work.

## 5. Separate preparation from execution

If the source/canon is read-only, create a separate run workspace and write only new run artifacts, ledgers, and status files. Preparation may inspect sources and stage drafts; it must not imply authorization to contact, log in, submit, pay, refund, or claim success.

Before external execution, the human operator verifies:

- legal identity, entity, business name, full address, monitored support email;
- established mailbox, From/Reply-To, authentication, and suppression path;
- actual rail, account owner, KYC/receiving state, amount capability, fees, holds, release behavior, buyer-side completion display, refund path, and receipt path;
- timed delivery capacity and a truthful start date;
- current recipient identity, location, inbox, operating status, and lane fit;
- final cross-surface parity with zero placeholders or stale terms.

## 6. Hand off without leaving strategy work behind

Deliver:

- one active-lane decision and one conditional exception, if any;
- a pre-enriched, deduplicated first wave with verification fields and stop reasons;
- a copy packet with exact placeholders and no unresolved old prices/claims;
- an unpublished terms/payment checklist tied to the real account;
- a timestamped execution ledger, suppression log, and evidence directory;
- a binary go/hold decision with the next human-only task.

The operator should need to review and execute, not invent the offer, rebuild the list, or decide what “completed” means.

## 7. Stop conditions

Hold or stop the affected lane when identity, sender, payment, refund, capacity, prototype, data handling, suppression, recipient verification, or contract parity is unknown. At the deadline, record `COMPLETED` only from receipt evidence; otherwise record `NOT ACHIEVED` without extending the clock or relabeling activity.
