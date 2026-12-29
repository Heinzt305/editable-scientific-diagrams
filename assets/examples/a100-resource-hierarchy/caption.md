# Resource hierarchy in the NVIDIA A100 40 GB

The A100 carries 40 GB of HBM2 on the package outside the GA100 die. Its 40 MB L2 cache has two physical partitions and serves the streaming multiprocessors (SMs) through the on-chip interconnect.

The enlarged SM shows four equivalent partitions. They share the L1 instruction cache and a combined 192 KB of storage for the L1 data/texture cache and software-managed shared memory. The L1 data cache, L2 and HBM2 form the global-memory hierarchy shown here. Software-managed shared memory is separate from that hierarchy.

The figure numbers the partitions from 0 to 3. Partition 0 is wider to show the names of resources repeated in P1–P3. Each partition has an L0 instruction cache, a warp scheduler, a dispatch unit and a register file (RF) of 16,384 32-bit registers. Below the register file, each symbol identifies a resource type. FP32, INT32 and FP64 occupy the top row, followed by Tensor Core, then load/store (LD/ST) and special function units (SFU). Texture units (Tex) appear at SM scope.

## Figure text

- **GPU** — 40 GB HBM2 · A100 (GA100 die) · 40 MB L2 Cache · SM
- **SM** — L1 Instruction Cache · Partition 0 · P1 · P2 · P3 · 192KB L1 Data Cache / Shared Memory · Tex
- **Partition** — L0 Instruction Cache · Warp Scheduler · Dispatch Unit · Register File · FP32 · INT32 · FP64 · Tensor Core · LD/ST · SFU
- **Abbreviated labels** — L0 · RF

## Sources

[NVIDIA A100 Tensor Core GPU Architecture, Figures 6–7 and Table 4](https://www.nvidia.com/content/dam/en-zz/Solutions/Data-Center/nvidia-ampere-architecture-whitepaper.pdf#page=22) · [NVIDIA Ampere Tuning Guide](https://docs.nvidia.com/cuda/ampere-tuning-guide/index.html) · [Scientific brief](meaning.md)

## Production notes

[Figure F4](figure.drawio) uses editable objects and Arial. Its [SVG](figure.svg) is 85 mm wide and the [PNG](figure.png) is 1004 × 1308 pixels at 300 dpi. The [321 × 418 px preview](target-size-preview.png) approximates the intended single-column reading width.

The approved [D4 raster](draft-v04.png) guided native reconstruction. The image tool received only a [blank layout guide](layout-reference.png) and the [recorded prompt](draft-prompt.txt). The generation model and seed were undisclosed. F4 was exported from its native source using draw.io Desktop 32.6.10. All local units use square corners. The revised palette applies only to this figure.
