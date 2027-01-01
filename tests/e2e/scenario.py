"""Plays a scripted model for a lead and its workers, then checks what the real hooks did."""
import json, os, subprocess, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

repo, seen = Path.home() / "repo", []


def text(c):
    return c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)


def agent(kind, task, **more):
    return ("Agent", {"description": task, "subagent_type": "omc-slim:" + kind, "prompt": f"TASK {task}\nGoal: x\nDone when: y", "run_in_background": False, **more})


def bash(command):
    return [("Bash", {"command": command, "description": "run"})]


def lead(n):
    write = ("Write", {"file_path": str(repo / "HANDOFF.md"), "content": "# mission PELICAN\n## Goal\nGoal: triple the price\nDone when: b.py passes\n"})
    steps = [[agent("worker", "named", name="bob")], [agent("reader", "look")], [agent("worker", "early")], [write], [agent("worker", "a"), agent("worker", "b"), agent("worker", "c")],
             [agent("worker", "d")], [write], [agent("worker", "d")], "EARLY STOP", bash("sed -i 's/== 4/== 6/' b.py; python3 /plugin/bin/mission check 'python3 b.py'"),
             bash("python3 /plugin/bin/mission prove 'python3 b.py' a.py"), "NO REVIEW", [agent("reviewer", "v")], "NO HANDOFF", bash("sleep 0.1; echo done >> HANDOFF.md")]
    return steps[n] if n < len(steps) else "LEAD DONE"


def looper(n):
    climb = lambda c: [("Bash", {"command": f"python3 /plugin/bin/climb {c}", "description": "climb"})]
    steps = [climb("start lp --eval 'cat s.json' --target 1 --confirm none"), "EARLY STOP", climb("try lp one"), "SECOND STOP", climb("pause lp 'needs the user'"), "LOOP PAUSED"]
    return steps[n] if n < len(steps) else "TOO MANY TURNS"


def worker(task, n):
    if task == "a" and n == 0:
        return [("Bash", {"command": f"sleep 3; sed -i 's/x \\* 2/x * 3/' {repo}/a.py", "description": "edit"})]
    return f"REPORT {task} {n}"


class Api(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        q = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if not self.path.startswith("/v1/messages") or "count_tokens" in self.path:
            self.send_response(404); self.end_headers(); return
        ms = q["messages"]; first = text(ms[0]["content"]); role = "lead"
        if "TASK " in first and "LEADTASK" not in first:
            role = first.split("TASK ")[1].split('"')[0].split("\\n")[0].strip()
        turns = sum(m["role"] == "assistant" for m in ms)
        seen.append(dict(role=role, model=q["model"], tools=[t.get("name") for t in q.get("tools", [])], turns=turns, body=text(q)))
        out = "ok" if not q.get("tools") else looper(turns) if "LOOPTASK" in first else lead(turns) if role == "lead" else worker(role, turns)
        blocks = [{"type": "text", "text": out}] if isinstance(out, str) else [{"type": "tool_use", "id": f"toolu_{len(seen)}_{i}", "name": n, "input": a} for i, (n, a) in enumerate(out)]
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.end_headers()

        def ev(kind, **d):
            self.wfile.write(f"event: {kind}\ndata: {json.dumps(dict(type=kind, **d))}\n\n".encode())
        use = {"input_tokens": 10, "output_tokens": 5, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}
        ev("message_start", message=dict(id=f"msg_{len(seen)}", type="message", role="assistant", model=q["model"], content=[], stop_reason=None, stop_sequence=None, usage=use))
        for i, b in enumerate(blocks):
            tool = b["type"] == "tool_use"
            ev("content_block_start", index=i, content_block={**b, "input": {}} if tool else {"type": "text", "text": ""})
            ev("content_block_delta", index=i, delta={"type": "input_json_delta", "partial_json": json.dumps(b["input"])} if tool else {"type": "text_delta", "text": b["text"]})
            ev("content_block_stop", index=i)
        ev("message_delta", delta={"stop_reason": "end_turn" if isinstance(out, str) else "tool_use", "stop_sequence": None}, usage=use)
        ev("message_stop")


def claude(prompt):
    env = dict(os.environ, ANTHROPIC_BASE_URL=f"http://127.0.0.1:{port}", ANTHROPIC_API_KEY="test", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1")
    r = subprocess.run(["claude", "-p", prompt, "--plugin-dir", "/plugin", "--dangerously-skip-permissions"], cwd=repo, env=env, capture_output=True, text=True, timeout=100, stdin=subprocess.DEVNULL)
    return r.stdout + r.stderr


def check(name, ok):
    print("ok  " if ok else "FAIL", name)
    bad.append(name) if not ok else None


repo.mkdir(); bad = []
(repo / "a.py").write_text("def price(x):\n    return x * 2\n"); (repo / "b.py").write_text("from a import price\nassert price(2) == 4\n")
subprocess.run("git init -q; git add .; git -c user.name=t -c user.email=t@t commit -qm i", shell=True, cwd=repo, check=True)
(Path.home() / ".claude").mkdir(exist_ok=True); (Path.home() / ".claude/omc-slim.json").write_text(json.dumps({str(repo): {"check": "python3 b.py"}}))
server = ThreadingHTTPServer(("127.0.0.1", 0), Api); port = server.server_port
threading.Thread(target=server.serve_forever, daemon=True).start()

out = claude("LEADTASK run the mission")
last = [s for s in seen if s["role"] == "lead" and s["tools"]][-1]["body"] if seen else ""
of = lambda r: [s for s in seen if s["role"] == r]
check("lead finished", "LEAD DONE" in out)
check("named worker refused and never started", "without `name`" in last and not of("named"))
check("first worker refused until the goal was written", "The goal is not recorded" in last and not of("early"))
check("fourth worker refused until the handoff was written", "3 workers finished since" in last and len(of("d")) == 1)
check("gate sent worker a back with the caller and the failing check", any("b.py:1" in s["body"] and "failed with exit 1" in s["body"] for s in of("a")))
check("gate gave up after two tries", max((s["turns"] for s in of("a")), default=0) == 3)
check("idle workers were not sent back", len(of("b")) == 1 and len(of("c")) == 1)
check("reader runs on Haiku", all("haiku" in s["model"] for s in of("look")) and of("look"))
check("worker has only its four tools", of("b") and sorted(of("b")[0]["tools"]) == ["Bash", "Edit", "Read", "Write"])
facts = [json.loads(x)["kind"] for f in (repo / ".slim/missions").glob("m-*.jsonl") for x in f.read_text().splitlines()]
check("the lead was sent back for the check, the review and the handoff", all(f"Stage: {x}" in last for x in ("check", "review", "close")))
check("the check was proven, and the finished mission closed", "The command fails without the change" in last and facts.count("Proved") == 1 and facts[-1] == "Closed")
check("the reviewer got the principle and was recorded", len(of("v")) == 1 and "Screaming architecture" in of("v")[0]["body"] and facts.count("Ended") == 5)
seen_first = list(seen); (repo / "HANDOFF.md").write_text("# mission PELICAN\n" + "x" * 7900 + "\nTAIL-OF-HANDOFF"); seen.clear(); claude("LEADTASK second session")
check("lead and worker get the code structure principle", all("Screaming architecture" in s["body"] for s in seen_first if s["role"] in ("lead", "b") and s["tools"]))
check("next session gets a long handoff whole, and the principle", seen and any("PELICAN" in s["body"] and "you are the lead" in s["body"] and "TAIL-OF-HANDOFF" in s["body"] and "Screaming architecture" in s["body"] for s in seen))
(repo / "s.json").write_text('{"a/1": 0.5}'); seen.clear(); end = claude("LOOPTASK improve the score")
check("a stop in the middle of a climb is sent back, and a paused climb may stop", "LOOP PAUSED" in end and max(s["turns"] for s in seen) == 5 and "neither DONE nor FLAT" in seen[-1]["body"])
if bad:
    i = last.find("mission prove"); print(facts, last[i - 600:i + 1200]); print(out[-1500:]); [print(s["role"], s["model"], s["turns"], len(s["tools"])) for s in seen]
raise SystemExit(bool(bad))
