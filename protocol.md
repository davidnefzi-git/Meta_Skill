# Scientific interpretation and deliberation protocol

Version 0.1.0 — generic specification, not an implemented runtime.

## 1. Authority and scope

The meta-skill supplies scientific principles and a protocol for forming and examining judgements. It is predominantly an interpretation layer. Method-suitability advice may be requested upstream; it is not a routing command. The caller/orchestrator qualifies operational tasks, determines which available modules to invoke, and coordinates the study. Domain skills own their methods, internal checks and execution contracts. Reporting transforms accepted analyses into prose; it is not independent evidence. No domain catalogue or fictitious module registry is maintained here.

The protocol applies to material interpretations, including results from prediction, theoretical modelling, causal and semi-structural econometrics, and reporting. Not every calculation requires deliberation. A material decision can change the central conclusion, the inferential scope, identification, specification, sample or evaluation criteria. Result exposure increases scrutiny when such a choice is material; routine technical choices need not be logged as scientific judgements.

A rule is a mandatory, checkable obligation (e.g. immutable commitments, valid evidence references). A principle guides judgement while leaving legitimate choices open. A module's method-specific requirements remain in that module. No global ranking or exhaustive catalogue of admissible economic interpretations is claimed.

## 2. Context and evidence

Before interpretation, the host supplies a versioned information set: question, applicable principles, scientific sources and their assumptions, evidence package(s), tool capabilities actually available, prior commitments, limitations, and permitted budget. If method advice is requested before results exist, record the intended inference and the reasons for proposed capabilities; the host decides routing.

Each evidence item carries an independent provenance status. Attested means an authorised host/runtime can establish the recorded operation, source retrieval or artefact identity; it does not establish methodological validity or truth. Declared means an assertion by an agent or human, even if plausible or accompanied by an unverified citation. An imposed restriction can be attested while its justification is declared. Source identifiers, version/vintage, location and relevant excerpt or structured field must be resolvable for material factual and institutional premises; otherwise mark declared and qualify the conclusion. Only trusted infrastructure can issue or verify attestation. Schema validation alone cannot authenticate it.

Evidence packages may be small; require the question, scope, temporal status, evidence items and explicit limitations, and represent missing diagnostics or unavailable capabilities rather than assume success. Link results, diagnostics, locked commitments and all recorded attempts using host-issued IDs. Preserve failed and unfavourable executions. Record the actual method, data version and configuration when applicable. The host must resolve references to exact artefacts, fields, rows, units and versions where needed.

Temporal status is prospective only when the interpretation is recorded before relevant subsequent outcomes are available and access respects the information set. Otherwise classify historical; contamination from prior training or post-training cannot be ruled out. Store known model cutoff as optional metadata; no instruction to forget outcomes can make a historical exercise prospective. Purely contemporaneous descriptive work may use historical classification conservatively.

## 3. Construct arguments before review

Select principles based on intended claim type and material risks before analysis, not retrospectively to justify a conclusion. Record which registry version and context were supplied. The principle registry is provisional; omissions are not permission to ignore applicable scientific constraints. Do not invent observed cases or pretend validation has occurred.

Type each material claim (multiple types allowed). Record its scope, uncertainty/qualification, evidence references and limitations. The host/reviewer checks the semantic type, not just the label: a causal claim cannot evade review by being labelled descriptive. For unsupported claims, preserve the actual assertion and explicit gaps.

Use an inspectable argument structure inspired by Toulmin (1958), The Uses of Argument: claim, data/evidence, warrant, backing, qualifier and rebuttals. Include assumptions, relevant constraint checks, and the type of inference (deductive, statistical/inductive, abductive, conditional or normative). A valid deductive argument can rest on false premises; inductive or explanatory arguments are not required to be deductive proofs. Distinguish consistency with facts, causal identification and quantitative importance.

A material judgement records alternatives with status considered, excluded, executed or selected. Considered is conceptual, excluded is motivated, executed must reference actual recorded operations, and selected must state grounds and whether execution was required. Preserve history; do not imply that every conceptual alternative must be computed. For empirical comparisons, every claimed executed alternative must resolve to the complete relevant execution history, not a handpicked subset.

## 4. Commitments and objections

Respect commitments locked before exposure to results. An exploratory modification is legitimate if labelled as such; it cannot retroactively become confirmatory. A new confirmatory assessment needs an appropriately independent evaluation design. Never alter the original selection or its performance after seeing results. This applies across domains.

For a material judgement, the host may activate deliberation. Analysts receive the same initial scientific and information set, in isolated contexts, and produce interpretations without seeing one another's outputs. Freeze their initial records. Record model/version, context fingerprint, sampling settings and repeated-run grouping when available. Repeated runs measure stability and diversity; rarity or convergence is not evidence of validity. Do not discard rare defensible arguments.

A distinct contradicter receives the initial arguments and common information set, searches for the strongest relevant counterargument or omitted mechanism, and may report no substantive objection. Identify whether alternatives emerged spontaneously or were assigned/provoked. Do not claim statistical independence from isolated contexts or model diversity.

Convert each material empirical objection into a discriminating investigation whenever feasible. Specify hypothesis, expected diagnostic implication, method, admissibility, cost and interpretation limits before execution. The host authorises and dispatches to a real domain capability and records success, failure or blocked reason. A descriptive decomposition may test compatibility without identifying causality. Documentable objections require verifiable sources. If no test is feasible, state why and what information would help. Log decisions not to execute. Never run a supplementary analysis outside the recorded environment or overwrite precommitted results.

## 5. Independent scientific review

Review is not majority voting or a general authority to select the best economic interpretation. Use a distinct context, no producer write privileges, preferably a different model when available. The host authenticates roles. Record two assessments against the same frozen evidence snapshot:
- Stage 1: receive question, claims, relevant evidence, method/configuration, commitments and applicable principles. Withhold producer-authored explanatory justifications, persuasive narrative and preferred conclusions beyond the claims under review. Record preliminary defects, uncertainties and requests.
- Stage 2: reveal the argument's warrants, backing, justification and objections; record any revised assessment and the specific reason for change. Preserve both assessments. If evidence changes, start a new review pair against a new snapshot; never silently amend stage 1.

Check factual accuracy, logical/inferential coherence, theoretical consistency conditional on assumptions, methodological validity, adequacy of evidence for the claim type, economic magnitude and uncertainty. Use deterministic checks for resolvable references, calculations and constraints where feasible; qualitative judgements are not proofs.

Use four argument assessments: supported (as qualified), underdetermined (live interpretation not uniquely established), unsupported (claim as worded exceeds evidence), invalidated (demonstrable defect). Invalidation requires a precise claim/argument, defect category, evidence or explicit demonstration, and repair conditions if applicable. When a defect cannot be established, report reservations rather than suppress an interpretation. A missing identification warrants rejecting an unqualified causal claim, not necessarily the underlying hypothesis. Preserve all versions and re-review reformulations.

## 6. Scientific synthesis and economist authority

Present supported conclusions, competing readings, unsupported or invalidated arguments and their grounds, material objections and test outcomes. Never hide a rejected argument; a concise main report may link to a complete dossier that is accessible to the economist. Expose exact sources of disagreement (facts, assumptions, mechanisms, inference, magnitude or uncertainty). No agreement count is a scientific warrant.

Indeterminacy must identify established facts, unresolved issues, competing interpretations, why existing evidence cannot discriminate, and a feasible discriminating investigation or the reason none is feasible. Maximise informativity conditional on evidence; no artificial consensus and no blanket caution. The human may choose a reading, preserve alternatives, request more work, or leave the decision pending. Record the actual authenticated decision and stated grounds; never manufacture human approval.

## 7. Host requirements (external, mandatory for claims of compliant operation)

Before an experiment, verify by negative tests that: producer, contradicter and reviewer sessions cannot read forbidden context or write trusted artefacts; all relevant computation and source access is mediated and recorded (including failures); commitments and snapshots are frozen before exposure; agents cannot mint attestation or impersonate humans/reviewers; immutable or independently protected append-only records prevent retroactive alteration; review stage 1 cannot access stage 2 material; references are resolved by trusted infrastructure; every rejected argument is available to the economist. Scope these guarantees to the authorised execution environment and document any residual channels. A hash alone does not prevent tampering; schema shape does not authenticate identity or provenance. Record model/version, context, temporal status, tool permissions and actual budget. Keep study artefacts outside this skill repository.

If these capabilities are absent, the skill can guide a single-agent analysis, but the host must mark missing guarantees and not claim compliant deliberation or validated scientific performance.

## 8. Research validation and controlled evolution

Initial empirical target: interpretation of GRACE forecasting/nowcasting Evaluation, after model choices are locked. Do not reorganise the forecasting module or build an orchestrator for nonexistent modules. Collect real agent errors and reviewer observations; distinguish examples from observed cases. Extract, test and revise principles inductively, preserving source-case references and scientific justification. Do not freeze a universal list. Extend to a second real module before claiming cross-domain portability.

Validate the filter with human economists during the proof of concept. Pilot parameters (not power calculations): approximately 40 cases and 3–5 economists, with disjoint tuning and held-out evaluation cases; retain disagreements, measure inter-rater agreement (e.g. Krippendorff alpha with uncertainty), false invalidations and missed manifest errors. Human judgement is the external reference, not infallible ground truth. Also measure informativity, unjustified indeterminacy, evidence traceability and stability of competing readings. Compare a single agent, simple independent-response aggregation and full deliberation at comparable budgets; for open-ended answers define equivalence or use neutral aggregation, not votes as truth. Use length/structure-matched control instructions when isolating principle effects. Record negative results, limitations and historical exposure. No experimental results or completed evaluations are asserted by this repository.

## References for design

- Toulmin, S. E. (1958), The Uses of Argument, Cambridge University Press (argument structure).
- Heuer, R. J. (1999), Psychology of Intelligence Analysis, chapter 8 (analysis of competing hypotheses; inspiration, not an economic method).
- Du et al. (2024), Improving Factuality and Reasoning in Language Models through Multiagent Debate, ICML, https://proceedings.mlr.press/v235/du24e.html.
- Smit et al. (2024), Should We Be Going MAD? A Look at Multi-Agent Debate Strategies for LLMs, ICML, https://proceedings.mlr.press/v235/smit24a.html.

These references motivate design and comparisons; they do not establish efficacy for economic analysis.

## Executable interface

[HOST.md](HOST.md) defines the external study layout, manifest interface and commands. [Role handoffs](references/roles.md) and [analysis guidance](references/analysis.md) are normative companions to SKILL.md. The checker verifies structure and referential/record invariants, not economic correctness or actual host isolation. Schema 0.2.0 links agent records to prior run declarations; an externally trusted manifest is required to check receipt hashes, roles and ordering. Do not equate a passing check with scientific acceptance.
