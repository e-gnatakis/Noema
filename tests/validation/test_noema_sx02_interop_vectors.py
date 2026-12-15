import base64
import json
import unittest
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from tools.noema_sx02_auth import ParticipantAuthError, _canonical, signing_bytes


class ParticipantAuthInteropVectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        vector_path = (Path(__file__).resolve().parents[2] /
                       "tests" / "interop" / "vectors" /
                       "noema-participant-auth-0.1.json")
        cls.vector = json.loads(vector_path.read_text(encoding="utf-8"))

    def message(self):
        vector = self.vector
        return signing_bytes(vector["context"], vector["event"])

    def test_python_signing_bytes_match_published_vector(self):
        expected = self.vector["expected"]
        message = self.message()
        self.assertEqual(message.hex(), expected["signing_bytes_hex"])

    def test_python_ed25519_verifies_published_vector_signature(self):
        expected = self.vector["expected"]
        public = base64.b64decode(expected["public_key_base64"], validate=True)
        signature = base64.b64decode(expected["signature_base64"], validate=True)
        Ed25519PublicKey.from_public_bytes(public).verify(signature, self.message())


    @classmethod
    def load_boundaries(cls):
        path = (Path(__file__).resolve().parents[2] /
                "tests" / "interop" / "vectors" /
                "noema-canonicalization-boundaries-0.1.json")
        return json.loads(path.read_text(encoding="utf-8"))

    def test_shared_accepted_canonicalization_boundaries(self):
        for case in self.load_boundaries()["accepted"]:
            with self.subTest(case=case["name"]):
                self.assertEqual(_canonical(case["value"]), case["canonical"])

    def test_shared_rejected_canonicalization_boundaries(self):
        for case in self.load_boundaries()["rejected"]:
            with self.subTest(case=case["name"]):
                with self.assertRaises(ParticipantAuthError):
                    _canonical(case["value"])

    def test_non_string_object_keys_are_rejected(self):
        with self.assertRaisesRegex(ParticipantAuthError, "keys must be strings"):
            _canonical({1: "not-json-object-key"})

    def test_tuple_and_unsupported_types_are_rejected(self):
        with self.assertRaisesRegex(ParticipantAuthError, "unsupported canonical value"):
            _canonical((1, 2))

    def test_surrogate_object_keys_are_rejected(self):
        with self.assertRaisesRegex(ParticipantAuthError, "surrogate code points"):
            _canonical({chr(0xD800): "invalid key"})

    def test_signing_bytes_reject_auth_envelope_and_empty_context(self):
        with self.assertRaisesRegex(ParticipantAuthError, "auth envelope"):
            signing_bytes("ctx", {"event_id": "x", "auth": {}})
        with self.assertRaisesRegex(ParticipantAuthError, "context must be a non-empty string"):
            signing_bytes("", {"event_id": "x"})


if __name__ == "__main__":
    unittest.main()
