# GPU terminology for figure labels

**Use when:** naming or reviewing NVIDIA/CUDA resources and participants. This is a small naming reference, not a hardware template or an additional scientific input. Other vendors' terminology and the task's documented aliases take precedence in their own contexts.

## Names and distinctions

| Preferred label / accepted alias | Meaning and category | Drawing boundary |
|---|---|---|
| GPU | Device / processor | Do not replace it with an invented generic unit name. |
| SM; Streaming Multiprocessor | Hardware execution resource | Use only when the depicted unit is established as an SM; a thread block is not an SM. |
| L1; L1 cache | Cache level | Preserve the level and any essential instruction/data qualifier. |
| L2; L2 cache | Cache level | Keep the resource name; express sharing through supported structure. |
| RF; Register File | Register storage resource | Register uses at different stages do not create new physical files. |
| SMEM; shared memory | Programmer-managed memory role | Do not equate its access scope with arbitrary GPU-wide sharing. |
| DRAM | Memory technology/resource | Not an exact synonym for the CUDA global-memory address space. |
| Global memory; GMem when defined | Logical memory space | Preserve the source's distinction from physical backing storage. |
| Thread | Software execution participant | Not a CUDA core or a memory cell. |
| Warp | NVIDIA thread execution group | Not a physical compute/storage block or a fixed allocation; its placement must not imply a hardware data stage. |
| Warp scheduler | Hardware instruction-scheduling resource | Distinct from a warp. Do not add one or replace a warp label with this name without target evidence and relevance. |
| Thread block; TB / CTA when defined | Software thread group | Do not substitute a tile or hardware container for it. |
| SIMT | Single-instruction, multiple-thread execution model | The standalone term names a model, not a dedicated decoder. Distinguish it from a source's defined hardware term “SIMT cores”. |
| CUDA cores; source-defined SIMT cores | General-purpose execution hardware at the source's abstraction | For confirmed NVIDIA hardware, prefer CUDA cores and explain a source-defined SIMT cores alias in the caption when useful; explicit task naming prevails. Keep hardware distinct from the SIMT model and threads/warps. |
| Tensor Core | Hardware matrix-compute resource | Preserve vendor naming; counts and warp-to-unit mappings require target evidence. |
| Tile | Data region / representation | Not a hardware unit or a thread block; keep essential matrix identity. |

These distinctions are grounded in the [CUDA programming model](https://docs.nvidia.com/cuda/cuda-programming-guide/01-introduction/programming-model.html), [SIMT and hardware multithreading](https://docs.nvidia.com/cuda/cuda-programming-guide/03-advanced/advanced-kernel-programming.html#hardware-implementation), and the [NVIDIA A100 whitepaper](https://images.nvidia.com/aem-dam/en-zz/Solutions/data-center/nvidia-ampere-architecture-whitepaper.pdf), especially Figure 7. Consulted 2026-09-26. Architecture-specific capacities, integration and counts are deliberately excluded.

An example of a source-defined hardware alias is “SIMT cores” for CUDA cores in [Flash-LLM, §2.2](https://arxiv.org/pdf/2309.10285). This naming evidence does not supply a scoped task with a missing executor or authorize retrieval beyond its authorized inputs.

## Apply names without adding facts

- Keep the established noun as the label. A phrase explaining its role, sharing or residency usually belongs in structure or supporting text; it is not a replacement name.
- Choose whether a term belongs in the view before choosing its visual role. The presence of warp/thread facts in meaning neither requires nor excludes an overlay. For software participation in a hardware main view, [view admission](architecture-topology.md#choose-which-facts-belong-in-this-view) applies; naming alone does not load the architecture branch. Programming-model and scheduling views have different priorities. Admitted software participants never become operand-transfer components.
- Keep a general resource's identity and workload-specific residency or format semantically clear using [label roles](annotation-policy.md#resource-names-and-resident-contents). Retain source-established functional qualifiers; do not rename general memory after one tensor's current representation.
- Do not “repair” a software block by renaming it CUDA core, Tensor Core or warp scheduler. Recheck the evidence, scientific relation and path meaning first; these entities are not aliases.
- Treat input descriptions such as execution scope, processing region or local context as semantic descriptions unless the source defines them as named components. Do not capitalize them into apparent standard hardware terms. A supported grouping may remain untitled when its membership is clear; do not hide a consequential unknown identity with generic wording.
- Use the standard name when the identity is established. For a consequential gap, check authorized evidence or ask the user; in a scoped task, report it through the controller to the user or task caller.
- Keep documented algorithm/ISA/code identifiers when those exact identifiers matter. Otherwise use the established mathematical symbol or a short reader-facing name, respecting the task's formula/font rules. Do not leak an internal variable spelling into the figure merely because it appeared in meaning prose.
- This reference may clarify an already supplied term, but does not authorize inserting its full architecture or a familiar numerical constant into a task. Preserve the task's unknowns and source-specific aliases.
