# Contributing

[简体中文](CONTRIBUTING.zh-CN.md) · [Home](README.md)

Contributions are welcome for code, documentation, drawing methods, examples, palettes, host support, tests, and feedback. A scoped fix can go straight to a pull request. For a new dependency, host, core workflow change, change to agent roles or isolation, or a new default behavior, first agree on scope in a relevant issue before writing the full change.

## Pick a contribution route

| Topic | Template |
| --- | --- |
| Reproducible error | [Bug](.github/ISSUE_TEMPLATE/bug.md) |
| New capability | [Feature](.github/ISSUE_TEMPLATE/feature.md) |
| The output renders but reads poorly | [Figure quality](.github/ISSUE_TEMPLATE/figure-quality.md) |
| Platform, dependency or host behavior | [Compatibility](.github/ISSUE_TEMPLATE/compatibility.md) |
| An original example or a suggested teaching topic | [Gallery](.github/ISSUE_TEMPLATE/gallery.md) |
| Incorrect, missing or inconsistent instructions | [Documentation](.github/ISSUE_TEMPLATE/documentation.md) |

Use public or synthetic inputs and remove private research, credentials, personal information, and machine-specific paths from attachments or logs. A minimal reproduction or a description of the reader problem is enough to start discussion. See [security reporting](SECURITY.md) if public reproduction would expose sensitive details. Follow the [code of conduct](CODE_OF_CONDUCT.md).

## Prepare a pull request

Explain the affected reader or workflow, the change, and how you verified it. Update both English and Simplified Chinese user or contribution pages when their content changes. Keep internal execution guidance in English and preserve the bilingual Skill triggers. Retain applicable attribution and license terms. See [the pull request template](.github/pull_request_template.md) and [case contribution guide](docs/contribute-cases.md).

Combine the checks that apply to your change. Smaller changes can use focused checks. Record the commands, observations, and any untested platforms or scenarios.

| Level | Verification |
| --- | --- |
| L1 · Documentation | Check instructions against actual behavior, paired pages and terms, and relative links and anchors. |
| L2 · Tools and tests | Run relevant tests and representative success, failure and scope checks. Run `python -B -m unittest discover -s tests` from the full source when the change affects shared tooling. |
| L3 · Figures and palettes | Check case identity, provenance and redistribution rights. Open the full image and target-size preview when applicable. Verify the editable source and corresponding renders required for [public gallery submissions](docs/contribute-cases.md#public-gallery-submissions). Check semantic distinctions and contrast for palette changes. |
| L4 · Drawing methods | Compare the before and after approach on a representative authorized example. Identify what the reader can trace and any regressions or limits. Add the figure checks of L3 when outputs change. |
| L5 · Core workflow or host | Exercise affected tasks and roles, failure and recovery paths, context boundaries, and scope of permissions. Check both Windows hosts for shared behavior, and record any host limitations. Add L2 for affected code and L4 if expression methods change. |

Maintainers record outstanding validation and integrate contributions after review and authorization. Public changes are reconciled with ongoing development from the last shared version before another release is prepared. Preserve the contribution and surface overlapping changes for a maintainer decision. Use public examples for this work. Any use of private research requires separate permission.

## Build an installation preview

From the full source root, run `python -B scripts/build_release.py --source . --version 0.1.0 --output ../editable-scientific-diagrams-preview.zip`. The output is a new single-root ZIP, marked as a preview by default. Its installation files and original gallery come from this source tree.

## Repository and local validation

The public source and feedback entry is [Heinzt305/editable-scientific-diagrams](https://github.com/Heinzt305/editable-scientific-diagrams). Source code, Issues and pull requests are open; a published Release is not required to contribute. Feedback uses public Issues with minimal sanitized reproductions. The four workflow definitions remain in the source, but repository Actions are disabled and no Actions status check is required. Before review, run `python -B -m unittest discover -s tests`, then `python -B scripts/validate_public.py skill`, `gallery`, and `package` locally as applicable. An automatic check does not replace human review and authorized merge.
