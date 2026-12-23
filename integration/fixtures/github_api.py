"""Offline API doubles for the real trusted publisher entry points.

Only the API, clock-order faults and optionally the external renderer and
source snapshots are substituted. Blood supplies inputs and judges the
complete read/write trace, including calls that raised.
"""
from contextlib import ExitStack, chdir, redirect_stdout
from copy import deepcopy
from http.client import IncompleteRead
import io
import json
import os
import sys
from unittest.mock import patch

import native
import native_viewer
import preview
import publish
from projection_api import definitions


def approval(data):
    return native.approval(data["number"], data["base"], data["head"], data["html"].encode())


def review(data, root):
    with chdir(root), patch.dict(os.environ), redirect_stdout(io.StringIO()) as grant:
        os.environ.pop("GITHUB_ACTIONS", None)
        native.review(data["number"], data["base"], data["head"], root / "review")
        return dict(grant=grant.getvalue().strip(), html=(root / "review/report.html").read_text())


def publish_once(data, root):
    trace, comments, artifacts = [], data["comments"], data["artifacts"]
    state, opts = data["get"], data["options"]
    fault = opts.get("fault")
    state["/issues/6/comments?per_page=100&page=1"] = comments

    def api(method, path, payload=None):
        trace.append(dict(method=method, path=path, data=deepcopy(payload)))
        if method == "GET":
            if not path.startswith("/pulls/6/artifacts?"):
                return deepcopy(state[path])
            index = int(path.rsplit("=", 1)[1]) - 1
            rows = artifacts
            if "commit_oid=current" in path:
                live = state["/pulls/6"]["head"]["sha"]
                rows = [a for a in artifacts if a.get("commit_oid") in (None, live)]
                if fault == "readback":
                    rows = [dict(a, commit_oid=None) for a in rows]
            return deepcopy(rows[index:index + 1])
        if method == "PUT":
            if fault == "denied":
                raise PermissionError()
            if fault == "interrupted":
                raise IncompleteRead(b"")
            if fault == "advance-on-put":
                state["/pulls/6"]["head"]["sha"] = opts["new"]
            item = dict(payload, name=path.rsplit("/", 1)[1], creator=data["bot"],
                        number=3 + len(artifacts), id=987 + len(artifacts))
            item.update(opts.get("response", {}))
            artifacts[:] = [a for a in artifacts if a["name"] != item["name"]]
            artifacts.append(item)
            return deepcopy(item)
        if method == "POST" and fault == "lost-comment":
            raise IncompleteRead(b"")
        if method == "PATCH" and fault == "deny-link" and "Open interactive report" in payload["body"]:
            raise PermissionError()
        item = dict(user=data["bot"], id=42, body=payload["body"])
        if method == "POST":
            comments.append(item)
            if fault == "advance-on-post":
                state["/git/ref/heads/main"]["object"]["sha"] = opts["new"]
        elif method == "PATCH":
            old, = [row for row in comments if row["id"] == 42]
            old.update(item)
        else:
            raise KeyError(method)

    event = root / "event.json"
    event.write_text(json.dumps(data["event"]), encoding="utf-8")
    clean = {k: os.environ[k] for k in ("PATH", "ICHOR_NATIVE_BIN", "TMPDIR") if k in os.environ}
    env = {**clean, **data["env"], "GITHUB_EVENT_PATH": str(event), native.REVIEW: data["grant"]}
    result = dict(trace=trace, artifacts=artifacts, comments=comments, error="", renders=0)
    with ExitStack() as stack, chdir(root), patch.dict(os.environ, env, clear=True), \
            patch.object(publish, "client", return_value=api) as client, patch.object(sys, "argv", ["native.py", "publish"]), \
            patch("socket.create_connection", side_effect=AssertionError("offline fixture")), \
            redirect_stdout(io.StringIO()):
        render = None
        if not opts.get("real"):
            graph = data["graph"]
            compare = stack.enter_context(patch.object(preview, "compare"))
            compare.return_value = (data["base"], data["head"], definitions(graph["left"]),
                                    definitions(graph["right"]), graph["groups"])
            if fault == "compare":
                compare.side_effect = ValueError(opts["message"])
            render = stack.enter_context(patch.object(native_viewer, "render", return_value=data["html"].encode()))
            if fault == "renderer":
                render.side_effect = FileNotFoundError()
        try:
            native.main()
        except (publish.Skip, PermissionError, IncompleteRead) as exc:
            result["error"] = type(exc).__name__
        result["repositories"] = [call.args[0] for call in client.call_args_list]
        if render is not None:
            result["renders"] = render.call_count
    return result
