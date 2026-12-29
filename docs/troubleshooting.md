# Troubleshooting

[简体中文](troubleshooting.zh-CN.md) · [Home](../README.md)

| Symptom | Check and recover |
| --- | --- |
| Skill is absent or a different copy loads | Check that the folder named `editable-scientific-diagrams` directly contains `SKILL.md` and is in a host-recognized location. Ask the host to load that file in a new conversation. [Installation](install.md) |
| A dependency is missing or a tool changed | Review the current host and environment records. The first check inspects local dependencies comprehensively. A normal start reuses the valid records. Refresh the affected component after a tool change, and confirm host permission and execution in the live session. |
| Python is unavailable | Use a host-side check for image viewing, planning, or review as applicable. Bundled Python scripts and tasks that need them wait until Python is available. |
| An outside-sandbox export or TeX command fails | Confirm the standalone command, writable output paths and host authorization. Distinguish on-disk detection from live execution. Retain the current source and inspect task-local export logs. [Draw.io execution](../references/drawio-execution.md#failure-and-verification) |
| Case index, revision or image fails | Check that the right gallery is authorized. Verify the exact index and record links, revision, case IDs, and image. If no relevant case can be viewed, drafting stops pending an authorized suitable case. [External gallery](external-gallery.md) |
| The role or chosen model cannot be verified | Check the live host interface and role/model requirement. If the task permits single-agent mode, you can explicitly choose it and receive staged self-checks. [Single-agent limits](../references/single-agent.md) |
| Draft approval or a prior session is unresolved | Reopen the saved plan, approval, and latest source with its matching preview. Resolve which version was approved and what remains before continuing. [Recovery](upgrade.md) |

Run the environment helper from an authorized task workspace. Example for Codex, with Antigravity selected by changing `--host codex` to `--host antigravity`:

```powershell
$skill = '.agents/skills/editable-scientific-diagrams'
python -B "$skill/scripts/check_environment.py" --host codex --workspace .
python -B "$skill/scripts/check_environment.py" --host codex --workspace . --check drawio
python -B "$skill/scripts/check_environment.py" --host codex --workspace . --refresh
```

Use the first command for normal startup and the second after changing draw.io. Use a full refresh when needed. Device facts and host capability records are separate. `detected` identifies an executable or font on disk, `available` a local library, and `verified` an actually tested capability. Missing, blocked, and unknown checks have distinct meanings. The helper does local inspection. The host verifies and authorizes actual rendering, image generation, and role dispatch. [Cache storage and status details](../references/environment-and-workspace.md)
