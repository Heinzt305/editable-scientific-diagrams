# Editable Scientific Diagrams

[简体中文](README.zh-CN.md)

Create, redesign, review, and maintain editable scientific diagrams for papers and technical reports in **Codex** or **Antigravity** on Windows. Start with a reader question and your own scientific description, reference figure, paper excerpt, sketch, or draw.io source. Full drawing proceeds from a layout-guided draft to your approval, then to editable draw.io construction and source-matched SVG and PNG export.

1. [Set up on Windows](docs/install.md) or go directly to the [Codex guide](docs/codex.md) or [Antigravity guide](docs/antigravity.md).
2. In a new conversation, ask the host to use `editable-scientific-diagrams`. For example, “Draw how one calibration unit serves two channels. Explain which components are shared. Use English labels and show me the draft before building the draw.io file.”
3. [Find an example request](docs/requests.md), [set preferences](docs/configuration.md), or [browse the eight built-in cases](docs/gallery.md). For errors or a paused run, see [troubleshooting](docs/troubleshooting.md) and [upgrade and recovery](docs/upgrade.md).

The default workflow uses a controller and separate production and science agents as needed. Explicit single-agent use is available when the task permits it. For new or restructured figures, work pauses before drafting if the authorized gallery has no relevant viewable example. You can authorize a [local gallery](docs/external-gallery.md) with a suitable case.

**Distribution and version** — Source code is available. The Releases page below records published ordinary stable versions and their installation assets. v0.1.0 uses the ordinary stable Release format, not a prerelease, and is early development. Methods, configuration, cases and collaboration may change; verify scientific accuracy and visual meaning before research use.

Project addresses: [source and Issues](https://github.com/Heinzt305/editable-scientific-diagrams) · [Releases](https://github.com/Heinzt305/editable-scientific-diagrams/releases). Source code, Issues and pull requests are open. Clone the repository or download a source archive from its Code menu. For a Release installation, select a version that is actually published with its matching installation attachments. See [installation](docs/install.md).

## Selected final figures

### Closed-loop calibration

[![Calibration flowchart with one branch for adjustment and remeasurement and a second branch for acceptance and stopping](assets/examples/closed-loop-feedback/figure.png)](assets/examples/closed-loop-feedback/figure.png)

If the absolute deviation exceeds the tolerance, adjust the setup and measure again. At or below the tolerance, accept the result and stop. [Worked example and editable source](assets/examples/closed-loop-feedback/case.md)

### Section correspondence

[![Two vertical cuts share one viewing direction. A–A shows a round void while B–B shows a solid section](assets/examples/section-correspondence/figure.png)](assets/examples/section-correspondence/figure.png)

Each section aligns with its cutting trace. Only A–A intersects the spherical cavity. [Worked example and editable source](assets/examples/section-correspondence/case.md)

### A100 resource hierarchy

[![A100 overview with external HBM2 and an expanded SM containing shared cache bands and four partitions](assets/examples/a100-resource-hierarchy/figure.png)](assets/examples/a100-resource-hierarchy/figure.png)

An expanded SM shows resources shared across the SM and local resources repeated in its four partitions. [Worked example and editable source](assets/examples/a100-resource-hierarchy/case.md)

### Lung barrier chip

[![A marked region of the chip is enlarged to show two cell layers on opposite faces of a porous membrane between two channels](assets/examples/lung-barrier-chip/figure.png)](assets/examples/lung-barrier-chip/figure.png)

The enlargement follows the same region from the chip to the two membrane faces and adjacent channels. [Worked example and editable source](assets/examples/lung-barrier-chip/case.md)

## Development and license

The Skill entry is [SKILL.md](SKILL.md). See the [changelog](CHANGELOG.md) and [draft release notes](RELEASE-NOTES.md). The full source includes `CONTRIBUTING.md` and regression tests. To run the tests from the source root with Python and Pillow, use `python -B -m unittest discover -s tests`.

The Skill and original starter cases use the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE.md) for upstream methods, palette sources, and attribution.
