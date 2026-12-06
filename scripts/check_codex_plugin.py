#!/usr/bin/env python3
"""Smoke-test the Codex plugin and SessionStart hook without a live model call."""

from __future__ import annotations

import http.server
import json
import os
import shutil
import socketserver
import subprocess
import tempfile
import threading
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
EXEC_TIMEOUT_SECONDS = 45
SHARED_MANIFEST_FIELDS = ("name", "version")


def validate_codex_manifest() -> str:
    codex_manifest = json.loads(
        (ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf8")
    )
    claude_manifest = json.loads(
        (ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf8")
    )
    root_manifest = json.loads(
        (ROOT / "plugin.json").read_text(encoding="utf8")
    )
    marketplace = json.loads(
        (ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf8")
    )

    for field in SHARED_MANIFEST_FIELDS:
        assert codex_manifest.get(field) == claude_manifest.get(field), (
            f".codex-plugin/plugin.json and .claude-plugin/plugin.json disagree on {field}"
        )
        assert root_manifest.get(field) == claude_manifest.get(field), (
            f"plugin.json and .claude-plugin/plugin.json disagree on {field}"
        )

    assert codex_manifest.get("skills") == "./skills/", (
        f"Expected skills './skills/' in .codex-plugin/plugin.json, got {codex_manifest.get('skills')!r}"
    )

    openai_ext = root_manifest.get("extensions", {}).get("com.openai", {})
    assert openai_ext.get("hooks") == "./hooks/hooks.json", (
        f"Expected extensions.com.openai.hooks='./hooks/hooks.json' in plugin.json, got {openai_ext.get('hooks')!r}"
    )

    plugin_names = {entry.get("name") for entry in marketplace.get("plugins", [])}
    assert codex_manifest["name"] in plugin_names, (
        f"{codex_manifest['name']!r} missing from .agents/plugins/marketplace.json"
    )

    return str(codex_manifest["version"])


def stage_plugin_checkout(destination: Path) -> None:
    """Copy tracked repository files into a scratch Codex plugin cache directory."""
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        capture_output=True,
        check=False,
    )
    if result.returncode == 0 and result.stdout:
        for raw_rel in result.stdout.split(b"\0"):
            if not raw_rel:
                continue
            rel = raw_rel.decode("utf8")
            src = ROOT / rel
            if not src.is_file():
                continue
            dst = destination / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        return

    shutil.copytree(
        ROOT,
        destination,
        ignore=shutil.ignore_patterns(".git", "node_modules", ".pytest_cache", "__pycache__"),
    )


class ResponsesStubServer:
    """Minimal localhost Responses API stub that records requests and replies 'ok'."""

    def __init__(self) -> None:
        self.requests: list[dict[str, Any]] = []
        captured = self.requests

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_POST(self) -> None:
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length).decode("utf8", "replace")
                captured.append(json.loads(raw))
                payload = json.dumps(
                    {
                        "type": "response.completed",
                        "response": {
                            "id": "resp_codex_smoke",
                            "status": "completed",
                            "output": [
                                {
                                    "type": "message",
                                    "id": "msg_codex_smoke",
                                    "role": "assistant",
                                    "status": "completed",
                                    "content": [{"type": "output_text", "text": "ok"}],
                                }
                            ],
                            "usage": {
                                "input_tokens": 1,
                                "output_tokens": 1,
                                "total_tokens": 2,
                            },
                        },
                    }
                )
                sse = f"event: response.completed\ndata: {payload}\n\n".encode("utf8")
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Content-Length", str(len(sse)))
                self.end_headers()
                self.wfile.write(sse)

            def log_message(self, format: str, *args: Any) -> None:
                return

        self._server = socketserver.TCPServer(("127.0.0.1", 0), Handler)
        self.port = int(self._server.server_address[1])
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    def __enter__(self) -> "ResponsesStubServer":
        self._thread.start()
        return self

    def __exit__(self, *_args: object) -> None:
        self._server.shutdown()
        self._server.server_close()


def run_codex_session(
    executable: str,
    version: str,
    port: int,
    *,
    always_on: bool,
    captured: list[dict[str, Any]],
) -> tuple[subprocess.CompletedProcess[str], list[dict[str, Any]]]:
    captured.clear()
    with tempfile.TemporaryDirectory(
        prefix="codex-smoke-", ignore_cleanup_errors=True
    ) as raw_tmp:
        root = Path(raw_tmp).resolve()
        home_dir = root / "home"
        codex_home = home_dir / ".codex"
        claude_dir = home_dir / ".claude"
        work_dir = root / "work"
        cache_dir = (
            codex_home / "plugins" / "cache" / "i-have-adhd" / "i-have-adhd" / version
        )

        codex_home.mkdir(parents=True)
        claude_dir.mkdir(parents=True)
        work_dir.mkdir()
        if always_on:
            (claude_dir / ".i-have-adhd-always").touch()

        stage_plugin_checkout(cache_dir)
        subprocess.run(["git", "init", "-q", str(work_dir)], check=True)

        (codex_home / "config.toml").write_text(
            f"""model = "gpt-5"
model_provider = "local"

[features]
hooks = true

[shell_environment_policy]
inherit = "all"

[projects."{work_dir}"]
trust_level = "trusted"

[plugins."i-have-adhd@i-have-adhd"]
enabled = true

[model_providers.local]
name = "local"
base_url = "http://127.0.0.1:{port}/v1"
env_key = "OPENAI_API_KEY"
wire_api = "responses"
""",
            encoding="utf8",
        )

        env = {
            key: value
            for key, value in os.environ.items()
            if not key.endswith("_API_KEY")
            and key not in {"ANTHROPIC_AUTH_TOKEN", "OPENAI_ACCESS_TOKEN"}
        }
        env.update(
            {
                "HOME": str(home_dir),
                "CODEX_HOME": str(codex_home),
                "CLAUDE_CONFIG_DIR": str(claude_dir),
                "OPENAI_API_KEY": "sk-codex-smoke-dummy",
            }
        )

        result = subprocess.run(
            [
                executable,
                "exec",
                "--dangerously-bypass-hook-trust",
                "--json",
                "-C",
                str(work_dir),
                "hi",
            ],
            cwd=work_dir,
            env=env,
            capture_output=True,
            text=True,
            timeout=EXEC_TIMEOUT_SECONDS,
            check=False,
        )
        return result, list(captured)


def extract_developer_texts(request_payload: dict[str, Any]) -> list[str]:
    texts: list[str] = []
    for item in request_payload.get("input", []):
        if item.get("role") != "developer":
            continue
        for block in item.get("content", []):
            text = block.get("text")
            if isinstance(text, str):
                texts.append(text)
    return texts


def assert_no_hook_errors(result: subprocess.CompletedProcess[str]) -> None:
    combined = f"{result.stdout}\n{result.stderr}"
    lowered = combined.lower()
    for needle in ("hook failed", "invalid session start"):
        assert needle not in lowered, (
            f"Codex reported a hook error ({needle!r}):\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )


def main() -> None:
    version = validate_codex_manifest()
    executable = shutil.which("codex")
    if executable is None:
        raise RuntimeError("codex executable is not available")

    with ResponsesStubServer() as stub:
        off_result, off_requests = run_codex_session(
            executable,
            version,
            stub.port,
            always_on=False,
            captured=stub.requests,
        )
        assert off_result.returncode == 0, (
            f"codex exec (always_on=False) failed ({off_result.returncode}):\n"
            f"{off_result.stdout}\n{off_result.stderr}"
        )
        assert_no_hook_errors(off_result)
        assert len(off_requests) == 1, (
            f"Expected 1 stub request with always_on=False, got {len(off_requests)}"
        )
        off_dev = extract_developer_texts(off_requests[0])
        assert not any("ADHD MODE ACTIVE (always-on)" in text for text in off_dev), (
            "Ruleset was injected without the opt-in flag"
        )

        on_result, on_requests = run_codex_session(
            executable,
            version,
            stub.port,
            always_on=True,
            captured=stub.requests,
        )
        assert on_result.returncode == 0, (
            f"codex exec (always_on=True) failed ({on_result.returncode}):\n"
            f"{on_result.stdout}\n{on_result.stderr}"
        )
        assert_no_hook_errors(on_result)
        assert len(on_requests) == 1, (
            f"Expected 1 stub request with always_on=True, got {len(on_requests)}"
        )
        on_dev = extract_developer_texts(on_requests[0])
        adhd_blocks = [
            text for text in on_dev if "ADHD MODE ACTIVE (always-on)" in text
        ]
        assert len(adhd_blocks) == 1, (
            f"Expected exactly 1 always-on ruleset block in developer messages, found {len(adhd_blocks)}"
        )
        assert "### 1. Lead with the next action" in adhd_blocks[0], (
            "Injected ruleset is missing canonical rule content"
        )
        assert "disable-model-invocation:" not in adhd_blocks[0], (
            "YAML frontmatter leaked into injected ruleset"
        )

    print("codex plugin smoke test passed")


if __name__ == "__main__":
    main()
