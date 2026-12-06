"""Lightweight local mock server for Reactive Resume v6.1.1 VHS demo."""

from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any

RESUMES: list[dict[str, Any]] = [
    {
        "id": "res_01j8k9m2",
        "name": "Senior Backend Engineer",
        "slug": "senior-backend-engineer",
        "userId": "usr_demo_01",
        "isPublic": True,
        "isLocked": False,
        "visibility": "public",
        "locked": False,
        "tags": ["python", "distributed-systems"],
        "createdAt": "2026-11-10T09:15:00Z",
        "updatedAt": "2026-12-05T14:30:00Z",
        "data": {
            "basics": {
                "name": "Alex Smith",
                "headline": "Senior Backend Engineer",
                "email": "alex@example.com",
            },
            "sections": {},
        },
    },
    {
        "id": "res_02p4q7r9",
        "name": "Staff Platform Engineer",
        "slug": "staff-platform-engineer",
        "userId": "usr_demo_01",
        "isPublic": False,
        "isLocked": True,
        "visibility": "private",
        "locked": True,
        "tags": ["kubernetes", "go"],
        "createdAt": "2026-10-02T11:00:00Z",
        "updatedAt": "2026-12-01T18:45:00Z",
    },
    {
        "id": "res_03t6v8w1",
        "name": "AI Systems Architect",
        "slug": "ai-systems-architect",
        "userId": "usr_demo_01",
        "isPublic": True,
        "isLocked": False,
        "visibility": "public",
        "locked": False,
        "tags": ["llm", "fastapi"],
        "createdAt": "2026-09-18T08:20:00Z",
        "updatedAt": "2026-11-28T10:12:00Z",
    },
]

COVER_LETTERS: list[dict[str, Any]] = [
    {
        "id": "cl_01a2b3c4",
        "name": "Stripe - Staff Backend",
        "slug": "stripe-staff-backend",
        "userId": "usr_demo_01",
        "content": "Dear Hiring Team, I am excited to apply for...",
        "tags": ["fintech"],
        "isLocked": False,
        "createdAt": "2026-11-20T10:00:00Z",
        "updatedAt": "2026-12-04T16:10:00Z",
    },
    {
        "id": "cl_05d6e7f8",
        "name": "Anthropic - Developer Platform",
        "slug": "anthropic-developer-platform",
        "userId": "usr_demo_01",
        "content": "Dear Engineering Team, building reliable SDKs...",
        "tags": ["ai"],
        "isLocked": False,
        "createdAt": "2026-11-25T13:30:00Z",
        "updatedAt": "2026-12-05T09:05:00Z",
    },
]

APPLICATIONS: list[dict[str, Any]] = [
    {
        "id": "app_01x9y8z7",
        "userId": "usr_demo_01",
        "company": "Stripe",
        "position": "Staff Backend Engineer",
        "stage": "Interviewing",
        "tags": ["remote"],
        "date": "2026-11-22T00:00:00Z",
        "summary": "Technical architecture round scheduled.",
        "url": "https://stripe.com/jobs",
        "createdAt": "2026-11-22T09:00:00Z",
        "updatedAt": "2026-12-04T15:00:00Z",
    },
    {
        "id": "app_02m3n4p5",
        "userId": "usr_demo_01",
        "company": "Cloudflare",
        "position": "Systems Engineer",
        "stage": "Offered",
        "tags": ["rust", "edge"],
        "date": "2026-11-15T00:00:00Z",
        "summary": "Final offer received.",
        "url": "https://cloudflare.com/careers",
        "createdAt": "2026-11-15T12:00:00Z",
        "updatedAt": "2026-12-03T17:30:00Z",
    },
    {
        "id": "app_03k6l7j8",
        "userId": "usr_demo_01",
        "company": "Vercel",
        "position": "SDK & DX Engineer",
        "stage": "Applied",
        "tags": ["python", "ts"],
        "date": "2026-12-01T00:00:00Z",
        "summary": "Submitted tailored CV and cover letter.",
        "url": "https://vercel.com/careers",
        "createdAt": "2026-12-01T14:20:00Z",
        "updatedAt": "2026-12-01T14:20:00Z",
    },
]

ROUTES: dict[str, Any] = {
    "/api/health": {
        "service": "reactive-resume",
        "version": "6.1.1",
        "status": "healthy",
        "timestamp": "2026-12-06T17:40:00Z",
        "uptime": "14d 6h 42m",
        "database": {"status": "up", "latencyMs": 3.2},
        "storage": {"status": "up", "latencyMs": 8.7},
        "redis": {"status": "up", "latencyMs": 1.1},
    },
    "/api/openapi/resumes": RESUMES,
    "/api/openapi/resumes/res_01j8k9m2": RESUMES[0],
    "/api/openapi/cover-letters": COVER_LETTERS,
    "/api/openapi/documents/counts": {
        "resumes": {"active": 3, "trashed": 1},
        "coverLetters": {"active": 2, "trashed": 0},
    },
    "/api/openapi/applications": APPLICATIONS,
}


class DemoHandler(BaseHTTPRequestHandler):
    """Serve static Reactive Resume v6.1.1 mock responses."""

    def log_message(self, format: str, *args: Any) -> None:
        """Suppress HTTP access logs during terminal recording."""

    def do_GET(self) -> None:
        """Handle GET requests for demo endpoints."""
        path = self.path.split("?", 1)[0]
        if path == "/api/openapi/resumes/res_01j8k9m2/exports/pdf":
            pdf = b"%PDF-1.4\n% Reactive Resume Demo Export\n%%EOF\n"
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Length", str(len(pdf)))
            self.end_headers()
            self.wfile.write(pdf)
            return

        payload = ROUTES.get(path)
        if payload is None:
            self.send_response(404)
            self.end_headers()
            return

        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    """Run the local mock HTTP server."""
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 18765
    server = HTTPServer(("127.0.0.1", port), DemoHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
