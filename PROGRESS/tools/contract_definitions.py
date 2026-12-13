"""Canonical architecture contract extraction shared by the matrix and PR reports."""
import collections
import re


INDEXES = {"docs/architecture/contract-audit.md", "docs/architecture/audit-verdict.md",
           "docs/architecture/decision-queue.md", "docs/architecture/tooling/agent-contract-map.md",
           "docs/architecture/tooling/canvas-contract-map.md", "docs/architecture/end-to-end-audit.md"}
PATTERN = re.compile(r"(?:\|\s*|-\s+)`?((?:E2E|[A-Z]+)(?:-[A-Z]+)*-\d+)\b")


def parse_definitions(documents):
    """Read (repository-relative path, text) pairs in canonical path order."""
    definitions = collections.defaultdict(list)
    for relative, source in sorted(documents):
        if relative in INDEXES:
            continue
        source_lines = source.splitlines()
        for index, line in enumerate(source_lines):
            match = PATTERN.match(line)
            if relative == "docs/architecture/service-contracts.md" and not match:
                match = re.match(r"^\|[^|]+\|\s*`(SVC-[A-Z]+-\d+)`:", line)
            if match and not match[1].startswith("B-"):
                # Bullet definitions may span indented paragraphs. Table rows
                # are single-line definitions in the canonical Markdown format.
                definition = [line]
                if line.startswith("-"):
                    end = index + 1
                    while end < len(source_lines):
                        continuation = source_lines[end]
                        if continuation.startswith(("  ", "\t")):
                            definition.append(continuation)
                        elif not continuation.strip():
                            # A blank line belongs to the item only if followed
                            # by another indented continuation.
                            next_content = end + 1
                            while next_content < len(source_lines) and not source_lines[next_content].strip():
                                next_content += 1
                            if next_content == len(source_lines) or not source_lines[next_content].startswith(("  ", "\t")):
                                break
                            definition.extend(source_lines[end:next_content])
                            end = next_content
                            continue
                        else:
                            break
                        end += 1
                definitions[match[1]].append((relative, "\n".join(definition)))
    return definitions
