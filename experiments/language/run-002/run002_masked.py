"""Generate the Run 002 masked candidate separately from Packet Freeze 001."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

from run002_trials import build_trials, _json_text

ROOT = Path(__file__).resolve().parent
ORIGINAL = "61c9311cedff8b87ffec1774cc68291fdd4708c4bbe8e1880eae27d2fcd768fb"
FROZEN_GOLD = "3b61609aa1a0bbb191cea34a98c4ee84e396b6c5fb0b8572819ce11a72c480db"
CORPUS = "d2fb80a530780c10e749fa175584d6624911a48e75eb9ce25906f7e21e071cf5"


def packet_bytes(rows):
    return "".join(_json_text(row) + "\n" for row in rows).encode("utf-8")


def check_labels(packets, labels):
    """Check exact case-sensitive tokens. SX act a1 is distinct from case A1."""
    tokens = re.compile(r"(?<![A-Za-z0-9])(?:" + "|".join(map(re.escape, sorted(labels))) +
                        r")(?![A-Za-z0-9])")
    for packet in packets:
        if set(packet) != {"trial_id", "instruction", "message"}:
            raise ValueError("unexpected decoder field")
        if any(tokens.search(value) for value in packet.values()):
            raise ValueError("case label in decoder packet")


def masked_trials():
    corpus = json.loads((ROOT / "representations-0.1.json").read_text(encoding="utf-8"))
    gold = json.loads((ROOT / "gold-targets-0.1.json").read_text(encoding="utf-8"))
    original, key, meta = build_trials(corpus, gold, ROOT, repeats=1, seed=20261217)
    if (sha256(packet_bytes(original)).hexdigest() != ORIGINAL
            or meta["frozen_gold_sha256"] != FROZEN_GOLD
            or meta["representation_corpus_sha256"] != CORPUS):
        raise ValueError("Packet Freeze 001 inputs have changed")

    packets, private = [], []
    for index, (packet, row) in enumerate(zip(original, key, strict=True), 1):
        if packet["trial_id"] != row["trial_id"]:
            raise ValueError("packet and key are misaligned")
        # A distinct namespace also prevents mixing unchanged English/JSON trials.
        tid = f"R2M{index:05d}"
        message = packet["message"]
        if row["representation"] == "noema_sx_0_2":
            header = f"(message {row['case_id']})"
            if message.count(header) != 1:
                raise ValueError("unexpected SX message header")
            message = message.replace(header, f"(message {tid})", 1)
        packets.append(dict(packet, trial_id=tid, message=message))
        private.append(dict(row, trial_id=tid))

    check_labels(packets, {row["case_id"] for row in key})
    info = dict(meta, packet_set_sha256=sha256(packet_bytes(packets)).hexdigest(),
                packet_revision="run002-masked-candidate-001",
                source_packet_set_sha256=ORIGINAL)
    return packets, private, info


def write_candidate(directory):
    packets, key, info = masked_trials()
    directory.mkdir(mode=0o700, parents=True, exist_ok=False)
    operator, private = directory / "operator", directory / "private"
    operator.mkdir()
    private.mkdir(mode=0o700)
    (operator / "decoder_packets.jsonl").write_bytes(packet_bytes(packets))
    (operator / "trial_metadata.json").write_text(_json_text(info) + "\n", encoding="utf-8")
    (private / "answer_key.json").write_text(
        _json_text({"metadata": info, "trials": key}) + "\n", encoding="utf-8")
    return info


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path, help="new directory only")
    print(_json_text(write_candidate(parser.parse_args().output_dir)))
