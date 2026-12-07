# Meta_Skill — Epistemic framework for economic analysis

A method- and model-provider-independent skill for guiding and reviewing AI-assisted economic interpretation. Its purpose is to make the conditions of scientific defensibility explicit, inspectable and contestable, while preserving analytical discretion and economist accountability.

The repository contains scientific instructions, interface contracts and executable deterministic checks, not an orchestrator, an economic knowledge base, an estimation engine or a host security implementation. It is intended to complement forecasting/nowcasting, structural modelling, econometrics (including causal and semi-structural methods), and analytical reporting. No specialised module is required to reside here.

Start with [SKILL.md](SKILL.md). The normative protocol is [protocol.md](protocol.md); the provisional, revisable principle registry is [principles.yaml](principles.yaml). The JSON schemas describe the exchange of evidence and analysis records, not proof of scientific correctness or host authentication.

**Status:** initial generic specification. Principles have not yet been validated through an observed-error corpus; host controls, adapters and scientific evaluation are external prerequisites, not implemented guarantees. The first proposed empirical application is interpretation of the Evaluation stage of GRACE forecasting/nowcasting. Other domains are intended extensions, not tested integrations.

Research outputs, confidential data, execution logs and economist decisions belong in the external study workspace, not this repository.

## Operational use

See [HOST.md](HOST.md) for installation, principle selection, study validation, review-packet preparation and trust boundaries. See [references/analysis.md](references/analysis.md) and [references/roles.md](references/roles.md) for analyst and reviewer guidance. Run `python -m meta_skill check-contracts` and `python -m unittest discover -s tests -v`. Version 0.2.0 is an executable specification, not a validated agent deployment.
