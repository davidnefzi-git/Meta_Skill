"""Synthetic test decisions only; no scientific results are stored here."""
import copy
import unittest
from meta_skill.core import Study, VERSION, check_registry, digest, select_principles, snapshot_id

IDS = check_registry()

def fixture():
    p = {
        "schema_version": VERSION, "study_id": "TEST", "package_id": "P",
        "module": "test_module", "question": "Synthetic contract test?",
        "scope": "Synthetic, not empirical", "snapshot_ref": "PKG-SNAPSHOT",
        "temporal_status": "historical", "as_of": "2026-12-01T00:00:00Z",
        "items": [
            {"evidence_id": "E", "kind": "result", "description": "Synthetic value",
             "value": 2, "provenance": {"status":"attested","authority":"test_host",
                                        "record_ref":"EXEC-1","artifact_ref":"synthetic"}},
            {"evidence_id":"L","kind":"limitation","description":"PRIVATE-PRODUCER-NARRATIVE",
             "provenance":{"status":"declared","authority":"test_agent"}}
        ], "limitations":["L"]
    }
    def rec(ident, kind, payload, run=None):
        result = {"schema_version": VERSION, "study_id":"TEST","record_id":ident,
                  "kind":kind,"package_refs":["P"],"payload":payload}
        if run:
            result["run_ref"] = run
        return result
    def run(ident, role):
        return rec(ident, "run", {"role":role,"model":"test","context_ref":"CTX-"+ident,
             "principles_version":"0.1.0","principle_refs":IDS,"temporal_status":"historical",
             "initial_argument_refs":[],"origin":"spontaneous" if role=="analyst" else "not_applicable"})
    records=[run("R","analyst"),run("V","reviewer"),run("S","synthesiser")]
    for i in ("1","2"):
        records += [
            rec("C"+i,"claim",{"statement":"Synthetic claim "+i,"claim_types":["descriptive"],
                "scope":"test", "qualification":"conditional","evidence_refs":["E"],
                "limitations":["test"],"principle_refs":IDS},"R"),
            rec("A"+i,"argument",{"claim_ref":"C"+i,"premise_refs":["E"],
                "assumptions":["test"],"warrant":"SECRET-WARRANT-"+i,"backing_refs":[],
                "inference_type":"conditional","qualifier":"test","constraint_checks":[],
                "objection_refs":[],"origin":"spontaneous"},"R")
        ]
    assessments=[
        {"argument_ref":"A1","claim_ref":"C1","status":"supported","grounds":"test",
         "defect":"none","evidence_refs":["E"]},
        {"argument_ref":"A2","claim_ref":"C2","status":"invalidated","grounds":"test",
         "defect":"logical","evidence_refs":["E"],"demonstration":"synthetic defect",
         "repair_conditions":"synthetic repair"}
    ]
    review={"snapshot_ref":snapshot_id([p]),"assessments":assessments,"principle_refs":IDS}
    records += [rec("V1","review",dict(review,stage="evidence_first"),"V"),
        rec("V2","review",dict(copy.deepcopy(review),stage="justification_second",
            preliminary_review_ref="V1",revision_grounds="No revision"),"V"),
        rec("S1","synthesis",{"conclusion":"Synthetic test only","established_claim_refs":["C1"],
            "competing_argument_refs":[],"rejected_argument_refs":["A2"],"review_refs":["V2"],
            "objection_refs":[],"unresolved_issues":[],"discriminating_investigations":[],
            "limitations":["Not empirical"]},"S"),
        rec("H1","economist_decision",{"synthesis_ref":"S1","decision":"pending",
            "selected_argument_refs":[],"grounds":"Test pending","host_record_ref":"HUMAN-1"})]
    manifest={"study_id":"TEST","packages":{"P":digest(p)},
              "evidence":{"E":{"sha256":digest(p["items"][0]),"record_ref":"EXEC-1","seq":0}},
              "records":{}}
    runmap={"R":"analyst","V":"reviewer","S":"synthesiser"}
    for idx,r in enumerate(records,1):
        ident=r["record_id"]
        runid=r.get("run_ref",ident)
        role=runmap.get(runid,"economist")
        manifest["records"][ident]={"sha256":digest(r),"role":role,"context_ref":"CTX-"+runid,"seq":idx}
        if role=="economist":
            manifest["records"][ident]["authority_ref"]="HUMAN-1"
    return [p],records,manifest

def find(rs, ident):
    return next(r for r in rs if r["record_id"]==ident)

class ContractTests(unittest.TestCase):
    def test_definitions(self):
        self.assertIn("EP-CONSTRAINTS",check_registry())
        self.assertIn("EP-PLURALISM",[p["id"] for p in select_principles(["causal"])["principles"]])

    def test_valid_complete_dossier(self):
        p,r,m=fixture()
        self.assertEqual(Study(p,r,m).validate("S1"),[])

    def test_invalid_schema(self):
        p,r,m=fixture()
        del find(r,"C1")["payload"]["qualification"]
        self.assertTrue(Study(p,r).validate())

    def test_fabricated_evidence(self):
        p,r,m=fixture()
        find(r,"C1")["payload"]["evidence_refs"]=["FAKE"]
        self.assertTrue(any("Unresolved evidence" in e for e in Study(p,r).validate()))

    def test_tampered_attestation(self):
        p,r,m=fixture()
        p[0]["items"][0]["value"]=3
        self.assertTrue(any("trusted manifest" in e for e in Study(p,r,m).validate()))

    def test_omitted_record(self):
        p,r,m=fixture()
        r.remove(find(r,"H1"))
        self.assertTrue(any("omits or adds" in e for e in Study(p,r,m).validate()))

    def test_self_attestation(self):
        p,r,m=fixture()
        p[0]["items"][1]["provenance"]={"status":"attested","authority":"agent",
                                        "record_ref":"FAKE","artifact_ref":"fake"}
        m["packages"]["P"]=digest(p[0])
        self.assertTrue(any("Attest" in e for e in Study(p,r,m).validate()))

    def test_role_mismatch(self):
        p,r,m=fixture()
        find(r,"V2")["run_ref"]="R"
        self.assertTrue(any("role" in e for e in Study(p,r).validate()))

    def test_unloaded_principles(self):
        p,r,m=fixture()
        find(r,"R")["payload"]["principle_refs"]=[]
        self.assertTrue(any("loaded" in e for e in Study(p,r).validate()))

    def test_review_snapshot_change(self):
        p,r,m=fixture()
        find(r,"V2")["payload"]["snapshot_ref"]="DIFFERENT"
        self.assertTrue(any("snapshot" in e for e in Study(p,r).validate()))

    def test_review_order(self):
        p,r,m=fixture()
        m["records"]["V1"]["seq"],m["records"]["V2"]["seq"]=m["records"]["V2"]["seq"],m["records"]["V1"]["seq"]
        self.assertTrue(any("First-stage" in e for e in Study(p,r,m).validate()))

    def test_missing_rejected_argument(self):
        p,r,m=fixture()
        find(r,"S1")["payload"]["rejected_argument_refs"]=[]
        self.assertTrue(any("Rejected arguments" in e for e in Study(p,r).validate("S1")))

    def test_missing_economist_decision(self):
        p,r,m=fixture()
        r.remove(find(r,"H1"))
        self.assertTrue(any("economist decision" in e for e in Study(p,r).validate("S1")))

    def test_forged_economist_decision(self):
        p,r,m=fixture()
        m["records"]["H1"]["role"]="analyst"
        self.assertTrue(any("not attributed to economist" in e for e in Study(p,r,m).validate()))

    def test_handoff_excludes_justification(self):
        p,r,m=fixture()
        packet=Study(p,r,m).handoff("evidence_first",["A1","A2"])
        self.assertNotIn("arguments",packet)
        self.assertNotIn("SECRET-WARRANT",str(packet))
        self.assertNotIn("PRIVATE-PRODUCER-NARRATIVE",str(packet))

    def test_handoff_second_requires_record(self):
        p,r,m=fixture()
        with self.assertRaises(ValueError):
            Study(p,r).handoff("justification_second",["A1","A2"])
        packet=Study(p,r).handoff("justification_second",["A1","A2"],"V1")
        self.assertIn("SECRET-WARRANT",str(packet))
        self.assertIn("PRIVATE-PRODUCER-NARRATIVE",str(packet))
        self.assertIn("preliminary_review",packet)

    def test_historical_not_prospective(self):
        p,r,m=fixture()
        find(r,"R")["payload"]["temporal_status"]="prospective"
        self.assertTrue(any("historical evidence" in e for e in Study(p,r).validate()))

    def test_confirmatory_requires_commitment(self):
        p,r,m=fixture()
        r.append({"schema_version":VERSION,"study_id":"TEST","record_id":"J",
                  "package_refs":["P"],"kind":"judgement","run_ref":"R","payload":{
                      "decision":"test","material_reason":"test","regime":"confirmatory",
                      "exposed_to_results":True,"commitment_refs":[],"alternatives":[],
                      "grounds":"test","evidence_refs":["E"],"principle_refs":IDS}})
        self.assertTrue(any("no locked commitment" in e for e in Study(p,r).validate()))


    def test_commitment_exposure_chronology(self):
        p,r,m=fixture()
        p[0]["items"].append({"evidence_id":"LOCK","kind":"commitment",
          "description":"Test commitment", "provenance":{"status":"attested","authority":"host",
                "record_ref":"LOCK-EVENT","artifact_ref":"lock"}})
        m["packages"]["P"]=digest(p[0])
        m["evidence"]["LOCK"]={"sha256":digest(p[0]["items"][-1]),"record_ref":"LOCK-EVENT","seq":8}
        for ident in ("V1","V2"):
            find(r,ident)["payload"]["snapshot_ref"]=snapshot_id(p)
            m["records"][ident]["sha256"]=digest(find(r,ident))
        j={"schema_version":VERSION,"study_id":"TEST","record_id":"J","package_refs":["P"],
           "kind":"judgement","run_ref":"R","payload":{"decision":"test","material_reason":"test",
            "regime":"confirmatory","exposed_to_results":True,"commitment_refs":["LOCK"],
            "alternatives":[],"grounds":"test","evidence_refs":["E"],"principle_refs":IDS}}
        r.append(j)
        m["records"]["J"]={"sha256":digest(j),"role":"analyst","context_ref":"CTX-R","seq":99,
                           "first_result_exposure_seq":7}
        self.assertTrue(any("before exposure" in e for e in Study(p,r,m).validate()))
        m["evidence"]["LOCK"]["seq"]=1
        self.assertEqual(Study(p,r,m).validate(),[])

    def test_review_loads_principles(self):
        p,r,m=fixture()
        find(r,"V")["payload"]["principle_refs"]=[]
        self.assertTrue(any("Reviewer did not load" in e for e in Study(p,r).validate()))

    def test_generic_across_domain_labels(self):
        for module in ("forecasting","nowcasting","structural_modelling","causal_econometrics",
                       "semi_structural_econometrics","report_writing"):
            with self.subTest(module=module):
                p,r,m=fixture()
                p[0]["module"]=module
                m["packages"]["P"]=digest(p[0])
                for ident in ("V1","V2"):
                    find(r,ident)["payload"]["snapshot_ref"]=snapshot_id(p)
                    m["records"][ident]["sha256"]=digest(find(r,ident))
                self.assertEqual(Study(p,r,m).validate("S1"),[])

if __name__=="__main__":
    unittest.main()
