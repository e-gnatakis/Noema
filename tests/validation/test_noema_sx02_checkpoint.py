import base64
import copy
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from tools.noema_sx02_checkpoint import (
    CHECKPOINT_SCHEMA, CheckpointError, sign_governance_checkpoint,
    verify_governance_history_checkpoint,
)
from tools.noema_sx02_governance import GOVERNANCE_SCHEMA, sign_governance_event
from tools.noema_sx02_registry import ZERO_HASH


def public_entry(key_id, private_key):
    public = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return {"key_id": key_id, "public_key": base64.b64encode(public).decode("ascii")}


class GovernanceCheckpointTests(unittest.TestCase):
    def setUp(self):
        self.context = "checkpoint-test"
        self.authorities = {f"g{i}": Ed25519PrivateKey.generate() for i in range(1, 3)}
        self.witnesses = {f"w{i}": Ed25519PrivateKey.generate() for i in range(1, 4)}
        self.genesis = {
            "authorities": [public_entry(k, v) for k, v in self.authorities.items()],
            "threshold": 2,
            "recovery_authorities": [public_entry(k, v) for k, v in self.authorities.items()],
            "recovery_threshold": 2,
        }
        self.witness_trust = {
            "authorities": [public_entry(k, v) for k, v in self.witnesses.items()],
            "threshold": 2,
        }
        self.history = {"schema": GOVERNANCE_SCHEMA, "context": self.context, "events": []}

    def append_rotation(self, history=None, event_id="rotate-1", payload_threshold=2):
        history = self.history if history is None else history
        event = {
            "event_id": event_id,
            "seq": len(history["events"]) + 1,
            "previous_hash": ZERO_HASH,
            "kind": "authority.rotate",
            "participant_id": "system",
            "payload": {
                "authorities": [public_entry(k, v) for k, v in self.authorities.items()],
                "threshold": payload_threshold,
            },
        }
        history["events"].append(sign_governance_event(self.context, event, self.authorities))
        return history

    def checkpoint(self, sequence=0, head_hash=ZERO_HASH, signers=None):
        signers = self.witnesses if signers is None else signers
        return sign_governance_checkpoint(self.context, sequence, head_hash, signers)

    def test_valid_genesis_checkpoint(self):
        result = verify_governance_history_checkpoint(
            self.history, self.context, self.genesis,
            self.checkpoint(), self.witness_trust)
        self.assertTrue(result["exact_head_pinned"])
        self.assertEqual(result["sequence"], 0)
        self.assertEqual(result["valid_witnesses"], ["w1", "w2", "w3"])

    def test_stale_history_prefix_rejected(self):
        checkpoint = self.checkpoint(sequence=1, head_hash="1" * 64)
        with self.assertRaisesRegex(CheckpointError, "stale or incomplete"):
            verify_governance_history_checkpoint(
                self.history, self.context, self.genesis, checkpoint, self.witness_trust)

    def test_stale_checkpoint_rejected_for_newer_history(self):
        self.append_rotation()
        checkpoint = self.checkpoint(sequence=0, head_hash=ZERO_HASH)
        with self.assertRaisesRegex(CheckpointError, "checkpoint is stale"):
            verify_governance_history_checkpoint(
                self.history, self.context, self.genesis, checkpoint, self.witness_trust)

    def test_divergent_head_with_same_sequence_rejected(self):
        self.append_rotation()
        checkpoint = self.checkpoint(sequence=1, head_hash="1" * 64)
        with self.assertRaisesRegex(CheckpointError, "head does not match"):
            verify_governance_history_checkpoint(
                self.history, self.context, self.genesis, checkpoint, self.witness_trust)

    def test_checkpoint_context_mismatch_rejected(self):
        checkpoint = sign_governance_checkpoint(
            "other-context", 0, ZERO_HASH, self.witnesses)
        with self.assertRaisesRegex(CheckpointError, "context mismatch"):
            verify_governance_history_checkpoint(
                self.history, self.context, self.genesis, checkpoint, self.witness_trust)

    def test_tampered_checkpoint_signature_rejected(self):
        checkpoint = self.checkpoint()
        checkpoint["head_hash"] = "1" * 64
        with self.assertRaisesRegex(CheckpointError, "invalid checkpoint signature"):
            verify_governance_history_checkpoint(
                self.history, self.context, self.genesis, checkpoint, self.witness_trust)

    def test_insufficient_witness_threshold_rejected(self):
        checkpoint = self.checkpoint(signers={"w1": self.witnesses["w1"]})
        with self.assertRaisesRegex(CheckpointError, "lacks witness threshold"):
            verify_governance_history_checkpoint(
                self.history, self.context, self.genesis, checkpoint, self.witness_trust)

    def test_unknown_witness_rejected(self):
        outsider = {"outsider": Ed25519PrivateKey.generate()}
        checkpoint = self.checkpoint(signers=outsider)
        with self.assertRaisesRegex(CheckpointError, "untrusted checkpoint witness"):
            verify_governance_history_checkpoint(
                self.history, self.context, self.genesis, checkpoint, self.witness_trust)

    def test_duplicate_witness_cannot_satisfy_threshold(self):
        checkpoint = self.checkpoint()
        checkpoint["auth"]["signatures"] = [checkpoint["auth"]["signatures"][0]] * 2
        with self.assertRaisesRegex(CheckpointError, "must be unique"):
            verify_governance_history_checkpoint(
                self.history, self.context, self.genesis, checkpoint, self.witness_trust)

    def test_invalid_sequence_type_rejected(self):
        checkpoint = self.checkpoint()
        checkpoint["sequence"] = True
        with self.assertRaisesRegex(CheckpointError, "non-negative integer"):
            verify_governance_history_checkpoint(
                self.history, self.context, self.genesis, checkpoint, self.witness_trust)


if __name__ == "__main__":
    unittest.main()
