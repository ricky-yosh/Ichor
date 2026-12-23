# Local integration ledger

The integration branch is `dev`, based on public `ricky-yosh/Ichor` main
`14c5001e6906ddb6a730acb915635737e9535afc`. Nothing has been pushed.
The [queue](queue.md) joins the registry to the gate graph and journey
handoffs. [Owner checks](matrix.md) remain planned until their complete
scope has reviewed implementation and evidence. A partial test below
does not close an ID. Keep the 62 scope and six profile candidates separate.

## Integration and verification

- `286e785` pinned Blood 0.0.19. Local fast-forward from
  `codex/toolchain` retained the worker commit unchanged. The installed
  macOS arm64 archive receipt matched [setup](../docs/research/blood-setup.md).
  Tagged source `2d107f137191b2c89b36998034017627a48fbf34` differs from
  the installed skill only in the manual install version. With that checkout
  outside Ichor, `bash skills/blood/check-examples` passed 49 tests in
  16 examples. These are upstream tool checks.
- `04333bf` added the command envelope for SES-TYPE-002. After independent
  review, duplicate detection sorts decoded keys. From that checkout,
  `blood test --engine native` and `blood test --engine vm` each passed
  two tests, with no skips or refusals. `blood check` and `blood lint`
  passed. This exercises parsing and response correlation only.

## Active branches and dependencies

Each name below is a local `codex/` branch. Workers use separate worktrees.
Before integration, require independent Luna review, reruns and checked
personal author and committer identities. Preserve commit ancestry on dev.

| Work | Branches | Integration dependencies |
| --- | --- | --- |
| Inventory and qualification | ledger, probes | Registry, gate definitions, tagged compiler |
| Runtime and world | ecs, schedule, live, physics | Identity, clock and safe-point checks |
| Session and tools | scene, ipc, cli, catalog, support, jobs | RPC, local grants, durable publication |
| Scene pilot | model | Two CLI clients, one authority, retained stream and witnessed development failure |
| Build, assets, distribution | gamecode, content, export | Pinned compiler, product generation, jobs |
| Game execution | input, animation, audio, render, playback | Fixed ticks, scene and versioned content |
| Creator workflows | point, preview, ui | Authoritative edits, isolated playback, authorized views |

## Open qualification

macOS arm64 is a development host. No shipping profile, performance
budget or release approval has been granted. LLDB breakpoint binding
does not establish live debugging. macOS denied process attachment.
Hosted CI awaits an authorized push. Real displays, device audio, other
targets, fault coverage and full journey evidence require separate checks.
