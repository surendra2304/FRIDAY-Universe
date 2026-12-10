# UTP-172: all 12 offline requests accounted for

[Runner](scenarios/utp_172_gateway_mixed_fixture.py) exercised the actual Inference gateway from pinned revision `5b2a4b7a9e57716e69e03e74e2cf933ce83b4b17`, three synthetic capability routes and no network or credentials. Run with `PYTHONPATH=<repo>/Inference python scenarios/utp_172_gateway_mixed_fixture.py`.

- Chat: 4 completions; JSON: 3 completions and 1 typed schema failure; vision: 3 completions and 1 typed timeout.
- All 12 IDs had one captured terminal outcome and the intended route. At most three calls were active; mock counters ended at zero. The timeout fixture ended after about 1.00 second; successful fake calls were roughly 10–11 ms.

The named offline scenario passed. Timing reflects only the local fixture; this is not historical Wave 5 or a production capacity result, and is not a new code implementation.
