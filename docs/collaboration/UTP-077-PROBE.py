"""UTP-077 probe: versioned prompt comparison. Run from Inference/."""
import sys
sys.path.insert(0,".")
RESULTS=[]
def check(name,ok,detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ")+name+(f" :: {detail}" if detail else ""))
try:
    from app.inference_runtime.prompt_versions import PromptRegistry, compare_versions
except ImportError:
    PromptRegistry=None
check("prompt version API exists", PromptRegistry is not None)
if PromptRegistry:
    reg=PromptRegistry(live_default="v1")
    reg.register("v1","Summarize: {text} [field:summary]")
    reg.register("v2","Summarize briefly: {text} [field:summary]")
    reg.register("v3-bad","Summarize: {text} [field:headline]")  # required field changed
    examples=[{"id":"summary","required_field":"summary"},
              {"id":"extraction","required_field":"summary"},
              {"id":"tool-plan","required_field":"summary"}]
    def grader(prompt,example):
        return f"[field:{example['required_field']}]" in prompt
    good=compare_versions(reg,baseline="v1",candidate="v2",examples=examples,
                          fixture_version="fixtures-v1",grader=grader)
    print(good)
    check("every result tied to prompt+fixture+grader",
          all(r["prompt_version"] in ("v1","v2") and r["fixture_version"]=="fixtures-v1"
              and "passed" in r for r in good["results"]) and len(good["results"])==6)
    check("pass is evidence candidate, live default unchanged",
          good["promotion"]=="evidence_candidate" and reg.live_default=="v1")
    bad=compare_versions(reg,baseline="v1",candidate="v3-bad",examples=examples,
                         fixture_version="fixtures-v1",grader=grader)
    check("breached required field blocks promotion",
          bad["promotion"]=="blocked" and reg.live_default=="v1")
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
