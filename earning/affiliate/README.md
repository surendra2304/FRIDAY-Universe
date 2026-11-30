# AFFILIATE agent (TASK-EARN-057)

Standalone earning agent — turns partner-store product links into
commission-tracked profit links (EarnKaro / Cuelinks / Amazon Associates)
and keeps a clicks-orders-profit ledger. NOT inside Cortex. Sibling of
EARN-056 (EARN-OPS), EARN-058 (TRAFFIC), EARN-059 (PRODUCTS).

## Networks

| Network | Account | Mint route | Payout |
|---|---|---|---|
| EarnKaro | EXISTS (owner; User ID per board — do NOT create a second) | "Make Profit Link" in the EarnKaro app/website, owner session | Min Rs.10 confirmed profit, NEFT to bank |
| Cuelinks | NOT created — owner-gated | Link Kit / extension / Telegram bot / API (publisher account) | Min Rs.500 (India bank), Net-60 |
| Amazon Associates (direct) | NOT created — owner-gated | `tag=<store>-21` on the product URL | Associates rules; tax details owner-gated |

Amazon is also reachable through Cuelinks' Amazon campaign (no separate
Associates login) — the route this agent uses until the owner creates a
direct Associates account.

## Hard gates

- **No minting in code.** A profit link is minted only inside the network's
  own session (EarnKaro app/website, Cuelinks Link Kit, Associates tag).
  `mint_request()` returns the steps; the minted URL stays `None` until the
  owner pastes the real one back via `record_minted()`. Fabricated profit
  URLs are refused by design.
- **Account gate.** `mint_request()` refuses Cuelinks / Amazon until the
  owner creates those accounts. EarnKaro is the only configured network.
- **Share gate.** `share()` refuses unless the link is minted AND the owner
  approved that link. This agent never posts or shares on its own.
- **Honest ledger.** Clicks / orders / profit come from network dashboards
  only (manual read-back). Nothing is invented. Pending profit becomes
  confirmed only on dashboard confirmation.

## First link

`first-profit-link-draft.md` — EarnKaro route, Amazon.in product verified
live 2026-11-30 (see the draft). Status: DRAFT — mint is one tap in the
owner's EarnKaro app; the minted URL is filed here once pasted back.

## Use

```python
from affiliate_agent import first_link_draft, mint_request, record_minted, share

link = first_link_draft("Atomic Habits (paperback) — James Clear",
                        "https://www.amazon.in/dp/1847941834")
steps = mint_request(link)          # steps for the owner; no URL returned
# ... owner mints in the EarnKaro app, pastes the real link back ...
record_minted(link, "<real profit link from EarnKaro>")
link.owner_approved = True
share(link, "whatsapp")
```

## Tests

```sh
python3 -m pytest earning/affiliate/test_affiliate_agent.py -v
```
