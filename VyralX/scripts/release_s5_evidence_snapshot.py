"""Offline, exact-preimage producer-read staging for the custom live S5 source.

No service import, network, DB, media, installation, restart or remote write.
The only transformed production file is app/main.py. The two reviewed helper
postimages are copied to a separate artifact; rollback restores exact main
bytes and lists the two previously absent helper paths for removal.
"""
from __future__ import annotations
import argparse
import ast
import hashlib
import json
from pathlib import Path
import zipfile

LIVE_MAIN_SHA = "663aa245217460bfe326d4f45a6aa1c312eb5e9ab3674da860c6be77ad4f907f"
LIVE_MAIN_POST_SHA = "ed9545d74d76b2d37d8d8a7603bcf8640c9ba6e7559ae04456242f2940fd2b7e"
LIVE_VIRAL_LOOP_SHA = "d76d3cba73743b4abab4c4286fb96940c5ebdfdf197c42c989fb13f29f500bb3"
DEPENDENCIES = {
    "app/security.py":"6b884de81949cda62fe4b4efee93bc675c9edf18abc08e1b261ad9151767fcc2",
    "app/models.py":"b5360e03d9b436ad2cd599349a3ae996ca90d4d74e1b200b4f566751dc321282",
    "app/config.py":"a7ea48a51c3dceedad973dd17a821f9ae0cd8e9ec50fc16ad126df5b65b4e70e",
    "app/database.py":"2f7e40a1af126c0fec9935783f4f5a686f5b3849325cad549397ef11db515ee4",
    "requirements.lock":"e6d9855d4c4d5d16cda5c4a8b35cde95e3641429c6d60fc22968d4b26d860e8b",
    "app/services/viral_loop.py":LIVE_VIRAL_LOOP_SHA,
}
HELPERS = {
    "app/api/channel_evidence.py":"98f250cea4304a8690a80276d35bd96e72cefa0bfbb36cee3005dd049535415a",
    "app/services/tracked_analytics.py":"09487c9f1afb45d6994e859e856f1f867be3508afa731d7a6f8a114b6be70a1d",
}
LEGACY = "@app.get('/api/analytics/summary', dependencies=[Depends(require_api_key)])\ndef analytics_summary_route(db: Session=Depends(get_db)):\n    \"\"\"Aggregate channel performance, engagement cohorts, and top video metrics.\"\"\"\n    from app.services.youtube_analytics import calculate_engagement_rate, classify_performance_tier\n    metrics = db.scalars(select(VideoMetric).order_by(VideoMetric.view_count.desc()).limit(100)).all()\n    total_views = sum((m.view_count for m in metrics))\n    total_likes = sum((m.like_count for m in metrics))\n    total_comments = sum((m.comment_count for m in metrics))\n    cohorts = {'breakout': 0, 'strong': 0, 'healthy': 0, 'underperforming': 0}\n    for m in metrics:\n        tier = classify_performance_tier(m.view_count, m.like_count, m.comment_count)\n        cohorts[tier] = cohorts.get(tier, 0) + 1\n    avg_engagement = calculate_engagement_rate(total_views, total_likes, total_comments)\n    titles = {job.youtube_video_id: job.title for job in db.scalars(select(PublishJob).where(PublishJob.youtube_video_id.in_([m.youtube_video_id for m in metrics]))).all()}\n\n    def _performer(m: VideoMetric) -> dict:\n        return {'youtube_video_id': m.youtube_video_id, 'publish_job_id': m.publish_job_id, 'title': titles.get(m.youtube_video_id, ''), 'view_count': m.view_count, 'like_count': m.like_count, 'comment_count': m.comment_count, 'engagement_rate': calculate_engagement_rate(m.view_count, m.like_count, m.comment_count), 'performance_tier': classify_performance_tier(m.view_count, m.like_count, m.comment_count)}\n    return {'total_videos_tracked': len(metrics), 'total_views': total_views, 'total_likes': total_likes, 'total_comments': total_comments, 'aggregate_engagement_rate': avg_engagement, 'cohorts': cohorts, 'top_performers': [_performer(m) for m in metrics[:5]], 'bottom_performers': [_performer(m) for m in reversed(metrics[5:][-5:])]}\n"
NEW = '''@app.get("/api/analytics/summary", dependencies=[Depends(require_api_key)])
def analytics_summary_route(db: Session = Depends(get_db)):
    """Aggregate stored latest-per-video evidence, not the live channel."""
    from sqlalchemy.exc import SQLAlchemyError
    from app.services.tracked_analytics import stored_summary
    try:
        return stored_summary(db)
    except SQLAlchemyError:
        raise HTTPException(503, "Stored video analytics unavailable") from None
'''
ANCHOR = "app.include_router(analytics_router)"
EXTRA = '''from app.api.channel_evidence import router as channel_evidence_router
app.include_router(channel_evidence_router)
'''

def digest(data):
    return hashlib.sha256(data).hexdigest()

def normalized(node):
    return ast.dump(node, include_attributes=False)

def _prepare(main, expected_sha):
    """Pure source transformation; production caller passes only LIVE_MAIN_SHA."""
    if digest(main) != expected_sha:
        raise ValueError("main.py exact preimage mismatch")
    src=main.decode("utf-8")
    if "\r" in src:
        raise ValueError("unsupported source line endings")
    tree=ast.parse(src)
    functions=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))
               and n.name=="analytics_summary_route"]
    anchors=[n for n in tree.body if isinstance(n,ast.Expr) and normalized(n)==normalized(ast.parse(ANCHOR).body[0])]
    if len(functions)!=1 or len(anchors)!=1 or normalized(functions[0])!=normalized(ast.parse(LEGACY).body[0]):
        raise ValueError("legacy route or unique mount anchor changed")
    if any(isinstance(d,ast.Call) and d.args and isinstance(d.args[0],ast.Constant)
           and d.args[0].value in ("/api/analytics/channel-current","/api/analytics/publish-ledger")
           for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for d in n.decorator_list):
        raise ValueError("existing evidence route collision")
    fn,anchor=functions[0],anchors[0]
    start=min(d.lineno for d in fn.decorator_list)-1
    lines=src.splitlines(keepends=True)
    if not lines[fn.end_lineno-1].endswith("\n") or not lines[anchor.end_lineno-1].endswith("\n"):
        raise ValueError("source edit boundary not newline-terminated")
    # Work backward to preserve original line positions; exactly two bounded edits.
    edits=[(start,fn.end_lineno,NEW),(anchor.end_lineno,anchor.end_lineno,EXTRA)]
    for left,right,value in sorted(edits,reverse=True):
        lines[left:right]=[value]
    candidate="".join(lines).encode()
    after=ast.parse(candidate)
    expected=[]
    for n in tree.body:
        if n is fn:
            expected.extend(ast.parse(NEW).body)
        elif n is anchor:
            expected.extend([n,*ast.parse(EXTRA).body])
        else:
            expected.append(n)
    if normalized(ast.Module(body=expected,type_ignores=tree.type_ignores)) != normalized(after):
        raise ValueError("unexpected non-evidence source mutation")
    return candidate

def prepare_live_main(main):
    candidate = _prepare(main,LIVE_MAIN_SHA)
    if digest(candidate) != LIVE_MAIN_POST_SHA:
        raise ValueError("reviewed main.py postimage mismatch")
    return candidate

def _read_regular(root,rel):
    path=root/rel
    # Never follow symlinks in the source snapshot.
    if root.is_symlink() or any(p.is_symlink() for p in (path,*path.parents) if p==root or root in p.parents):
        raise ValueError("symlink in source snapshot")
    if not path.is_file():
        raise ValueError("required source snapshot file unavailable: "+rel)
    return path.read_bytes()

def _pack(path, files):
    with zipfile.ZipFile(path,"x",compression=zipfile.ZIP_DEFLATED) as z:
        for name,data in sorted(files.items()):
            info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
            z.writestr(info,data)
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None or set(z.namelist())!=set(files) or len(z.namelist())!=len(files):
            raise ValueError("artifact inventory mismatch")
        if any(z.read(name)!=data for name,data in files.items()):
            raise ValueError("artifact content mismatch")
    return {"archive":path.name,"sha256":digest(path.read_bytes()),"files":{k:digest(v) for k,v in files.items()}}

def seal_snapshot(snapshot, reviewed, out):
    # Explicit external directory with exact source snapshot. No installation.
    snapshot,reviewed,out=(Path(p).absolute() for p in (snapshot,reviewed,out))
    if snapshot.is_symlink() or reviewed.is_symlink() or out.is_symlink():
        raise ValueError("symlink at source or output root")
    snapshot,reviewed=snapshot.resolve(strict=True),reviewed.resolve(strict=True)
    out=out.parent.resolve(strict=True)/out.name
    if out.exists() or out.is_relative_to(snapshot) or out.is_relative_to(reviewed):
        raise ValueError("artifact output must be new and outside both source trees")
    main=_read_regular(snapshot,"app/main.py")
    proposed=prepare_live_main(main)
    for rel,sha in DEPENDENCIES.items():
        if digest(_read_regular(snapshot,rel))!=sha:
            raise ValueError("dependency preimage mismatch: "+rel)
    candidate={"app/main.py":proposed}
    for rel,sha in HELPERS.items():
        live=snapshot/rel
        if live.exists() or live.is_symlink():
            raise ValueError("helper preimage must be absent: "+rel)
        data=_read_regular(reviewed,rel)
        if digest(data)!=sha:
            raise ValueError("reviewed helper identity mismatch: "+rel)
        candidate[rel]=data
    out.mkdir(mode=0o700)
    report={"schema":"vyralx-s5-evidence-only-review/v1",
            "candidate":_pack(out/"candidate.zip",candidate),
            "rollback":_pack(out/"rollback.zip",{"app/main.py":main}),
            "rollback_remove_only_if_exact_candidate":HELPERS,
            "unchanged_dependencies":DEPENDENCIES,"live_deployment_authorized":False,
            "scope":"authenticated typed evidence routes only; no sync, media, publish, worker, rights or DB changes"}
    (out/"release-plan.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("snapshot",help="authorized isolated copy of exact live source files")
    p.add_argument("reviewed",help="reviewed VyralX source tree with exact two helper files")
    p.add_argument("out",help="new isolated artifact output directory")
    args=p.parse_args()
    print(json.dumps(seal_snapshot(args.snapshot,args.reviewed,args.out),sort_keys=True))
