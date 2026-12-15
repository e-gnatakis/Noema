import base64
import json
import unittest
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from tools.noema_sx02_auth import signing_bytes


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


if __name__ == "__main__":
    unittest.main()
