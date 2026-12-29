"""Prints what was loaded in the container, which model each agent used, and the result."""
import json, sys
from pathlib import Path

out = Path(sys.argv[1])
rows = [json.loads(l) for l in (out / "run.jsonl").read_text().splitlines() if l.startswith("{")]
init = next((r for r in rows if r.get("subtype") == "init"), {})
end = next((r for r in reversed(rows) if r.get("type") == "result"), {})
plugins = [p["name"] for p in init.get("plugins", []) if not p["name"].startswith("cc-plugin-")]  # those ship inside Claude Code
print("plugins loaded:", plugins, "| MCP servers:", len(init.get("mcp_servers", [])), "| Claude Code", init.get("claude_code_version"))
for f in sorted(out.glob("home/.claude/projects/*/*/subagents/*.jsonl")):
    meta = f.with_suffix(".meta.json")
    kind = json.loads(meta.read_text()).get("agentType") if meta.exists() else f.stem
    print("agent", kind, sorted({m["model"] for l in f.open() if (m := json.loads(l).get("message") or {}).get("model")}))
print("result:", end.get("subtype"), "| error:", end.get("is_error"), "| cost at list price: $%.3f" % end.get("total_cost_usd", 0))
print((end.get("result") or "")[:1500])
raise SystemExit(plugins != ["omc-slim"] or end.get("is_error", True))
