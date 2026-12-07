"""Command-line entrypoint; no LLM, network, estimation or orchestration."""
import argparse
import json
import sys
from .core import Study, check_registry, select_principles, digest, load_json

def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m meta_skill")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check-contracts", help="Validate schema definitions and registry")
    select = sub.add_parser("select", help="Load candidate principles before judgement")
    select.add_argument("claim_types", nargs="+")
    dg = sub.add_parser("digest", help="Canonical JSON SHA-256 for external host")
    dg.add_argument("file")
    for name in ("validate", "handoff"):
        p = sub.add_parser(name)
        p.add_argument("study", help="External study directory (evidence/ and analysis/)")
        p.add_argument("--trusted-manifest", help="Externally protected, authenticated manifest")
        if name == "validate":
            p.add_argument("--final-synthesis")
        else:
            p.add_argument("--stage", choices=["evidence_first","justification_second"], required=True)
            p.add_argument("--arguments", nargs="+", required=True)
            p.add_argument("--packages", nargs="+")
            p.add_argument("--preliminary")
    args = parser.parse_args(argv)
    try:
        if args.command == "check-contracts":
            out = {"valid": True, "principles": check_registry(),
                   "scope": "Schema and registry structure only"}
        elif args.command == "select":
            out = select_principles(args.claim_types)
        elif args.command == "digest":
            out = {"sha256": digest(load_json(args.file))}
        else:
            study = Study.from_dir(args.study, args.trusted_manifest)
            if args.command == "validate":
                errors = study.validate(args.final_synthesis)
                out = {"valid": not errors, "errors": errors,
                       "manifest_checked": args.trusted_manifest is not None,
                       "scope": "Contract checks only; external authentication, isolation and scientific validity not established"}
            else:
                out = study.handoff(args.stage,args.arguments,args.preliminary,args.packages)
        print(json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False))
        return 1 if out.get("valid") is False else 0
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(json.dumps({"valid": False, "error": str(error)}), file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
