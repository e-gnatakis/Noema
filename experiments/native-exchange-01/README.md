# Explicit version-aware native exchange

A caller can inspect any known native NOEMA-DISCOURSE /0.1–/0.5 message through a single command and supply the recipient's **declared** exact supported profiles. The default retains the source version. A lower version is used only when explicitly requested and the existing decoder's exact projection preserves the entire body, normalized semantics and state. No silent downgrade, automatic upgrade, latest-version guessing or lossy translation.

## Reproduce an actual Python-to-Node exchange

From the repository root with Python 3.12+ and Node.js 22+:

```sh
python - <<'PY'
import json
from pathlib import Path
b = json.loads(Path("experiments/native-exchange-01/author-cases.json").read_text())["base"]
Path("/tmp/noema-x-source.sx").write_text(b["wires"]["legacy5"], encoding="utf-8")
Path("/tmp/noema-x-capabilities.json").write_text(b["capabilities"]["only3"], encoding="utf-8")
PY
python experiments/native-exchange-01/native_exchange_cli.py inspect < /tmp/noema-x-source.sx
python experiments/native-exchange-01/native_exchange_cli.py prepare \
  --capabilities-file /tmp/noema-x-capabilities.json \
  --target-profile NOEMA-DISCOURSE/0.3 \
  < /tmp/noema-x-source.sx > /tmp/noema-x-receipt.json
python - <<'PY'
import json
from pathlib import Path
r = json.loads(Path("/tmp/noema-x-receipt.json").read_text())
Path("/tmp/noema-x-outgoing.sx").write_text(r["outgoing_wire"], encoding="utf-8")
PY
node experiments/native-exchange-01/native_exchange_receiver.mjs accept \
  --capabilities-file /tmp/noema-x-capabilities.json \
  < /tmp/noema-x-outgoing.sx > /tmp/noema-x-node.json
python experiments/native-exchange-01/native_exchange_cli.py accept \
  --capabilities-file /tmp/noema-x-capabilities.json \
  < /tmp/noema-x-outgoing.sx > /tmp/noema-x-python.json
cmp /tmp/noema-x-node.json /tmp/noema-x-python.json
python experiments/native-exchange-01/native_exchange_cli.py replay \
  --capabilities-file /tmp/noema-x-capabilities.json \
  --target-profile NOEMA-DISCOURSE/0.3 \
  --receipt-file /tmp/noema-x-receipt.json < /tmp/noema-x-source.sx > /tmp/noema-x-replay.json
cmp /tmp/noema-x-receipt.json /tmp/noema-x-replay.json
```

Actual executed demonstration: source and outgoing native wires are each 389 bytes, with the exact body retained and header /0.5→/0.3 only. Outgoing SHA-256 `f17d9b217085e7213a0a67bf34c5818b87e39833fd77b67ada8e50e64616894c`. Both recipient implementations emitted byte-identical 1,846-byte inspection results; the Python receipt replay was byte-identical (1,051 bytes). With the same /0.3-only declaration and omitted target, prepare fails TARGET_NOT_DECLARED instead of silently projecting. Unsupported richer statements fail LOSSY_PROJECTION when a requested lower profile cannot preserve them.

These are a local compatibility demonstration and **not communication-efficiency wins**. The receipt and capability context are additional bytes. No model calls, tokenizer measurement, provider superiority, truth or authorization is claimed.

## Boundaries

- The capability declaration is exact caller-supplied JSON bytes with a recipient label and supported-profile list; it is not authentication or automatic discovery.
- Python inspect, prepare, accept and replay use exact declared version dispatch. Node implements independent inspect and accept with the existing JS native decoders. Node is not represented as a separate projection sender.
- A compatibility receipt binds the source, outgoing wire, exact capability bytes and normalized/state digests. Replaying a receipt requires the actual original source and explicit target. Accepting an outgoing message does not establish source receipt lineage or identity.
- One fixed error code, nonzero exit and empty stdout for invalid/incompatible input. No URL fetch, paid service or external action. See [the exact specification](SPECIFICATION.md).

## Verification

The independent preimplementation fixture pins 23 public carriers, 253 exact outcomes (95 success, 158 expected errors), including 91 independent Node inspection/acceptance controls. It covers genuine legacy projection, feature-preserving lower versions, refusal of unsupported causal/stance/quantity constructs, Unicode distinctions, exact capability byte identity, no-default fallback, invalid types, error precedence and coherently altered receipt rejection. The original fixture SHA-256 is `fe19b05f67b2c4287d358704e6f40b2fdfac2d7ff972140f10f76d3f041eebc0`. No older codec edits.

```sh
python -m unittest discover -s experiments/native-exchange-01 -v
node --test experiments/native-exchange-01/test_native_exchange_receiver.mjs
```
