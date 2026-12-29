"""One-time opt-in to verified creative workflow on the dedicated public repo."""
REPO="domiono/lokalnyagentai-warsztat"
VERIFIED_BASE="76070ec5090ed82c16e0a907b1606f1c6737519d"
def allows(repo,plan):
    return repo is not None and not repo.private and repo.key==REPO and repo.base=="main" and plan.kind=="file" and plan.details.get("base_sha")==VERIFIED_BASE and plan.details.get("path") in ("creative/photo.json","creative/recipe.json") and plan.details.get("branch","").startswith("local-agent/")
def next_matches(plan,result):
    return plan.kind=="dispatch" and plan.details.get("branch")==result.get("branch") and plan.details.get("head_sha")==result.get("commit")
