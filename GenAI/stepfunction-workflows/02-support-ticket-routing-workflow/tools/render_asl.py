"""Fill ${...} placeholders in an ASL file for pasting into the Step Functions console.

Usage:  python3 tools/render_asl.py 02
Reads:  asl/stage-02.asl.json  and  ticket-lab.env (ACCOUNT_ID, REGION)
Writes: build/stage-02.filled.json
Offline only: no AWS calls.
"""
import json
import pathlib
import re
import sys

LAB = pathlib.Path(__file__).resolve().parent.parent
PLACEHOLDER = re.compile(r"\$\{([a-z_]+)\}")   # only ${name}; JSONata's $states / $count are untouched


def read_env(path):
    values = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            key, _, value = line.partition("=")
            values[key.strip()] = value.strip()
    return values


def build_values(env):
    account, region = env["ACCOUNT_ID"], env["REGION"]
    fn = f"arn:aws:lambda:{region}:{account}:function"
    return {
        "account_id": account,
        "region": region,
        "validate_batch_arn": f"{fn}:TktValidateBatch",
        "validate_ticket_arn": f"{fn}:TktValidateTicket",
    }


def render(stage):
    source = LAB / "asl" / f"stage-{stage}.asl.json"
    target = LAB / "build" / f"stage-{stage}.filled.json"
    values = build_values(read_env(LAB / "ticket-lab.env"))

    text = source.read_text()
    unknown = sorted({name for name in PLACEHOLDER.findall(text) if name not in values})
    if unknown:
        sys.exit(f"Unknown placeholders in {source.name}: {', '.join(unknown)}")

    filled = PLACEHOLDER.sub(lambda m: values[m.group(1)], text)
    json.loads(filled)                       # fails loudly if the result is not valid JSON

    target.parent.mkdir(exist_ok=True)
    target.write_text(filled)
    used = sorted(set(PLACEHOLDER.findall(text)))
    print(f"Wrote {target.relative_to(LAB)}  (filled: {', '.join(used) or 'none'})")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 tools/render_asl.py <stage number, e.g. 02>")
    render(sys.argv[1])
