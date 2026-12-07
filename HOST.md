# Host integration and trust boundary

This is an executable **contract checker and handoff projector**, not a host, agent runner, scientific oracle or sandbox. Use a Python 3.11+ environment with `python -m pip install -r requirements.txt`. Run commands from the repository root.

## Before judgement

`python -m meta_skill check-contracts` checks the registry and JSON Schema definitions. `python -m meta_skill select causal explanatory_hypothesis` returns candidate principles, with activation conditions; the caller records the selected version and IDs before supplying results to the role. See [analysis guide](references/analysis.md) and [role instructions](references/roles.md). An agent must not infer availability of a module from its name.

## External study layout

The host owns an external directory (not this repository) with `evidence/*.json` and `analysis/*.json`, one schema document per file. IDs are study-global. A run declaration precedes its agent records; each agent record references its run via `run_ref`. A run records the loaded principles and context identity. Distinct runs use distinct host contexts; the two review stages use the same reviewer run, with stage-appropriate access.

`python -m meta_skill validate /path/to/study` checks schema shape, references, kinds, package scope, role/run constraints, review pairing and commitments where structurally checkable. `--final-synthesis S-1` additionally checks coverage of reviewed arguments and objections, visibility of rejected arguments, and recorded economist disposition. A pending human decision is not acceptance. Failed validation returns a nonzero exit code. The checker does not determine whether a claim is economically valid.

## External manifest

For stronger integrity checks, the host supplies `--trusted-manifest /protected/manifest.json`. The manifest must be obtained from an independently authenticated, non-agent-writable source. The manifest must enumerate the entire study export, not just selected records. The CLI checks exact sets of package IDs, analysis record IDs and attested evidence IDs. The CLI **does not authenticate the file**. A malicious caller with access to both data and manifest can forge both; do not grant such access. The manifest is an integration interface, not a security boundary by itself.

Minimal structure (schematic, not a real study):
```json
{
  "study_id": "STUDY",
  "packages": {"P-1": "<canonical SHA-256 of package>"},
  "evidence": {
    "E-1": {"sha256": "<canonical SHA-256 of item>", "record_ref": "HOST-EXEC-1", "seq": 1}
  },
  "records": {
    "R-1": {"sha256": "<canonical SHA-256 of record>", "role": "analyst", "context_ref": "CTX-1", "seq": 2},
    "J-1": {"sha256": "<canonical SHA-256 of record>", "role": "analyst", "context_ref": "CTX-1", "seq": 9, "first_result_exposure_seq": 7}
  }
}
```
Receipts for economist decisions include `authority_ref` equal to the authenticated decision's `host_record_ref`. Host-issued execution status records use role `host`. Sequence numbers for analysis records are unique and increasing with append order; evidence items can reference one execution event. The exposure sequence is the first relevant result made available, recorded by the host, not a timestamp asserted by the agent. Package and item hashes bind data to the manifest; `python -m meta_skill digest file.json` computes canonical JSON digest using UTF-8, sorted keys, compact separators, no non-finite values. This is project-specific canonicalisation, not a signature or RFC 8785 implementation.

A real host must additionally guarantee complete capture of relevant tools, immutable trusted storage, authenticated role identities, time/order of context release, confidentiality, no access to hidden stage-2 material, and protected human decisions. Prove these with host-specific negative tests. This checker only verifies records relative to the supplied manifest; neither presence of a manifest nor passing checks implies actual isolation, comprehensive logging or scientific validity.

## Two-stage review

1. Host freezes a common evidence snapshot. It selects argument IDs and a common package set ; the review snapshot ID is computed as snapshot- plus the canonical digest of the map of package IDs to package hashes. If supplementary tests update evidence, include the original packages and new packages in a fresh review pair without silently changing their meaning. The package's own snapshot_ref is provenance metadata, not the aggregate review snapshot ID.
2. `python -m meta_skill handoff /path/to/study --stage evidence_first --arguments A-1 A-2 --packages P-1` emits an allowlisted packet with claims, attested items and IDs of declared items (no producer warrants or declared narrative). It deliberately withholds declared explanations; missing premises must be flagged for stage 2. The host must curate attested excerpts and claims for indirect leakage. No guarantee of blindness follows merely from a packet.
3. Host provides **only** this packet and reviewer role instructions to an isolated reviewer. Save the initial review as a new record before revealing justifications.
4. `python -m meta_skill handoff /path/to/study --stage justification_second --arguments A-1 A-2 --packages P-1 --preliminary REV-1` requires a matching recorded first-stage review and supplies producer arguments, declared evidence, objections, investigations and the prior assessment.
5. Record second-stage review. Synthesis must retain rejected arguments and their grounds. The economist can inspect the full dossier and record a choice, retain alternatives, request revision, or explicitly leave it pending.

The commands do not call models. The host may attach the trusted manifest to each command. Do not give an analyst or reviewer unrestricted access to the study directory, manifest, or CLI running with host privileges.

## Compatibility

Schema version 0.2.0 supersedes the initial draft. No external adapters have been tested. In a real integration, map the specialised module's outputs and trusted execution events to evidence items; keep method-specific contracts and selection logic in the module. A reporting module consumes a synthesis and sources, and must not add new material assertions without a review record. The first experimental adapter should target GRACE Evaluation; extend only after validating the first application.
