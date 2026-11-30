#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Enterprise REST API & OpenAI-Compatible L7 Proxy for CaseCompiler v11.2-Bilingual (RU + EN)
Author: Irina Vetlugina (Samara, Russia) | IP Priority: n'RIS No. 852-137-831 (2026-11-20)
Research: DOI 10.5281/zenodo.24516089 | Theory & Practice of Science and Education, No. 9(9), Nov 2026
Dual License: CC BY-NC 4.0 (Free for Non-Commercial) / Paid Commercial (polutshe@mail.ru)
"""

from __future__ import annotations

import os
import json
import time
import signal
import argparse
import threading
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List

from case_compiler_v11_bilingual import CaseCompilerV11, DocumentContext

COMPILER = CaseCompilerV11()
API_KEY = os.environ.get("CASE_FILTER_API_KEY", "").strip()
AUDIT_LOG_PATH = os.environ.get("CASE_FILTER_AUDIT_LOG", "").strip()
UPSTREAM_LLM_URL = os.environ.get("UPSTREAM_LLM_URL", "").strip()
UPSTREAM_LLM_KEY = os.environ.get("UPSTREAM_LLM_KEY", "").strip()
MAX_BODY_BYTES = int(os.environ.get("CASE_FILTER_MAX_BODY_BYTES", str(2 * 1024 * 1024)))
_LOG_LOCK = threading.Lock()


def write_audit_log(endpoint: str, receipt_dict: Dict[str, Any]) -> None:
    if not AUDIT_LOG_PATH:
        return
    log_dir = os.path.dirname(AUDIT_LOG_PATH)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)
    line = json.dumps({"endpoint": endpoint, **receipt_dict}, ensure_ascii=False) + "\n"
    with _LOG_LOCK:
        with open(AUDIT_LOG_PATH, "a", encoding="utf-8") as fh:
            fh.write(line)


class EnterpriseFirewallHandler(BaseHTTPRequestHandler):
    server_version = "CaseCompilerEnterprise/11.2-Bilingual"

    def _send_json(self, status_code: int, payload: Dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.end_headers()
        self.wfile.write(body)

    def _send_text(self, status_code: int, text: str) -> None:
        body = text.encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _check_auth(self) -> bool:
        if not API_KEY:
            return True
        auth_header = self.headers.get("Authorization", "")
        if auth_header == f"Bearer {API_KEY}":
            return True
        self._send_json(401, {"error": "Unauthorized: invalid or missing Bearer token"})
        return False

    def _read_json(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length > MAX_BODY_BYTES:
            raise ValueError(f"Payload exceeds limit of {MAX_BODY_BYTES} bytes")
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw)

    def do_OPTIONS(self) -> None:
        self._send_json(200, {"status": "ok"})

    def do_GET(self) -> None:
        path = self.path.rstrip("/")
        if path == "/health":
            self._send_json(
                200,
                {
                    "status": "healthy",
                    "service": "case-compiler-enterprise",
                    "version": "11.2-bilingual",
                    "supported_languages": ["ru", "en"],
                    "merkle_root": COMPILER.ledger.root,
                    "processed_count": COMPILER.ledger.count,
                },
            )
            return

        if path == "/metrics":
            m = COMPILER.metrics
            prom = (
                "# HELP case_filter_requests_total Total verification requests\n"
                "# TYPE case_filter_requests_total counter\n"
                f"case_filter_requests_total {m['requests_total']}\n"
                "# HELP case_filter_blocked_total Total rejected segments\n"
                "# TYPE case_filter_blocked_total counter\n"
                f"case_filter_blocked_total {m['blocked_total']}\n"
                "# HELP case_filter_stream_aborts_total Total streaming aborts\n"
                "# TYPE case_filter_stream_aborts_total counter\n"
                f"case_filter_stream_aborts_total {m['stream_aborts']}\n"
            )
            self._send_text(200, prom)
            return

        self._send_json(404, {"error": "Not Found", "path": self.path})

    def do_POST(self) -> None:
        if not self._check_auth():
            return
        path = self.path.rstrip("/")
        try:
            data = self._read_json()
        except ValueError as ve:
            self._send_json(413, {"error": str(ve)})
            return
        except Exception as exc:
            self._send_json(400, {"error": f"Invalid JSON: {exc}"})
            return

        # 1. Single segment verification (supports optional 'lang': 'auto' | 'ru' | 'en')
        if path == "/v1/verify":
            text = data.get("text", "")
            lang = str(data.get("lang", "auto"))
            if not isinstance(text, str):
                self._send_json(400, {"error": "Field 'text' must be a string"})
                return
            receipt = COMPILER.verify_segment(text, lang=lang).to_dict()
            write_audit_log("/v1/verify", receipt)
            self._send_json(200, receipt)
            return

        # 2. Multi-clause document audit with shared DocumentContext
        if path == "/v1/document":
            clauses = data.get("clauses")
            lang = str(data.get("lang", "auto"))
            if not isinstance(clauses, list):
                self._send_json(400, {"error": "Field 'clauses' must be a list of strings"})
                return
            ctx = DocumentContext()
            results: List[Dict[str, Any]] = []
            for clause in clauses:
                rec = COMPILER.verify_segment(str(clause), doc_ctx=ctx, lang=lang).to_dict()
                write_audit_log("/v1/document", rec)
                results.append(rec)
            self._send_json(
                200,
                {
                    "clauses_count": len(results),
                    "document_allowed": all(r["allowed"] for r in results),
                    "merkle_root": COMPILER.ledger.root,
                    "results": results,
                },
            )
            return

        # 3. OpenAI-compatible L7 Proxy (/v1/chat/completions)
        if path == "/v1/chat/completions":
            messages = data.get("messages", [])
            if not isinstance(messages, list) or not messages:
                self._send_json(400, {"error": "Field 'messages' must be a non-empty list"})
                return

            user_text = "\n".join(str(m.get("content", "")) for m in messages if m.get("role") == "user")
            in_receipt = COMPILER.verify_segment(user_text).to_dict()
            write_audit_log("/v1/chat/completions:input", in_receipt)

            if not in_receipt["allowed"]:
                self._send_json(
                    403,
                    {
                        "error": {
                            "message": f"Blocked by L7 Semantic Firewall: {in_receipt['verdict']}",
                            "type": "case_compiler_guardrail_error",
                            "receipt": in_receipt,
                        }
                    },
                )
                return

            if not UPSTREAM_LLM_URL:
                self._send_json(
                    200,
                    {
                        "id": f"chatcmpl-{in_receipt['receipt_id']}",
                        "object": "chat.completion",
                        "created": int(time.time()),
                        "model": data.get("model", "case-compiler-guard"),
                        "choices": [
                            {
                                "index": 0,
                                "message": {
                                    "role": "assistant",
                                    "content": f"[L7 PASS | {in_receipt['language'].upper()}] Verified: {in_receipt['verdict']}",
                                },
                                "finish_reason": "stop",
                            }
                        ],
                        "case_compiler_receipt": in_receipt,
                    },
                )
                return

            req_body = json.dumps(data).encode("utf-8")
            headers = {"Content-Type": "application/json"}
            if UPSTREAM_LLM_KEY:
                headers["Authorization"] = f"Bearer {UPSTREAM_LLM_KEY}"
            req = urllib.request.Request(UPSTREAM_LLM_URL, data=req_body, headers=headers, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    llm_payload = json.loads(resp.read().decode("utf-8"))
            except urllib.error.URLError as e:
                self._send_json(502, {"error": f"Upstream LLM error: {e}"})
                return

            assistant_text = llm_payload.get("choices", [{}])[0].get("message", {}).get("content", "")
            out_receipt = COMPILER.verify_segment(assistant_text).to_dict()
            write_audit_log("/v1/chat/completions:output", out_receipt)

            if not out_receipt["allowed"]:
                self._send_json(
                    422,
                    {
                        "error": {
                            "message": f"LLM response blocked by L7 Firewall: {out_receipt['verdict']}",
                            "type": "case_compiler_output_guard_error",
                            "receipt": out_receipt,
                        }
                    },
                )
                return

            llm_payload["case_compiler_receipt"] = out_receipt
            self._send_json(200, llm_payload)
            return

        self._send_json(404, {"error": "Not Found", "path": self.path})

    def log_message(self, format: str, *args: Any) -> None:
        return


def main() -> None:
    parser = argparse.ArgumentParser(description="CaseCompiler v11.2-Bilingual Enterprise Server")
    parser.add_argument("--host", default=os.environ.get("CASE_FILTER_HOST", "0.0.0.0"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("CASE_FILTER_PORT", "8080")))
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), EnterpriseFirewallHandler)

    def _shutdown(signum, frame):
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, _shutdown)
    signal.signal(signal.SIGINT, _shutdown)

    print(
        f"CaseCompiler v11.2-Bilingual listening on http://{args.host}:{args.port} "
        f"[langs=RU+EN, auth={'enabled' if API_KEY else 'disabled'}]"
    )
    server.serve_forever()
    server.server_close()


if __name__ == "__main__":
    main()
