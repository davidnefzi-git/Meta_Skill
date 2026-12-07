"""Deterministic contract checks. The caller, not this module, owns trust."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent
VERSION = "0.2.0"
CLAIM_TYPES = (
    "descriptive", "accounting", "statistical", "predictive", "theoretical",
    "explanatory_hypothesis", "causal", "counterfactual", "normative",
)
AGENT_ROLES = {
    "claim": {"analyst", "contradicter"},
    "argument": {"analyst", "contradicter"},
    "judgement": {"analyst", "contradicter"},
    "objection": {"contradicter", "analyst"},
    "review": {"reviewer"},
    "synthesis": {"synthesiser"},
}

def reject_constant(value):
    raise ValueError("Non-finite JSON number: " + value)

def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key: " + key)
        result[key] = value
    return result

def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"),
                      parse_constant=reject_constant, object_pairs_hook=unique_pairs)

def digest(value):
    # This project defines its own canonical JSON encoding; host must use the same.
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()

def snapshot_id(packages):
    return "snapshot-" + digest({p["package_id"]: digest(p) for p in packages})

def registry():
    # The registry is stored in the JSON subset of YAML; no YAML runtime needed.
    return load_json(ROOT / "principles.yaml")

def select_principles(claim_types):
    if not claim_types or not set(claim_types) <= set(CLAIM_TYPES):
        raise ValueError("Provide one or more recognised claim types")
    reg = registry()
    return {"registry_version": reg["version"], "status": reg["status"],
            "selection_note": "Candidate orientations; assess activation before judgement.",
            "principles": [p for p in reg["principles"]
                           if "all" in p["claim_types"]
                           or set(p["claim_types"]) & set(claim_types)]}

def schema(kind):
    return load_json(ROOT / (kind + ".schema.json"))

def schema_errors(document, kind):
    validator = Draft202012Validator(schema(kind), format_checker=FormatChecker())
    return ["/".join(map(str, err.absolute_path)) + ": " + err.message
            for err in sorted(validator.iter_errors(document),
                              key=lambda e: tuple(map(str, e.absolute_path)))]

def check_registry():
    r = registry()
    ids = [p["id"] for p in r["principles"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate principle IDs")
    for p in r["principles"]:
        if not set(p["claim_types"]) <= set(CLAIM_TYPES) | {"all"}:
            raise ValueError("Unknown claim type in " + p["id"])
        for key in ("statement", "activation", "discretion", "review_criteria",
                    "evidence_requirements", "source_cases", "basis"):
            if key not in p:
                raise ValueError("Missing principle field: " + key)
        if p["status"] == "validated" and not p["source_cases"]:
            raise ValueError("Validated principle without source cases")
    for kind in ("evidence", "analysis"):
        Draft202012Validator.check_schema(schema(kind))
    return ids

class Study:
    """Load an external study, fail closed on malformed or unresolved records.

    Manifest checks are relative to an externally authenticated manifest. This
    class never authenticates its issuer, confines an agent or proves truth.
    """
    def __init__(self, packages, records, manifest=None):
        self.packages = {}
        self.records = {}
        self.evidence = {}
        self.errors = []
        self.manifest = manifest
        self.principles = set(check_registry())
        for kind, docs, dest, key in (
            ("evidence", packages, self.packages, "package_id"),
            ("analysis", records, self.records, "record_id"),
        ):
            for doc in docs:
                errors = schema_errors(doc, kind)
                if errors:
                    self.errors.extend(kind + " schema: " + err for err in errors)
                    continue
                ident = doc[key]
                if ident in dest:
                    self.errors.append("Duplicate " + key + ": " + ident)
                else:
                    dest[ident] = doc
        studies = {d["study_id"] for d in
                   list(self.packages.values()) + list(self.records.values())}
        if len(studies) != 1 or not self.packages:
            self.errors.append("Expected one study with at least one evidence package")
        self.study_id = next(iter(studies)) if len(studies) == 1 else None
        for pid, p in self.packages.items():
            for item in p["items"]:
                ident = item["evidence_id"]
                if ident in self.evidence or ident in self.records or ident in self.packages:
                    self.errors.append("Duplicate global ID: " + ident)
                else:
                    self.evidence[ident] = (pid, item)
        for ident in set(self.packages) & set(self.records):
            self.errors.append("Duplicate global ID: " + ident)

    @classmethod
    def from_dir(cls, root, manifest=None):
        root = Path(root)
        return cls([load_json(p) for p in sorted((root / "evidence").glob("*.json"))],
                   [load_json(p) for p in sorted((root / "analysis").glob("*.json"))],
                   load_json(manifest) if manifest else None)

    def err(self, ident, reason):
        self.errors.append(ident + ": " + reason)

    def record(self, owner, ident, kind=None):
        r = self.records.get(ident)
        if r is None or (kind and r["kind"] != kind):
            self.err(owner, "Unresolved or wrong record kind: " + ident)
            return None
        return r

    def ev(self, r, refs, kinds=None, attested=False):
        for ident in refs:
            found = self.evidence.get(ident)
            if found is None:
                self.err(r["record_id"], "Unresolved evidence: " + ident)
                continue
            pid, item = found
            if pid not in r["package_refs"]:
                self.err(r["record_id"], "Evidence outside declared packages: " + ident)
            if kinds and item["kind"] not in kinds:
                self.err(r["record_id"], "Wrong evidence kind: " + ident)
            if attested and item["provenance"]["status"] != "attested":
                self.err(r["record_id"], "Execution/commitment not attested: " + ident)

    def validate(self, final_synthesis=None):
        if self.errors:
            return self.errors
        for pid, p in self.packages.items():
            own = {i["evidence_id"] for i in p["items"] if i["kind"] == "limitation"}
            if not set(p["limitations"]) <= own:
                self.err(pid, "Limitations must reference own limitation items")
        for ident, r in self.records.items():
            v, kind = r["payload"], r["kind"]
            if not r["package_refs"] or not set(r["package_refs"]) <= self.packages.keys():
                self.err(ident, "Missing or unresolved evidence package references")
            if not set(v.get("principle_refs", [])) <= self.principles:
                self.err(ident, "Unknown principle reference")
            run = None
            if "run_ref" in r:
                run = self.record(ident, r["run_ref"], "run")
                if run:
                    rp = run["payload"]
                    roles = AGENT_ROLES.get(kind, {"analyst", "contradicter", "reviewer"})
                    if rp["role"] not in roles:
                        self.err(ident, "Run role cannot produce this record kind")
                    if not set(r["package_refs"]) <= set(run["package_refs"]):
                        self.err(ident, "Record exceeds run information set")
                    if not set(v.get("principle_refs", [])) <= set(rp["principle_refs"]):
                        self.err(ident, "Principle was not loaded in the referenced run")
            if kind == "claim" and run:
                candidates = {p["id"] for p in select_principles(v["claim_types"])["principles"]}
                if not candidates <= set(run["payload"]["principle_refs"]):
                    self.err(ident, "Applicable candidate principles not loaded before claim")
            if kind == "run":
                if v["principles_version"] != registry()["version"]:
                    self.err(ident, "Principle registry version mismatch")
                if v["initial_argument_refs"]:
                    self.err(ident, "Run declaration must precede initial arguments")
                if v["temporal_status"] == "prospective" and any(
                    self.packages[p]["temporal_status"] == "historical"
                    for p in r["package_refs"] if p in self.packages):
                    self.err(ident, "Prospective run with historical evidence package")
            self.ev(r, v.get("evidence_refs", []))
            if "supersedes" in v:
                old = self.record(ident, v["supersedes"], kind)
                if old and old["record_id"] == ident:
                    self.err(ident, "Record cannot supersede itself")
            if kind == "argument":
                c = self.record(ident, v["claim_ref"], "claim")
                if c and c.get("run_ref") != r.get("run_ref"):
                    self.err(ident, "Argument and claim belong to different runs")
                self.ev(r, v["premise_refs"] + v["backing_refs"])
                for oid in v["objection_refs"]:
                    o = self.record(ident, oid, "objection")
                    if o and o["payload"]["argument_ref"] != ident:
                        self.err(ident, "Objection targets another argument")
            elif kind == "judgement":
                self.ev(r, v["commitment_refs"], {"commitment"}, True)
                if v["regime"] == "confirmatory" and not v["commitment_refs"]:
                    self.err(ident, "Confirmatory judgement has no locked commitment")
                for alt in v["alternatives"]:
                    self.ev(r, alt["execution_refs"], {"execution"}, True)
            elif kind == "objection":
                self.record(ident, v["argument_ref"], "argument")
                for iid in v["investigation_refs"]:
                    i = self.record(ident, iid, "investigation")
                    if i and i["payload"]["objection_ref"] != ident:
                        self.err(ident, "Investigation targets another objection")
            elif kind == "investigation":
                self.record(ident, v["objection_ref"], "objection")
                self.ev(r, v["commitment_refs"], {"commitment"}, True)
                self.ev(r, v["execution_refs"], {"execution"}, True)
                self.ev(r, v["result_refs"], {"result", "diagnostic", "source"}, True)
                if v["regime"] == "confirmatory" and not v["commitment_refs"]:
                    self.err(ident, "Confirmatory investigation has no locked commitment")
            elif kind == "review":
                self.check_review(r)
            elif kind == "synthesis":
                for cid in v["established_claim_refs"]:
                    self.record(ident, cid, "claim")
                for aid in v["competing_argument_refs"] + v["rejected_argument_refs"]:
                    self.record(ident, aid, "argument")
                if set(v["competing_argument_refs"]) & set(v["rejected_argument_refs"]):
                    self.err(ident, "Argument simultaneously competing and rejected")
                for rid in v["review_refs"]:
                    rr = self.record(ident, rid, "review")
                    if rr and rr["payload"]["stage"] != "justification_second":
                        self.err(ident, "Synthesis requires completed second-stage review")
                for oid in v["objection_refs"]:
                    self.record(ident, oid, "objection")
            elif kind == "economist_decision":
                s = self.record(ident, v["synthesis_ref"], "synthesis")
                for aid in v["selected_argument_refs"]:
                    self.record(ident, aid, "argument")
                if s and not set(v["selected_argument_refs"]) <= (
                    set(s["payload"]["competing_argument_refs"])
                    | set(s["payload"]["rejected_argument_refs"])
                    | {x for x, ar in self.records.items()
                       if ar["kind"] == "argument" and
                       ar["payload"]["claim_ref"] in s["payload"]["established_claim_refs"]}
                ):
                    self.err(ident, "Decision selects argument absent from dossier")
        self.check_cycles()
        if self.manifest is not None:
            self.check_manifest()
        if final_synthesis and not self.errors:
            self.check_final(final_synthesis)
        return self.errors

    def check_cycles(self):
        for ident, r in self.records.items():
            seen = {ident}
            nxt = r["payload"].get("supersedes")
            while nxt:
                if nxt in seen:
                    self.err(ident, "Cyclic supersession")
                    break
                seen.add(nxt)
                nxt = self.records.get(nxt, {}).get("payload", {}).get("supersedes")

    def check_review(self, r):
        ident, v = r["record_id"], r["payload"]
        if set(r["package_refs"]) <= self.packages.keys() and v["snapshot_ref"] != snapshot_id(
                [self.packages[p] for p in r["package_refs"]]):
            self.err(ident, "Review snapshot does not match frozen package hashes")
        keys = set()
        for item in v["assessments"]:
            ar = self.record(ident, item["argument_ref"], "argument")
            claim = self.record(ident, item["claim_ref"], "claim")
            for target in (ar, claim):
                if target and not set(target["package_refs"]) <= set(r["package_refs"]):
                    self.err(ident, "Review omits package referenced by argument or claim")
            if claim:
                candidates = {p["id"] for p in select_principles(
                    claim["payload"]["claim_types"])["principles"]}
                reviewer_run = self.records.get(r.get("run_ref"), {})
                if not candidates <= set(reviewer_run.get("payload", {}).get("principle_refs", [])):
                    self.err(ident, "Reviewer did not load applicable candidate principles")
            if ar and ar["payload"]["claim_ref"] != item["claim_ref"]:
                self.err(ident, "Assessment claim does not match argument")
            key = (item["argument_ref"], item["claim_ref"])
            if key in keys:
                self.err(ident, "Duplicate assessment")
            keys.add(key)
            self.ev(r, item["evidence_refs"])
        if v["stage"] == "justification_second":
            pre = self.record(ident, v["preliminary_review_ref"], "review")
            if pre:
                pv = pre["payload"]
                oldkeys = {(i["argument_ref"], i["claim_ref"]) for i in pv["assessments"]}
                if (pv["stage"] != "evidence_first" or
                    pv["snapshot_ref"] != v["snapshot_ref"] or
                    set(pre["package_refs"]) != set(r["package_refs"]) or oldkeys != keys):
                    self.err(ident, "Second-stage review must pair with same frozen evidence and claims")
                if pre.get("run_ref") != r.get("run_ref"):
                    self.err(ident, "Review stages must use the same reviewer run")

    def check_manifest(self):
        m = self.manifest
        if not isinstance(m, dict) or m.get("study_id") != self.study_id:
            self.err("manifest", "Study mismatch")
            return
        missing = [k for k in ("packages", "evidence", "records")
                   if not isinstance(m.get(k), dict)]
        for k in missing:
            self.err("manifest", "Missing map: " + k)
        if missing:
            return
        if set(m["packages"]) != set(self.packages) or set(m["records"]) != set(self.records):
            self.err("manifest", "Study omits or adds records relative to full trusted manifest")
        attested_ids = {eid for eid,(_,item) in self.evidence.items()
                        if item["provenance"]["status"] == "attested"}
        if set(m["evidence"]) != attested_ids:
            self.err("manifest", "Attested evidence set differs from full trusted manifest")
        for pid, p in self.packages.items():
            if m["packages"].get(pid) != digest(p):
                self.err(pid, "Package not bound to trusted manifest")
        seqs = set()
        for ident, r in self.records.items():
            receipt = m["records"].get(ident)
            if not isinstance(receipt, dict) or receipt.get("sha256") != digest(r):
                self.err(ident, "Missing/mismatched trusted record receipt")
                continue
            seq, role, context = receipt.get("seq"), receipt.get("role"), receipt.get("context_ref")
            if type(seq) is not int or seq < 0 or seq in seqs:
                self.err(ident, "Invalid/duplicate receipt sequence")
            if type(seq) is int:
                seqs.add(seq)
            if not isinstance(context, str) or not context:
                self.err(ident, "Missing receipt context")
            v, kind = r["payload"], r["kind"]
            if kind == "run":
                if role != v["role"] or context != v["context_ref"]:
                    self.err(ident, "Run identity differs from receipt")
            elif kind == "economist_decision":
                if role != "economist" or receipt.get("authority_ref") != v["host_record_ref"]:
                    self.err(ident, "Decision not attributed to economist by trusted manifest")
            elif kind == "investigation" and v["status"] in {"authorised","executed","failed","blocked"}:
                if role != "host":
                    self.err(ident, "Execution status not issued by host")
            elif "run_ref" in r:
                run = m["records"].get(r["run_ref"], {})
                if (role != run.get("role") or context != run.get("context_ref") or
                    type(run.get("seq")) is not int or type(seq) is not int or run["seq"] >= seq):
                    self.err(ident, "Record not bound to earlier authorised run")
            if kind == "review":
                for assessment in v["assessments"]:
                    for target in (assessment["argument_ref"], assessment["claim_ref"]):
                        target_seq = m["records"].get(target, {}).get("seq")
                        if type(target_seq) is not int or type(seq) is not int or target_seq >= seq:
                            self.err(ident, "Review predates frozen argument/claim: " + target)
            if kind == "synthesis":
                for rid in v["review_refs"]:
                    review_seq = m["records"].get(rid, {}).get("seq")
                    if type(review_seq) is not int or type(seq) is not int or review_seq >= seq:
                        self.err(ident, "Synthesis predates review: " + rid)
            if kind == "economist_decision":
                prior = m["records"].get(v["synthesis_ref"], {}).get("seq")
                if type(prior) is not int or type(seq) is not int or prior >= seq:
                    self.err(ident, "Economist decision predates synthesis")
            if kind == "review" and v["stage"] == "justification_second":
                first = m["records"].get(v["preliminary_review_ref"], {})
                if type(first.get("seq")) is not int or type(seq) is not int or first["seq"] >= seq:
                    self.err(ident, "First-stage review was not recorded before second stage")
            if v.get("regime") == "confirmatory":
                exposure = receipt.get("first_result_exposure_seq")
                if type(exposure) is not int or exposure < 0:
                    self.err(ident, "Confirmatory record lacks host result-exposure boundary")
                else:
                    for cid in v["commitment_refs"]:
                        cseq = m["evidence"].get(cid, {}).get("seq")
                        if type(cseq) is not int or cseq >= exposure:
                            self.err(ident, "Commitment not recorded before exposure: " + cid)
        for eid, (_, item) in self.evidence.items():
            if item["provenance"]["status"] == "attested":
                receipt = m["evidence"].get(eid, {})
                if (not isinstance(receipt, dict) or receipt.get("sha256") != digest(item)
                    or receipt.get("record_ref") != item["provenance"]["record_ref"]
                    or type(receipt.get("seq")) is not int):
                    self.err(eid, "Attestation not bound to trusted manifest")
        # A context ID is an identity assertion from the host, not proof of isolation.
        contexts = {}
        for ident, r in self.records.items():
            if r["kind"] == "run":
                ctx = r["payload"]["context_ref"]
                if ctx in contexts:
                    self.err(ident, "Distinct runs reuse a context identity")
                contexts[ctx] = ident

    def check_final(self, sid):
        s = self.record(sid, sid, "synthesis")
        if not s:
            return
        v = s["payload"]
        assessments = {}
        for rid in v["review_refs"]:
            r = self.records.get(rid)
            if r and r["kind"] == "review" and r["payload"]["stage"] == "justification_second":
                for item in r["payload"]["assessments"]:
                    aid = item["argument_ref"]
                    if aid in assessments and assessments[aid] != item["status"]:
                        self.err(sid, "Conflicting final reviewer statuses: " + aid)
                    assessments[aid] = item["status"]
        all_args = {ident for ident,r in self.records.items() if r["kind"] == "argument"}
        if set(assessments) != all_args:
            self.err(sid, "Final review does not cover every retained historical argument")
        rejected = {aid for aid,status in assessments.items() if status in {"invalidated","unsupported"}}
        if set(v["rejected_argument_refs"]) != rejected:
            self.err(sid, "Rejected arguments omitted or misclassified in synthesis")
        live = set(v["competing_argument_refs"])
        supported = {aid for aid,status in assessments.items() if status == "supported"}
        underdetermined = {aid for aid,status in assessments.items() if status == "underdetermined"}
        established = set(v["established_claim_refs"])
        covered = {aid for aid in supported if self.records[aid]["payload"]["claim_ref"] in established}
        if not (supported | underdetermined) <= live | covered or not live <= supported | underdetermined:
            self.err(sid, "Live interpretations omitted or misclassified")
        if not established <= {self.records[aid]["payload"]["claim_ref"] for aid in supported}:
            self.err(sid, "Established claim has no supported argument")
        if underdetermined and (not v["unresolved_issues"] or not v["discriminating_investigations"]):
            self.err(sid, "Indeterminacy lacks issues or discriminating investigation/explicit impossibility")
        objections = {ident for ident,r in self.records.items() if r["kind"] == "objection"}
        if set(v["objection_refs"]) != objections:
            self.err(sid, "Synthesis omits recorded objections")
        for oid in objections:
            o = self.records[oid]["payload"]
            if o["treatment"] == "testable":
                terminal = [r for r in self.records.values() if r["kind"] == "investigation"
                            and r["payload"]["objection_ref"] == oid
                            and r["payload"]["status"] in {"executed","failed","blocked","declined"}]
                if not terminal:
                    self.err(sid, "Testable objection lacks executed or explicitly disposed investigation: " + oid)
        if not any(r["kind"] == "economist_decision" and r["payload"]["synthesis_ref"] == sid
                   for r in self.records.values()):
            self.err(sid, "Missing economist decision or explicitly recorded pending status")

    def handoff(self, stage, argument_ids, preliminary=None, package_ids=None):
        """Projection for the trusted host. Never give reviewers this study directory."""
        if self.validate():
            raise ValueError("Study invalid: " + "; ".join(self.errors))
        if not argument_ids or len(argument_ids) != len(set(argument_ids)):
            raise ValueError("Provide unique argument IDs")
        args = [self.records[i] for i in argument_ids]
        if any(r["kind"] != "argument" for r in args):
            raise ValueError("Expected argument IDs")
        ids = sorted(set(package_ids or [p for r in args for p in r["package_refs"]]))
        if not ids or not set(ids) <= self.packages.keys():
            raise ValueError("Unknown review package")
        snapshot = snapshot_id([self.packages[p] for p in ids])
        claims = [self.records[r["payload"]["claim_ref"]] for r in args]
        for r in args + claims:
            if not set(r["package_refs"]) <= set(ids):
                raise ValueError("Review package does not contain argument/claim evidence")
        packs = []
        for pid in ids:
            p = self.packages[pid]
            # Stage 1 excludes declared narratives entirely. Host must curate
            # attested source excerpts/metadata for inadvertent narrative leakage.
            packs.append({k: p[k] for k in ("package_id","question","scope","snapshot_ref",
                          "temporal_status","as_of")} |
                         {"items": [i for i in p["items"] if i["provenance"]["status"] == "attested"],
                          "declared_item_ids": [i["evidence_id"] for i in p["items"]
                                                if i["provenance"]["status"] == "declared"]})
        out = {"stage": stage, "study_id": self.study_id, "snapshot_ref": snapshot,
               "package_refs": ids, "principles": select_principles(sorted({t for c in claims for t in c["payload"]["claim_types"]})),
               "claims": [{"claim_ref": c["record_id"], "argument_ref": ar["record_id"],
                           **{k: c["payload"][k] for k in
                              ("statement","claim_types","scope","qualification","evidence_refs")}}
                          for c,ar in zip(claims,args)], "evidence": packs}
        if stage == "justification_second":
            pre = self.records.get(preliminary)
            if not pre or pre["kind"] != "review" or pre["payload"]["stage"] != "evidence_first":
                raise ValueError("A recorded first-stage review is required")
            if (pre["payload"]["snapshot_ref"] != snapshot or set(pre["package_refs"]) != set(ids)
                or {i["argument_ref"] for i in pre["payload"]["assessments"]} != set(argument_ids)):
                raise ValueError("First-stage review does not match this packet")
            out["preliminary_review"] = pre
            out["arguments"] = args
            out["claim_records"] = claims
            producer_runs = {r.get("run_ref") for r in args}
            out["judgements"] = [r for r in self.records.values() if r["kind"] == "judgement"
                                  and r.get("run_ref") in producer_runs]
            out["declared_items"] = [i for p in ids for i in self.packages[p]["items"]
                                     if i["provenance"]["status"] == "declared"]
            out["objections"] = [r for r in self.records.values() if r["kind"] == "objection"
                                 and r["payload"]["argument_ref"] in argument_ids]
            objection_ids = {r["record_id"] for r in out["objections"]}
            out["investigations"] = [r for r in self.records.values()
                                     if r["kind"] == "investigation"
                                     and r["payload"]["objection_ref"] in objection_ids]
        elif stage != "evidence_first":
            raise ValueError("Unknown review stage")
        return out
