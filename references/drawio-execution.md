# Portable draw.io Desktop export

Read this for Desktop rendering/export. The bundled [exporter](../scripts/export_drawio.py) requires Python 3.8+ (standard library only) and an existing runnable draw.io Desktop. It does not install software, fonts or display services. For explicitly required Times New Roman LaTeX labels, use the conditional [math helper](latex-math.md) before native placement. Browser/integration exports use their supported interface; Desktop flags do not apply to them.

## Required host execution route

Before each agent-initiated draw.io Desktop launch, verify both the host authorization for the command and its execution mode. Use host settings or dispatch evidence that establishes this invocation will run outside the agent's terminal sandbox. If the host provides no terminal sandbox in the current environment, verify that condition and use a host-authorized execution route. Keep the host's sandbox configuration intact. This applies from the first launch, including probes, previews, re-exports and retries.

Scope the authorization to the export command and its task-local source, output and runtime paths, and invoke the authorized export as a standalone command rather than chaining it with unrelated preparation or post-processing steps. If authorization or the execution mode cannot be established, stop before launch, report the export as blocked and preserve the editable source and any existing artifacts. Keep other agent work under its usual permissions and keep Electron's own sandbox enabled. Source inspection, XML editing and structural checks use their normal permissions.

## Invocation

Use the available interpreter: python, python3, or its discovered path. The script can remain inside the Skill or be copied into the permitted task directory; it has no repository dependencies. Quote paths containing spaces.

```text
python -B <skill-directory>/scripts/export_drawio.py --source figure.drawio --output exports/figure.png --width 1200
python -B <skill-directory>/scripts/export_drawio.py --source figure.drawio --output exports/figure.svg
```

1200 is an example, not a publication default. Omit width for native size or derive pixels from requested physical width/density. At the first complete source/render handoff, reconcile SVG physical width/proportional height, unchanged viewBox, PNG pixel width/DPI and target preview. The exporter does not set PNG DPI, SVG publication units or preview size; apply task-specific metadata with available tools while retaining graphical content and embedded native data. Normalize supporting paths when relocating artifacts, without a separate graphical revision.

| Option | Behavior |
|---|---|
| --executable | Executable path/PATH name, executable Linux AppImage, or macOS .app directory. Otherwise checks DRAWIO_EXECUTABLE, PATH and conventional Windows/macOS locations. No whole-disk search or app launch to query version. |
| --format png or svg | Inferred from output extension when omitted. SVG includes diagram data; keep the separate native source. |
| --width | Positive PNG width in pixels; omitted means native size. |
| --timeout | Finite positive seconds, default 45. Change deliberately for a known slow export, not in an automatic retry loop. |
| --runtime-dir | Parent for unique per-export runtime directories; default .drawio-runtime beside output. |
| --workspace | Optional resolved boundary for source/output/runtime paths, including symlink resolution. This is a path check, not an OS sandbox. |
| --gpu safe or default | safe uses software/in-process GPU flags; default omits them for installations where they are unsuitable. No automatic fallback or extra attempts are implied. |

Source and output may be in different directories, subject to task access boundaries. No drive, folder name, font or physical size is built in. Existing destinations are refused; use a new name for revisions. Pass the actual executable, not a batch launcher.

## Runtime and platform handling

Each invocation has its own working directory, profile, temporary storage and logs. Paths are passed as an argument list without shell interpolation. Unicode and spaces are preserved in filesystem operations; terminal encoding can still affect their display. Inherited ELECTRON_RUN_AS_NODE is removed from the child's environment so an Electron parent does not accidentally launch the application as Node.

Windows redirects child APPDATA/LOCALAPPDATA and temporary paths. It applies an inherited process-local error-dialog mode for launch, restores it afterward, and hides the console. Timeout targets only the launched PID and process tree with taskkill, never processes selected by application name.

Linux/macOS redirect child HOME, XDG configuration/cache/data/state and temporary paths. Existing display environment is retained; an existing default Xauthority file is passed explicitly when necessary after HOME redirection. The export starts in a new process session; timeout terminates that process group. These settings do not change the shell or persistent user configuration. They are runtime containment, not a security sandbox or a guarantee that an application cannot access other paths.

Desktop draw.io requires a compatible display environment. A headless Linux host may need an already available virtual display launched by the host's supported mechanism. This script does not provision one. Root/container sandbox constraints, missing fonts, permissions or unsupported versions require diagnosis. Do not add --no-sandbox, delete user profiles, modify the installed application or disable host protections to force an export.

After [authorizing and verifying the required route](#required-host-execution-route), use the first export to check that it works before starting parallel or batch exports. A small local probe can establish this if no production source is ready. Keep host-specific details and the basis for verifying the execution mode in the [task's tooling record](agent-runtime.md#task-tooling-and-environment-records) (and local cache via [environment and workspace](environment-and-workspace.md)). Retain actual authorization, command and outcome with the current task execution record.

When export is in scope, verify that the recorded executable still exists. If the path is unavailable, use permitted read-only discovery of existing application registrations and standard locations (for example the Windows uninstall registration and its executable icon path). Verify the discovered executable and supply it explicitly to the exporter. If an active worker assignment's path fails, report it to the controller so an existing executable path can be verified and handed off while preserving task inputs and round counts. Record a successful route after an actual export. Keep discovery within existing host permissions, registered applications and standard paths.

## Failure and verification

If Windows Electron logs `install_dir_access.cc` and `Sandboxed processes cannot read`, stop exports sharing that launch route. Report the startup read-check failure and use actual permission evidence to identify any specific ACL cause. For `0x80000003` with no explanatory stderr, report the exit code and leave the cause unclassified.

If an authorized launch fails, inspect the retained diagnostics and verify the actual execution route. Take one recovery attempt when the diagnostics point to a recoverable condition and the [required route](#required-host-execution-route) is authorized for the new attempt. For a launch or permission-route recovery, keep the same source, executable and export options with a fresh runtime directory. Resume the remaining exports only after validating its output. If recovery is unavailable or fails, keep the editable source and diagnostics and report the obstacle. Keep installation ACLs, application settings and sandbox protections intact.

The render is staged in the unique runtime directory. Successful exit and a nonempty file are required. SVG XML/root or PNG header/chunks/checksums/dimensions are checked before copying into an exclusively created destination. These checks do not replace full pixel decoding, scientific checks or actual viewing of the full and intended-size images. Check the source's identifiers and relationships too.

stdout.log, stderr.log, result.json, profile and staged render are retained. JSON records the command/outcome, not the inherited environment. No automatic retry or cleanup occurs. Use diagnostics after failure; a leftover file is not proof of success. If process-tree cleanup fails, report it rather than claiming termination. Detached processes outside the launched tree/group are not guaranteed to be controlled. A copy failure may leave a partial destination: only a completed result is publishable.

The profile disables spell checking and update checks. The default flags are --disable-acceleration and --in-process-gpu. Together with local runtime paths, these measures reduced the previously observed Windows application-error incidents; they do not establish the original fault's cause or guarantee every version/environment works.

## Bundled regression tests and scope

Run the bundled exporter regression tests from the Skill directory:

```text
python -B -m unittest discover -s tests -p "test_export_drawio.py"
```

The tests use isolated temporary directories and mocked process launches—they do **not** launch draw.io Desktop. They cover path validation, overwrite refusal, workspace boundaries, child environment isolation, macOS bundle resolution, failure diagnostics (including Electron startup read-denial vs unclassified breakpoint exit), PNG/SVG output structure validation, and simulated process-tree cleanup. Windows-only cleanup tests are skipped on non-Windows hosts.

Real Desktop rendering still requires live verification of the host execution route, executable version, display environment, and visual inspection of exported pixels on the target machine.
