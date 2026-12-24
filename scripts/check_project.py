"""Validate packaged imports, Terraform route contracts, and local Markdown links."""

import importlib
import re
from pathlib import Path
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src"
TERRAFORM = ROOT / "terraform"


def check_imports_and_routes() -> None:
    with (
        patch(
            "boto3.client",
            side_effect=AssertionError("AWS client created during import"),
        ),
        patch(
            "boto3.resource",
            side_effect=AssertionError("AWS resource created during import"),
        ),
    ):
        for path in sorted(SOURCE.rglob("*.py")):
            parts = path.relative_to(SOURCE).with_suffix("").parts
            if parts[-1] != "__init__":
                importlib.import_module(".".join(parts))

        routes = set()
        for path in TERRAFORM.glob("modules/lambda/*/*/main.tf"):
            text = path.read_text()
            module = re.search(
                r'handler\s*=\s*"(handlers\.[\w.]+)\.\$\{local.handler_path\}\.lambda_handler"',
                text,
            )
            if module is None:
                raise ValueError(
                    f"Unrecognized handler declaration in {path.relative_to(ROOT)}"
                )
            handler = importlib.import_module(f"{module[1]}.{path.parent.name}")
            if not callable(handler.lambda_handler):
                raise ValueError(f"Missing Lambda entry point in {handler.__name__}")

            route = re.search(r'route_key\s*=\s*"([^"]+)"', text)[1]
            security = re.search(r'authorization_type\s*=\s*"([^"]+)"', text)[1]
            if route in routes:
                raise ValueError(f"Duplicate route {route}")
            routes.add(route)
            public = route.startswith("POST /auth/")
            if security != ("NONE" if public else "JWT"):
                raise ValueError(f"Incorrect authorization type for {route}")
            if not public and not re.search(
                r"authorizer_id\s*=\s*var.authorizer_id", text
            ):
                raise ValueError(f"Missing authorizer for {route}")

    print(f"Checked application imports and {len(routes)} Lambda routes")


def markdown_lines(path: Path):
    fence = ""
    for number, line in enumerate(path.read_text().splitlines(), start=1):
        delimiter = re.match(r"^\s*(`{3,}|~{3,})", line)
        if delimiter:
            marker = delimiter[1][0]
            if not fence:
                fence = marker
            elif fence == marker:
                fence = ""
        elif not fence:
            yield number, line


def anchors(path: Path) -> set[str]:
    headings = set()
    for _, line in markdown_lines(path):
        heading = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
        if heading:
            slug = re.sub(r"[^\w -]", "", heading[1].lower()).replace(" ", "-")
            candidate = slug
            count = 1
            while candidate in headings:
                candidate = f"{slug}-{count}"
                count += 1
            headings.add(candidate)
        headings.update(re.findall(r'<a (?:id|name)="([^"]+)"', line))
    return headings


def check_markdown_links() -> None:
    paths = [
        *ROOT.glob("*.md"),
        *ROOT.glob("docs/**/*.md"),
        *ROOT.glob("docs-internal/**/*.md"),
    ]
    problems = []
    for path in paths:
        for number, line in markdown_lines(path):
            line = re.sub(r"`[^`]*`", "", line)
            for target in re.findall(r"\]\(([^)\s]+)\)", line):
                link = urlsplit(target.strip("<>"))
                if link.scheme or link.netloc:
                    continue
                destination = path.parent / unquote(link.path) if link.path else path
                exists = destination.exists()
                if exists and link.fragment and destination.suffix == ".md":
                    exists = unquote(link.fragment) in anchors(destination)
                if not exists:
                    problems.append(f"{path.relative_to(ROOT)}:{number}: {target}")
    if problems:
        raise SystemExit("Broken local Markdown links:\n" + "\n".join(problems))
    print(f"Checked local Markdown links in {len(paths)} files")


if __name__ == "__main__":
    check_imports_and_routes()
    check_markdown_links()
