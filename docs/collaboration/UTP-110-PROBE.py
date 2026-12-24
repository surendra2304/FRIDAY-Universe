"""UTP-110 probe: synthesis prompt budget + provenance. Run from IntelX/."""
import sys
sys.path.insert(0,".")
RESULTS=[]
def check(name,ok,detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ")+name+(f" :: {detail}" if detail else ""))
try:
    from intelx.agents.prompt_budget import build_synthesis_prompt
except ImportError:
    build_synthesis_prompt=None
check("prompt budget API exists", build_synthesis_prompt is not None)
if build_synthesis_prompt:
    src=[{"source_id":"src-1","url":"https://example.test/a","excerpt":"short evidence"}]
    ok=build_synthesis_prompt(question="What?",sources=src,limit_chars=500)
    print(ok)
    check("short accepted within limit provenance retained",
          ok["status"]=="accepted" and ok["serialized_length"]<=500
          and "https://example.test/a" in ok["prompt"] and ok["source_ids"]==["src-1"])
    big=[{"source_id":"src-2","url":"https://example.test/b","excerpt":"x"*2000}]
    over=build_synthesis_prompt(question="What?",sources=big,limit_chars=500)
    check("oversized typed limited, no silent drop",
          over["status"]=="limited" and over["reason"]=="prompt_budget_exceeded"
          and over.get("prompt") is None)
    unknown=build_synthesis_prompt(question="What?",sources=src,limit_chars=None)
    check("missing policy typed limited",
          unknown["status"]=="limited" and unknown["reason"]=="missing_budget_policy")
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
