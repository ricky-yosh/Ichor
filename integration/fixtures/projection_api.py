"""Expose the repository's extractor and report models to an external caller."""
from contextlib import chdir
import os
import subprocess
from unittest.mock import patch

import extract
import native
import native_viewer as renderer
import preview
import projection_scope
import summary
import viewer


def definitions(rows):
    # parse_definitions returns lists of (path, definition) pairs.
    return {k: list(map(tuple, entries)) for k, entries in rows.items()}


def model(data):
    return viewer.expected(data["merge"], data["head"], definitions(data["left"]),
                           definitions(data["right"]), data["groups"])


def call(operation, data, root):
    if operation in ("grant", "review", "publish"):
        import github_api
        if operation == "grant":
            return github_api.approval(data)
        if operation == "review":
            return github_api.review(data, root)
        return github_api.publish_once(data, root)
    if operation == "constants":
        return dict(producer=native.publish.WORKFLOW, writer=native.publish.PUBLISHER,
                    renderer=renderer.BINARY, version=renderer.VERSION, marker=native.publish.MARKER)
    if operation == "browser":
        import offline_browser
        return offline_browser.call(root, data)
    if operation == "extract":
        return extract.extract(data)
    if operation == "scope":
        return projection_scope.reviewed_scope(data["rows"], sound_present=data["present"])
    if operation == "policy":
        return dict(pending=projection_scope.PENDING, sound=projection_scope.SOUND_OWNER,
                    owners=sorted(viewer.OWNERS), families=sorted(preview.FAMILIES))
    if operation == "validate":
        return preview.validate(data)
    if operation == "summary":
        return summary.summarize(data)
    if operation == "model":
        return model(data)
    if operation == "snapshot":
        with chdir(root):
            return preview.snapshot(data)
    if operation == "compare":
        with chdir(root), patch.dict(os.environ, GITHUB_TOKEN="synthetic"), \
                patch.object(subprocess, "check_output", wraps=subprocess.check_output) as run:
            result = preview.compare(data["base"], data["head"])
            return dict(groups=result[-1], keys=[list(c.kwargs["env"]) for c in run.call_args_list])
    if operation == "comparison":
        with chdir(root):
            return renderer.comparison(data["base"], data["head"])
    if operation == "multiple":
        with patch.object(preview, "git", return_value=data["stdout"].encode()):
            return renderer.comparison(data["base"], data["head"])
    if operation == "snapshots":
        trees = [definitions(data[k]) for k in ("left", "right")]
        with patch.object(preview, "git", return_value=data["merge"].encode()), \
                patch.object(preview, "snapshot", side_effect=trees):
            return renderer.comparison(data["merge"], data["head"])
    if operation == "binary":
        with patch.dict(os.environ, ICHOR_NATIVE_BIN=__file__), patch.object(subprocess, "run") as run:
            try:
                renderer.render(data)
            except ValueError as error:
                return dict(calls=run.call_count, raised=type(error).__name__)
            return dict(calls=run.call_count)
    if operation == "render":
        html = renderer.render(data)
        (root / "report.html").write_bytes(html)
        return renderer.VERSION
    if operation == "verify":
        return renderer.verify((root / "report.html").read_bytes(), data)
    if operation == "canonical":
        return viewer.canonical(data).decode("utf-8")
    if operation == "approval":
        return native.approval(data["number"], data["base"], data["head"], (root / "report.html").read_bytes())
    raise KeyError(operation)
