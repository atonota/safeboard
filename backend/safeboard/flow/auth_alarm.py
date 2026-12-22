"""Real and false "claude_auth_required" alarms. No network calls.

Paperclip stops a run with the code "claude_auth_required" when it thinks the
Claude session of the agent is closed. Some of these alarms are false: the run
record holds a "success" result from Claude and the process was only stopped
with SIGTERM.

The board reads the record of each such run:

1. The record holds a Claude "success" result: the alarm is false.
2. Otherwise the board runs `claude auth status` with the account folder of the
   agent (CLAUDE_CONFIG_DIR). Only "açık" or "kapalı" is kept. The output of the
   command is never stored or shown.
3. An auth error text in the record ("Not logged in" and the like) or a closed
   session makes the alarm real. An open session with no auth error text makes
   it false. An agent with no known account folder stays a real alarm.

The board never logs in, never logs out and never writes to the account folder.
"""
import json
import os
import subprocess

CODE = "claude_auth_required"
REAL, FALSE = "real", "false"
OPEN, CLOSED = "açık", "kapalı"
LIST_LIMIT = 20
STATUS_TIMEOUT = 15
# Texts Claude prints when the session is closed. Matched in lower case.
AUTH_ERRORS = ("not logged in", "please run /login", "invalid api key", "oauth token has expired", "authentication_error")
_MAX_DEPTH = 3


def _objects(text, depth=0):
    """JSON objects in a record: one per line, also inside Paperclip log chunks."""
    if not text or depth > _MAX_DEPTH:
        return
    for line in str(text).splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if not isinstance(obj, dict):
            continue
        yield obj
        chunk = obj.get("chunk")
        if isinstance(chunk, str):
            yield from _objects(chunk, depth + 1)


def has_success(text):
    """True when the record holds a Claude stream-json result with subtype "success"."""
    return any(
        o.get("type") == "result" and o.get("subtype") == "success" and o.get("is_error") is not True
        for o in _objects(text)
    )


def has_auth_error(text):
    low = (text or "").lower()
    return any(t in low for t in AUTH_ERRORS)


def record_text(run, log):
    """The record of a run: its log and its own result fields.

    Paperclip's own "error" message is left out: it only repeats the alarm.
    """
    parts = [log or ""]
    for key in ("stdoutExcerpt", "stderrExcerpt"):
        if isinstance(run.get(key), str):
            parts.append(run[key])
    if isinstance(run.get("resultJson"), dict):
        parts.append(json.dumps(run["resultJson"], ensure_ascii=False))
    return "\n".join(parts)


def classify(text, session_of):
    """(verdict, reason, session) of one alarm. session_of() is called only when needed."""
    if has_success(text):
        return FALSE, "success", None
    session = session_of()
    if has_auth_error(text):
        return REAL, "authError", session
    if session == OPEN:
        return FALSE, "sessionOpen", session
    if session == CLOSED:
        return REAL, "sessionClosed", session
    return REAL, "noAccount", None


def account_dir(agent):
    """The Claude account folder of an agent (CLAUDE_CONFIG_DIR), or None."""
    cfg = (agent or {}).get("adapterConfig") or {}
    value = (cfg.get("env") or {}).get("CLAUDE_CONFIG_DIR") if isinstance(cfg, dict) else None
    if isinstance(value, dict):
        value = value.get("value")
    return value.strip() if isinstance(value, str) and value.strip() else None


def session_state(folder, runner=None, timeout=STATUS_TIMEOUT):
    """"açık" or "kapalı" for the account folder. The command output is dropped here."""
    folder = os.path.expanduser(folder)
    if not os.path.isdir(folder):  # do not let `claude` create a folder that is not there
        return CLOSED
    runner = runner or subprocess.run
    env = dict(os.environ, CLAUDE_CONFIG_DIR=folder)
    try:
        done = runner(
            ["claude", "auth", "status"],
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return CLOSED
    if done.returncode != 0:
        return CLOSED
    out = done.stdout or ""
    try:
        parsed = json.loads(out)
    except ValueError:
        parsed = None
    if isinstance(parsed, dict) and "loggedIn" in parsed:
        return OPEN if parsed["loggedIn"] is True else CLOSED
    return CLOSED if "not logged in" in out.lower() else OPEN


def summarize(runs, log_of, folder_of, check=None, name_of=None, limit=LIST_LIMIT):
    """runs: recent heartbeat runs, newest first.

    log_of(run) -> log text; folder_of(run) -> account folder or None;
    check(folder) -> "açık" or "kapalı"; name_of(run) -> agent name.
    """
    check = check or session_state
    sessions = {}

    def session_for(run):
        folder = folder_of(run)
        if not folder:
            return None
        if folder not in sessions:  # one `claude auth status` per account folder
            sessions[folder] = check(folder)
        return sessions[folder]

    out = {REAL: 0, FALSE: 0, "runs": len(runs), "alarms": []}
    for run in runs:
        if run.get("errorCode") != CODE:
            continue
        text = record_text(run, log_of(run))
        verdict, reason, session = classify(text, lambda r=run: session_for(r))
        out[verdict] += 1
        if len(out["alarms"]) < limit:
            out["alarms"].append({
                "id": run.get("id"),
                "agent": name_of(run) if name_of else run.get("agentId"),
                "verdict": verdict,
                "reason": reason,
                "session": session,
                "signal": run.get("signal"),
                "finishedAt": run.get("finishedAt"),
            })
    return out
