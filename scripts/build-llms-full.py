#!/usr/bin/env python3
"""Build llms-full.txt from the Markdown documentation.

Run from the repository root:

    python3 scripts/build-llms-full.py
"""

from pathlib import Path
import re
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://taigi100.github.io/OpenID_Docs"

PAGES = [
    ("index.md", "index.html"),
    ("docs/getting_started.md", "docs/getting_started.html"),
    ("docs/general_concepts.md", "docs/general_concepts.html"),
    ("docs/choose_flow.md", "docs/choose_flow.html"),
    ("docs/providers/providers.md", "docs/providers/providers.html"),
    ("docs/providers/google.md", "docs/providers/google.html"),
    ("docs/providers/facebook.md", "docs/providers/facebook.html"),
    ("docs/providers/twitch.md", "docs/providers/twitch.html"),
    ("docs/providers/keycloak.md", "docs/providers/keycloak.html"),
    ("docs/providers/entra-id.md", "docs/providers/entra-id.html"),
    ("docs/providers/okta.md", "docs/providers/okta.html"),
    ("docs/providers/custom-oidc.md", "docs/providers/custom-oidc.html"),
    ("docs/login_flows/login_flows.md", "docs/login_flows/login_flows.html"),
    ("docs/login_flows/external_browser.md", "docs/login_flows/external_browser.html"),
    ("docs/login_flows/embedded_browser.md", "docs/login_flows/embedded_browser.html"),
    ("docs/enterprise_sso.md", "docs/enterprise_sso.html"),
    ("docs/third_party_apis.md", "docs/third_party_apis.html"),
    ("docs/token_lifecycle.md", "docs/token_lifecycle.html"),
    ("docs/security.md", "docs/security.html"),
    ("docs/common_issues.md", "docs/common_issues.html"),
    ("docs/api_reference.md", "docs/api_reference.html"),
    ("docs/api/blueprint.md", "docs/api/blueprint.html"),
    ("docs/api/cpp.md", "docs/api/cpp.html"),
    ("docs/plugin_architecture.md", "docs/plugin_architecture.html"),
    ("docs/agent_integration.md", "docs/agent_integration.html"),
    ("docs/evaluation.md", "docs/evaluation.html"),
    ("docs/CHANGELOG.md", "docs/CHANGELOG.html"),
]


def split_front_matter(text: str):
    if text.startswith("---"):
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.S)
        if match:
            return match.group(1), text[match.end():]
    return "", text


def normalize_links(body: str, page_url: str) -> str:
    """Make internal links absolute so the consolidated file works from any location."""
    base = f"{BASE_URL}/{page_url}"

    def replace(match):
        target = match.group(1)
        if target.startswith(("http://", "https://", "mailto:", "#")):
            return match.group(0)
        # Leave images and code-like targets alone.
        if target.startswith("data:") or target.startswith("{{"):
            return match.group(0)
        return f"]({urljoin(base, target)})"

    body = re.sub(r"\]\(([^)\s]+)\)", replace, body)
    body = re.sub(r"^\{: \.warning \}\s*$", "**Warning:**", body, flags=re.M)
    body = re.sub(r"^\{: \.note \}\s*$", "**Note:**", body, flags=re.M)
    body = re.sub(r"\{: \.btn[^}]*\}", "", body)
    return body


def get_title(front_matter: str, body: str) -> str:
    for line in front_matter.splitlines():
        if line.startswith("title:"):
            return line.split(":", 1)[1].strip().strip("'\"")
    for line in body.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return "Untitled"


def main():
    parts = [
        "# OAuth++ consolidated documentation",
        "",
        "> OAuth++ is an extensible OAuth 2.0 and OpenID Connect authentication plugin for Unreal Engine.",
        "> This file consolidates the public documentation for humans and AI coding agents.",
        "> It does not replace testing or the provider's own documentation.",
        "",
        f"Fab: https://www.fab.com/listings/ededcd3b-001b-4cf1-b23e-1aecd42d3842",
        f"Documentation: {BASE_URL}/",
        "Contact: contact@taigi100.com | Discord: taigi100",
        "",
        "The plugin is client-side. It does not provide PKCE, refresh tokens, logout/revocation,",
        "ID-token validation, discovery, device-code login, SAML/WS-Federation, SCIM provisioning,",
        "secure token storage or a backend.",
        "A client secret shipped in a game is not confidential. Verify provider and platform",
        "compatibility before production. Configurations labeled untested are not official support.",
        "",
        "---",
        "",
    ]

    for rel, url in PAGES:
        path = ROOT / rel
        if not path.exists():
            raise SystemExit(f"Missing documentation page: {rel}")
        front_matter, body = split_front_matter(path.read_text(encoding="utf-8-sig"))
        title = get_title(front_matter, body)
        body = body.replace("\r\n", "\n").strip()
        body = normalize_links(body, url)
        parts.append(f"<!-- Source: {BASE_URL}/{url} -->")
        parts.append("")
        # The body already starts with a level-1 heading for most pages.
        if not body.startswith("# "):
            parts.append(f"# {title}")
            parts.append("")
        parts.append(body)
        parts.append("")
        parts.append("---")
        parts.append("")

    # Include the agent skill as a final, clearly delimited section.
    skill_path = ROOT / "SKILL.md"
    if skill_path.exists():
        front_matter, body = split_front_matter(skill_path.read_text(encoding="utf-8-sig"))
        parts.append(f"<!-- Source: {BASE_URL}/SKILL.md -->")
        parts.append("")
        parts.append("# Agent skill: oauth-plus-plus-unreal")
        parts.append("")
        parts.append(normalize_links(body.replace("\r\n", "\n").strip(), "SKILL.md"))
        parts.append("")

    output = "\n".join(parts).rstrip() + "\n"
    (ROOT / "llms-full.txt").write_text(output, encoding="utf-8")
    print(f"Wrote llms-full.txt ({len(output)} bytes, {output.count(chr(10))} lines)")


if __name__ == "__main__":
    main()
