# Environment audit

Read on 25 December 2026. Nothing was installed, moved, deleted or reconfigured in this phase.

| Item | Value |
|---|---|
| System | Windows 11 Pro 10.0.26200 |
| CPU, memory | Intel i7-10850H, 6 cores; 32 GB |
| Graphics | NVIDIA Quadro P620, Intel UHD. Not suitable for training or large local models |
| Free disk | C: 2.94 GB, D: 2.05 GB |
| Tools | Python 3.12, uv, Node 24, git |
| Running database services | MongoDB, two SQL Server instances. They belong to other projects and were not touched |
| Not installed | PostgreSQL, Docker, Java, Redis |

## Correction: virtualization

We said earlier that virtualization was off and needed a BIOS change. That was wrong. Windows reports a running hypervisor, and virtualization-based security is active, which requires hardware virtualization to be on. Windows shows "firmware virtualization: false" in this situation because the hypervisor already holds the feature.

What is off is two optional Windows features: Virtual Machine Platform and Windows Subsystem for Linux. Turning them on needs administrator rights and a restart, and Docker would then need several GB of disk. **We have changed neither.** They are the owner's decision and are not needed for the first slice.

## Options for PostgreSQL

| Option | Disk here | Needs from the owner |
|---|---|---|
| Managed PostgreSQL with PostGIS and pgvector | Almost none | An account; check of free tier, region and terms |
| Native PostgreSQL for Windows | Under 1 GB, to be measured. pgvector on Windows usually has to be compiled | Approval to install |
| Docker | Several GB | Windows features, restart, disk space |

Managed PostgreSQL fits the directive and this disk best. The choice belongs in Phase C.
