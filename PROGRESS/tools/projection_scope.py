"""Account for every registry row without turning registration into disclosure."""

SOUND_OWNER = "docs/architecture/tooling/sound-design/checks.md"
PENDING = {
    "SOUND-001": "M4", "SOUND-002": "M6", "SOUND-003": "M5",
    "SOUND-004": "M5", "SOUND-005": "M6", "SOUND-006": "M7",
}


def reviewed_scope(rows, *, sound_present):
    """The six planned checks land together. No other exception is implicit."""
    public, pending = [], []
    for row in rows:
        owner = row.get("contract_source")
        ids = row["contract_ids"]
        if (owner == SOUND_OWNER or row["group"] == "CAP-SOUND" or row["id"].startswith("CAP-SOUND-")
                or any(key.startswith("SOUND-") for key in ids)):
            pending.append((row["id"], row["group"], row["kind"], owner,
                            tuple(ids), row["primary_milestone"]))
        else:
            public.extend((key, row["contract_source"]) for key in ids)
    expected = [(f"CAP-{key}", "CAP-SOUND", "contracted", SOUND_OWNER, (key,), milestone)
                for key, milestone in PENDING.items()] if sound_present else []
    if sorted(pending) != sorted(expected):
        raise ValueError("unreviewed sound registry mapping")
    return public
