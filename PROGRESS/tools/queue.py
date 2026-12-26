"""Generate the implementation queue from the checked progress inventory."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import subprocess
import sys

from contract_definitions import parse_definitions


ROOT = Path(__file__).resolve().parents[2]
PROGRESS = ROOT / "PROGRESS"


def read(path):
    return path.read_text(encoding="utf-8")


def references(text, known):
    """Expand owner shorthand such as CONTENT-001–004/006 and QUAL-01/04."""
    result = set()
    for prefix, suffix in re.findall(r"\b((?:E2E|[A-Z]+)(?:-[A-Z]+)*-)(\d+(?:[–/]\d+)*)\b", text):
        for part in suffix.split("/"):
            first, last = part.split("–") if "–" in part else (part, part)
            if len(first) != len(last) or int(first) > int(last) or int(last) - int(first) >= len(known):
                raise ValueError(f"invalid range {prefix}{part}")
            for n in range(int(first), int(last) + 1):
                key = prefix + str(n).zfill(len(first))
                if key not in known:
                    raise ValueError(f"unknown reference {key}")
                result.add(key)
    return result


def joined(items):
    return ", ".join(items) or "—"


def source(row):
    return f"[{row['id']}](../{row['source']})"


def journeys(owners, stages):
    games = "../docs/architecture/game-development-workflows.md"
    tooling = "../docs/architecture/tooling/"
    controls = tooling + "agent-contract-map.md"
    authoring = tooling + "authoring/"
    workspace_cases = (tooling + "workspace-witnesses.md", tooling + "personal-layouts.md",
                       tooling + "canvas-contract-map.md#job-results", tooling + "draft-recovery.md")
    routes = [
        ("Verification tools", "milestones.md#cross-stage-checks", "M1 discovery, reduction and replay → M2 model and execution → M3 qualify the real two-client path → M5 engine replay → M6 visual and client checks → M7 package exclusions → M8 outstanding witnesses"),
        ("game-2d-room-v1", games, "M4 pinned assets → M5 seeded rooms and progression → M6 capture where required → M7 package and install → M8 E2E-PROD-001 with the collected key"),
        ("game-3d-arena-v1", games, "M4 prefab and collision → M5 ramp and two shots → M6 poses and camera → M7 install → M8 E2E-PROD-001 with the durable unlocked route"),
        ("game-shared-authoring-v1", games, "M3 two authenticated clients → M4 build and reimport race → M6 editor parity"),
        ("Scene edit pilot", "../docs/architecture/tooling/scene-edit-verification.md", "M2 ECS-MUT-002 and ECS-OBS-001 → M3 SES-TYPE-002, SES-CONFLICT-005, SES-ATOMIC-019, AG-EDIT-001 and revision case of AG-EDIT-005 through real CLI and RPC"),
        ("Jobs and diagnostics", controls, "M3 AG-JOB-001/002 and SUPPORT-001/002 → M4 import and build → M6 capture and clipboard → M7 repeat AG-DEBUG-001, SES-DEBUG-011 and SUPPORT-001/002 on the packaged app and backend"),
        ("Paused door and failed Step", controls, "M3 SES-DEBUG-015 → M5 VER-RUN-002 and native recovery → M6 SES-CONVERGE-012, RENDER-SNAP-002 and E2E-RUN-006 → M7 adapter cost"),
        ("History and live edits", "../docs/architecture/tooling/canvas-contract-map.md", "M3 SES-UNDO-009 and SES-REDO-010 → M6 GUI-UX-002, GUI-EVENT-010, E2E-UI-003 and GUI-LAYOUT-014"),
        ("Personal workspaces and native windows", "../docs/architecture/tooling/workspace-witnesses.md", "M3 SES-CONFLICT-005, SES-RETRY-006 and SES-REDACT-022 → M6 GUI-LAYOUT-001–014, GUI-FOUND-001, GUI-CMD-001, GUI-UX-002/005/006/008, GUI-EVENT-006/008–011 and E2E-UI-004 → M7 repeat device checks on the candidate"),
        ("Named layouts and explicit sharing", "../docs/architecture/tooling/personal-layouts.md#compare-two-profiles", "M3 SES-REDACT-022 → M6 GUI-LAYOUT-007/009/010/012 with two profiles → M7 inspect export and import on device"),
        ("Follow and job results", "../docs/architecture/tooling/canvas-contract-map.md#job-results-without-interruption", "M3 AG-JOB-001/002 → M6 SES-CONVERGE-012, GUI-EVENT-010/011 and GUI-UX-008 with Follow off first → M7 repeat with native input"),
        ("Private draft recovery", "../docs/architecture/tooling/draft-recovery.md#kill-and-reopen", "M3 SES-RETRY-006, SES-REDACT-022 and SUPPORT-002 → M6 GUI-LAYOUT-009/011–013, GUI-EVENT-006/008, GUI-UX-002 and MESH-WORKSPACE-001 → M7 repeat per host and check package exclusion"),
        ("Native storage and editor", "../docs/decisions-made/native-storage-and-ui.md", "M3 SES-ATOMIC-019 and SES-RETRY-006 → M6 E2E-UI-001 typed paths, GUI-UX-005/007, GUI-LAYOUT-008 and SUPPORT-002 on device → M7 QUAL-09 package boundaries"),
        ("Pose and event handoffs", "../docs/architecture/simulation/integration-workflow.md", "M5 E2E-RUN-002/004 with offline intent → M6 RENDER-SNAP-002 and separate device evidence where applicable"),
        ("Point & Tell", "creator-workflows.md#point--tell", "M3 AG-EDIT-006 → M5 VER-REPLAY-001/005 → M6 GUI-UX-009"),
        ("Playable previews", "creator-workflows.md#playable-previews", "M3–M4 pin plans → M5 VER-RUN-004 and SES-PREVIEW-024 → M6 GUI-UX-010"),
        ("Music authoring", "creator-workflows.md#music-authoring", "M4 E2E-ASSET-003 → M5 E2E-RUN-007 → M6 GUI-UX-011 and SOUND-005 → M7 EXPORT-001–005 for cold package and notices"),
        ("Editable sources", games + "#authoring-journeys", "M3 AUTHOR-001 concurrent edits → M4 AUTHOR-002 save and publish → M5 E2E-RUN-005 explicit adoption → M6 GUI-FOUND-001 across workspaces → M7 EXPORT-001–005 and QUAL-09 cold launch"),
        ("Terrain sculpting · 11", authoring + "terrain.md#test-terrain-seam-v1", "M4 TERRAIN-001 stroke across four tiles → M5 TERRAIN-002 traversal → M6 TERRAIN-003 brush and surface comparison → M7 packaged collision"),
        ("Interactive mesh editing · 18", authoring + "mesh.md#mesh-rowboat-v1", "M4 MESH-001 edit the rail → M5 MESH-002 inspect both boats → M6 MESH-WORKSPACE-001 (S05) suspend and resume before MESH-003 → M7 packaged geometry"),
        ("Sprite editing · 19", authoring + "sprite.md#sprite-shore-crab-v1", "M4 SPRITE-001 cel and sheet round trip → M5 SPRITE-002 timed frames → M6 SPRITE-003 pixel comparison → M7 packaged playback"),
        ("Texture painting · 20", authoring + "texture.md#acceptance-checks", "M4 TEXTURE-001 paint and reopen across a seam → M5 TEXTURE-002 material sampling → M6 TEXTURE-003 model and UV views → M7 packed channels"),
        ("Cinematic sequencing · 29", authoring + "cinematics.md#dawn-arrival", "M4 CINEMA-001 roll a cut → M5 CINEMA-002 replay poses and audio → M6 CINEMA-003 scrub and compare cuts → M7 installed sequence"),
        ("Authoring devices", "creator-workflows.md#evidence-gates", "M0 name fixtures → M4–M5 interrupted cook and matched control → M7 QUAL-05–07 for each claimed authoring target → M8 record exclusions"),
        ("Sound design", "sound-design.md", "M4 SOUND-001 → M5 SOUND-003/004 → M6 SOUND-002/005 → M7 SOUND-006 where included"),
        ("Player inventory", "../docs/architecture/presentation/ui.md", "M5 SVC-INPUT-001 and SVC-UI-001 → M6 rendered controls → M7 device checks"),
        ("Code and content", "../docs/architecture/runtime/code-workflow.md", "M4 E2E-CODE-001/002 → M5 SVC-SCRIPT-001 → M6 E2E-UI-001"),
        ("Package and recovery", "../docs/architecture/delivery/release-trace.md", "M4 E2E-CODE-005 and early export → M7 QUAL-09 with AG-DEBUG-001 and SES-DEBUG-011 for packaged backends → M8 E2E-PROD-001"),
        ("Workspace presets", "presets.md", "M3 SES-PREVIEW-023 → M4 SES-PREVIEW-020 → M5 gameplay replay → M6 switches and GUI-UX-008 → M7 Final and package → M8 restore"),
    ]
    fixtures = re.findall(r"^\| (game-[^ ]+) \|", read(PROGRESS / games), re.M)
    if Counter(fixtures) != Counter(name for name, link, _ in routes if link == games):
        raise ValueError("game fixture routing differs from the workflow table")
    for name, link, steps in routes:
        if not (PROGRESS / link.split("#")[0]).is_file() or set(re.findall(r"\bM\d+\b", steps)) - stages.keys():
            raise ValueError(f"invalid workflow route {name}")
        references(steps, owners)
        if link.startswith(("creator-workflows.md#", authoring, games + "#", *workspace_cases)):
            for step in steps.split(" → "):
                stage = step.split(" ", 1)[0]
                for key in references(step, owners):
                    if owners[key]["primary_milestone"] not in stage.split("–"):
                        raise ValueError(f"{name} assigns {key} to the wrong stage {stage}")
        yield f"| [{name}]({link}) | {steps} |"


def queue(registry, gates):
    rows = registry["capabilities"]
    owners = {row["contract_ids"][0]: row for row in rows if row["kind"] == "contracted"}
    gaps = {row["id"]: row for row in rows if row["kind"] == "uncontracted"}
    if any(row["gap_type"] not in ("scope-review", "profile-evidence") for row in gaps.values()):
        raise ValueError("unknown candidate type")
    stages = {row["id"]: row for row in gates["milestones"]}
    names = re.findall(r"^\| (M\d+) \| ([^|]+) \|", read(PROGRESS / "milestones.md"), re.M)
    if Counter(k for k, _ in names) != Counter(stages.keys()):
        raise ValueError("milestone table differs from gate registry")
    decisions = [d for section in ("accepted_decisions", "decisions", "parallel_decisions")
                 for d in gates[section]]
    if {d["id"] for d in decisions} != {ref for stage in stages.values() for ref in stage["decision_refs"]}:
        raise ValueError("unrouted decision")
    reuse = defaultdict(set)
    for edge in gates["integration_relations"]:
        for key in edge["consumes"]:
            consumer = edge["consumer"]
            if consumer == key or key in reuse[consumer]:
                raise ValueError(f"invalid reuse {consumer} → {key}")
            reuse[consumer].add(key)
    definitions = parse_definitions((path, read(ROOT / path))
                                    for path in {row["contract_source"] for row in owners.values()})
    known = set(owners) | {probe["id"] for probe in gates["blood"]}
    digest = next(line for line in read(PROGRESS / "matrix.md").splitlines()
                  if line.startswith("Contract definition digest"))
    lines = [
        "# Implementation queue", "",
        "Generated by `python3 PROGRESS/tools/queue.py`. Use `--check` for a read-only comparison.",
        "Choose a workflow or stage. Use **Coverage** on the contract row to open its exact "
        "[matrix](matrix.md) entry, including separate backend, CLI and GUI references. "
        "Record runs by ID in [work.md](work.md) with [evidence](evidence.md) for the build, profile and fixture.",
        "For UI work compare [current editor paths](../docs/design/audit/README.md) with the linked [reference scope](matrix.md#design-references).",
        "The [accepted directions](decisions.md#approved-decisions) define the product. "
        "The proposed acceptance checks below record no approvals or test results.", "", digest, "",
        f"[{len(owners)} checks](matrix.md) · [{len(registry['groups'])} groups](capabilities.json) · "
        f"[{len(gaps)} uncontracted candidates](#uncontracted-candidates) · "
        f"[{len(gates['subsystem_dependencies']['relations'])} subsystem interfaces](../{gates['subsystem_dependencies']['source']})", "",
        "## Evidence order", "",
        "The [gate registry](gates.json) orders [milestone exits](milestones.md#dependency-dag). "
        "Implementation and independent probes can overlap. M6 consumes the applicable M5 simulation evidence. "
        "Choose required, optional and excluded fixtures per profile in a manifest.", "",
        "| Stage | Work | Requires | Conditional | Probes | Claim-specific probes | Qualification refs | Checks |",
        "| --- | --- | --- | --- | --- | --- | --- | ---: |",
    ]
    for mid, name in sorted(names):
        gate = stages[mid]
        conditional = gate["conditional_requires"]
        deps = gate["requires"] + [item["id"] for item in conditional]
        probes = gate["required_probes"] + gate["claim_specific_probes"]
        if (len(deps) != len(set(deps)) or len(probes) != len(set(probes))
                or any(not item["when"].strip() for item in conditional)):
            raise ValueError(f"ambiguous prerequisites for {mid}")
        when = joined(f"{item['id']} when {item['when']}" for item in conditional)
        lines.append(f"| [{mid}](#{mid.lower()}) | {name} | {joined(gate['requires'])} | {when} | "
                     f"{joined(gate['required_probes'])} | {joined(gate['claim_specific_probes'])} | "
                     f"{joined(gate['qualification_refs'])} | {len(gate['candidate_contracts'])} |")
    lines.extend(["", "### Blood and target qualification", "",
                  "| Gate | Claim | Requires | Claim-specific probes | Registry status |",
                  "| --- | --- | --- | --- | --- |"])
    ladder = read(ROOT / gates["qualification"][0]["source"])
    claims = dict(re.findall(r"^\| (Q\d+) ([^|]+) \|", ladder, re.M))
    for gate in gates["blood"] + gates["qualification"]:
        deps = gate["requires"] + gate.get("required_probes", [])
        claim = gate.get("claim") or claims[gate["id"]]
        lines.append(f"| {source(gate)} | {claim} | {joined(deps)} | "
                     f"{joined(gate.get('claim_specific_probes', []))} | {gate['status']} |")
    lines.extend(["", "## Cross-stage journeys", "",
                  "These curated summaries trace selected [cross-stage checks](milestones.md#cross-stage-checks). "
                  "The linked plans define the observations. The generator checks ID references and game fixture names. "
                  "Use the [handoff tests](../integration/queue_tests.blood) to compare key handoffs with their sources.", "",
                  "Keep headless, editor, offline and device evidence separate. "
                  "At M7 distinguish authoring targets from game packages. "
                  "The [release trace](../docs/architecture/delivery/release-trace.md) separates installation from M8 recovery.", "",
                  "| Fixture or workflow | Selected handoffs |", "| --- | --- |", *journeys(owners, stages), "",
                  "Use the [design traces](../docs/architecture/decision-queue.md#end-to-end-acceptance-fixtures) "
                  "for the animated door, crowded room, animated environment and extension failure. "
                  "Measure [agent benchmarks](../docs/architecture/tooling/agent-ux.md#benchmark-fixture-workflows) at M7.", "",
                  "## Contracted work", "",
                  "Each [registry](capabilities.json) leaf appears at its primary assessment. "
                  "Reuse comes from the gate registry. Other references come from the owner assertion. "
                  "Both can point to later stages without changing the prerequisite graph. "
                  "See the [decision guide](decisions.md) for the scope of each review."])
    for mid in sorted(stages):
        gate = stages[mid]
        lines.extend(["", f"### {mid}", ""])
        for status in dict.fromkeys(d["status"] for d in decisions):
            refs = [source(d) for d in decisions if d["id"] in gate["decision_refs"] and d["status"] == status]
            if refs:
                lines.append(f"- {status} · {joined(refs)}")
        for artifact in gate["required_approval_artifacts"]:
            lines.append(f"- Required artifact · {artifact}")
        if gate["candidate_contracts"]:
            lines.extend(["", "| Group | Leaf | Owner | Registry reuse | Other references | Coverage |",
                          "| --- | --- | --- | --- | --- | --- |"])
        for key in gate["candidate_contracts"]:
            row = owners[key]
            refs = references(definitions[key][0][1], known) - {key} - reuse[key]
            lines.append(f"| {row['group']} | {row['id']} | [{key}](../{row['contract_source']}) | "
                         f"{joined(sorted(reuse[key]))} | {joined(sorted(refs))} | [matrix](matrix.md#{key.lower()}) |")
    lines.extend(["", "## Uncontracted candidates", "",
                  "The [scope review](scope-review.md) proposes comparisons. Stages are indicative. "
                  "These rows have no acceptance IDs and add no prerequisites.", ""])
    scope, profile = read(PROGRESS / "scope-review.md").split("## Missing profile evidence")
    for kind, title, section in (("scope-review", "Scope questions", scope),
                                 ("profile-evidence", "Profile evidence gaps", profile)):
        keys = re.findall(r"^\| (GAP-[^ ]+) \|", section, re.M)
        if Counter(keys) != Counter(key for key, row in gaps.items() if row["gap_type"] == kind):
            raise ValueError(f"{kind} differs from scope review")
        lines.extend([f"### {title} ({len(keys)})", "",
                      "| Candidate | Group | Stage | Design source | Coverage |", "| --- | --- | --- | --- | --- |"])
        for key in keys:
            row = gaps[key]
            lines.append(f"| {key} | {row['group']} | {row['primary_milestone']} | [{row['name']}](../{row['scope_source']}) | "
                         f"[matrix](matrix.md#{key.lower()}) |")
        lines.append("")
    lines.extend(["### Cross-stage comparisons", "",
                  "Follow each checklist for stage-specific observations. The same owner may appear in several comparisons.", "",
                  "| Checklist | Stages | Related gaps |", "| --- | --- | --- |"])
    leaves = {row["id"] for row in rows}
    for stem in ("destruction", "hair-motion", "character-shading", "atmosphere", "geometry", "streaming", "surfaces", "presets"):
        body = read(PROGRESS / f"{stem}.md")
        links = set(re.findall(r"`((?:GAP|CAP)-[A-Z0-9-]+)`", body))
        if links - leaves:
            raise ValueError(f"unknown leaf in {stem} {sorted(links - leaves)}")
        labels = re.findall(r"^(?:\| |- \[ \] \*\*)(M\d+(?:–M\d+)?)", body, re.M)
        if {stage for label in labels for stage in label.split("–")} - stages.keys() or not labels:
            raise ValueError(f"invalid stage in {stem}")
        lines.append(f"| [{body.splitlines()[0][2:]}]({stem}.md) | {joined(labels)} | {joined(sorted(links & gaps.keys()))} |")
    for label, path, mids, key in (
            ("Dense previews", "engine-protocol/transforms/retest.md", "M3, M5, M6, M7", "GAP-SESSION-PREVIEW"),
            ("Character Control", "physics/locomotion/checks.md", "M5, M6, M7", "GAP-PHYS-LOCOMOTION"),
            ("Particles", "rendering-simulation/particles.md", "M3–M4, M5, M6, M7", "GAP-RENDER-PARTICLES")):
        if key not in gaps or not (ROOT / "docs/research" / path).is_file():
            raise ValueError(f"invalid comparison {key}")
        lines.append(f"| [{label}](../docs/research/{path}) | {mids} | {key} |")
    lines.extend(["", "Compare the proposed [native 2D](../docs/architecture/presentation/presets/native-2d.md) "
                  "and [3D](../docs/architecture/presentation/presets/matrix.md) settings under the same gameplay rules."])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    # Reuse the canonical owner, gate DAG and subsystem validation without rewriting the matrix.
    subprocess.run([sys.executable, str(PROGRESS / "tools/render.py"), "--check"], check=True)
    result = queue(json.loads(read(PROGRESS / "capabilities.json")), json.loads(read(PROGRESS / "gates.json")))
    target = PROGRESS / "queue.md"
    if args.check:
        if not target.exists() or read(target) != result:
            raise SystemExit("queue drift. Run python3 PROGRESS/tools/queue.py")
    else:
        target.write_text(result, encoding="utf-8")
