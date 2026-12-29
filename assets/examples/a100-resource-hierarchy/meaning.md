# Scientific basis for the A100 resource hierarchy

## Scope

The illustration uses an NVIDIA A100 40 GB based on GA100. It shows selected hardware resources at package, die, SM, and partition scope. Multi-Instance GPU mode is outside the case.

## Supported relationships

- The 40 GB of HBM2 is on the package outside the GA100 die. The 40 MB on-chip L2 has two physical partitions and serves the SMs through the on-chip interconnect. The overview uses a symbolic row to show multiple SMs.
- Each SM has four equivalent processing partitions. They share the L1 instruction cache and a single 192 KB backing for the L1 data/texture cache and software-managed shared memory. Texture units are shown at SM scope outside the partition frames. The illustration leaves their connections unspecified.
- Each processing partition contains its own L0 instruction cache, warp scheduler, dispatch unit and register file with 16,384 32-bit registers. The local resource types depicted are FP32, INT32, FP64, Tensor Core, LD/ST and SFU. The figure uses a mark per type and names the matching marks in the representative Partition 0.
- The logical global-memory hierarchy includes the L1 data-cache side, L2 and HBM2. Software-managed shared memory is a separate resource with combined physical backing at SM scope. Geometry conveys scope and equivalence. It leaves physical placement, exact wiring, and workload behavior unspecified.

## Sources

- [NVIDIA A100 Tensor Core GPU Architecture, Figures 6–7 and Table 4](https://www.nvidia.com/content/dam/en-zz/Solutions/Data-Center/nvidia-ampere-architecture-whitepaper.pdf#page=22)
- [NVIDIA Ampere Tuning Guide](https://docs.nvidia.com/cuda/ampere-tuning-guide/index.html)
