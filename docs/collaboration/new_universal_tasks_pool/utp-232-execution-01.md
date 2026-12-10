# Stratex UTP-232: preserve the new archived open after a booked demo close

[Product review fix](https://github.com/surendra2304/FRIDAY-Universe/commit/e62ad904bdaf732c541f051bc5ad03f4d56d8080).

UTP-094 already proved normalization in direct close lookup. This narrower follow-up tested an **actual reopen anchor lookup**: the old close was booked, then a fresh historical-alias tag and a later adoption marker appeared. The original helper could skip the real reopen tag in favor of the later marker. Both side cases now preserve the original reopen timestamp. Two negative controls prove an opposite-side close does not reanchor the fixture and an unknown side is not matched.

**Four new archived cases passed; all ten UTP-094 archived close checks still pass.** Both files stayed byte-identical in every fixture. The fixture was local and read-only; no credentials, venue, market data, daemon, deployment, or order was accessed.
