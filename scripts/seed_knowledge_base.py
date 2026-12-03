import re
from pathlib import Path

from app.clients.db import AssistantDB

# Matches exactly "# ", "## " or "### " headings. Headings inside article bodies
# are #### or deeper, so they stay part of the content.
HEADING_RE = re.compile(r"^(#{1,3}) (.+?)\s*$")
SOURCE_PREFIX = "Source: "


def parse(path: Path) -> list[tuple[str, str, str, str, str]]:
    """Split a section file into (section, subsection, title, content, link) rows."""
    entries = []
    section = subsection = title = link = ""
    content: list[str] = []

    def flush() -> None:
        if title:
            entries.append((section, subsection, title, "\n".join(content).strip(), link))

    for line in path.read_text(encoding="utf-8").splitlines():
        heading = HEADING_RE.match(line)
        if heading:
            level, text = len(heading.group(1)), heading.group(2)
            flush()
            title, link, content = "", "", []
            if level == 1:
                section, subsection = text, ""
            elif level == 2:
                subsection = text
            else:
                title = text
            continue

        if not title:
            # Text under a # or ## heading (e.g. the section's Source line) is skipped.
            continue

        # The first Source line under a title is that article's link.
        if not link and not "".join(content).strip() and line.startswith(SOURCE_PREFIX):
            link = line.removeprefix(SOURCE_PREFIX).strip()
            continue

        content.append(line)

    flush()
    return entries


with AssistantDB().connect() as conn:
    for path in sorted(Path("knowledge_base").glob("*.md")):
        rows = parse(path)
        for section, subsection, title, content, link in rows:
            conn.execute(
                """
                insert into knowledge_base 
                (section, subsection, title, content, link) 
                values (%s, %s, %s, %s, %s)
                on conflict (section, subsection, title) do update
                  set content = excluded.content, updated_at = now()
                """,
                (section, subsection, title, content, link),
            )
        print(f"{path.stem}: {len(rows)} entries")