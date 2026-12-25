# Scientific Skills (SciAgent-Skills)

This project uses [SciAgent-Skills by jaechang-hits](https://github.com/Bio-LiHe/SciAgent-Skills/tree/55c1bd3e863d11bf5a853d24bcdda10c88e6eddf) from a GitHub fork. The pinned registry contains 212 skills, including 10 with project-level Codex entries. See [setup and verification](docs/sciagent-native-skills.md) if the registry is missing.

## How to use

1. **Discover skills**: Read `.sciagent-skills/registry.yaml`. Each entry has a `description` field — match it to the current task.
2. **Load a skill**: Read the file at the entry's `path`, prefixed with `.sciagent-skills/`. For example, the path for `scanpy-scrna-seq` is `.sciagent-skills/skills/genomics-bioinformatics/single-cell/scanpy-scrna-seq/SKILL.md`.
3. **Follow the skill**: The SKILL.md contains runnable code examples, key parameters, troubleshooting, and best practices. Use them to guide your implementation.

## Skill types

- **Pipeline** — linear input-to-output workflow (e.g., DESeq2 differential expression)
- **Toolkit** — collection of independent modules (e.g., RDKit cheminformatics)
- **Database** — API wrapper for external data sources (e.g., PubChem, UniProt)
- **Guide** — decision frameworks and best practices (e.g., statistical test selection)

## Tips

- You do NOT need to read the full registry upfront. Search or scan it when a scientific computing task comes up.
- Skills are independent — no inter-skill dependencies.
- Each skill lists its own Python package prerequisites in the Prerequisites section.

## Metabolomics

For metabolomics tasks, use `.venv-metabolomics/bin/python` from this repository. If the environment or registry is missing, follow the [setup and checks](environment/metabolomics/README.md) and run `bash environment/metabolomics/setup.sh` when installation is authorized. Keep original data read-only and write outputs separately. Check compound identifiers, reference spectra and pathway backgrounds for the actual dataset.
