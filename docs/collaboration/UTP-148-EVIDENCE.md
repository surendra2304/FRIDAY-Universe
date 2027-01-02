# UTP-148 evidence — versioned procedural lesson scope

Claim: hub #4554 comment 8036385904, branch
`muse5/utp-148-procedural-lesson` off main `cc9f7a2929`.

Baseline: no versioned procedural lesson registry with approved-scope
retrieval in Memora.

Fix: new Memora/memora/procedural_lessons.py. Allowed retrieval cites
matching versioned lesson in local draft; unrelated/out-of-scope get
no lesson text; action always None. Tests wired into explicit
test-memora CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
