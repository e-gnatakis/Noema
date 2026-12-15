import assert from "node:assert/strict";
import { createHash, createPublicKey, verify } from "node:crypto";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const boundaries = JSON.parse(readFileSync(
  join(here, "vectors", "noema-canonicalization-boundaries-0.1.json"), "utf8"));
const vector = JSON.parse(readFileSync(
  join(here, "vectors", "noema-participant-auth-0.1.json"), "utf8"));

function canonical(value) {
  if (value === null) return "null";
  if (value === true) return "true";
  if (value === false) return "false";
  if (typeof value === "number") {
    assert.ok(Number.isSafeInteger(value), "only safe integers are supported");
    return String(value);
  }
  if (typeof value === "string") {
    for (const character of value) {
      if (character.length === 1) {
        const code = character.charCodeAt(0);
        assert.ok(code < 0xd800 || code > 0xdfff, "lone surrogate code point");
      }
    }
    return JSON.stringify(value);
  }
  if (Array.isArray(value)) {
    return "[" + value.map(canonical).join(",") + "]";
  }
  assert.equal(typeof value, "object", "unsupported canonical value");
  const keys = Object.keys(value).sort();
  return "{" + keys.map(key => canonical(key) + ":" + canonical(value[key])).join(",") + "}";
}

for (const testCase of boundaries.accepted) {
  assert.equal(canonical(testCase.value), testCase.canonical,
    `canonical boundary mismatch: ${testCase.name}`);
}
for (const testCase of boundaries.rejected) {
  assert.throws(() => canonical(testCase.value),
    `expected canonical rejection: ${testCase.name}`);
}
assert.throws(() => canonical([undefined]), "undefined array entries are not JSON values");
assert.throws(() => canonical({ "𐀀": "astral", "\ud800": "lone surrogate key" }),
  "lone surrogate object keys are rejected");

const envelope = {
  profile: vector.profile,
  context: vector.context,
  event: vector.event,
};
const domain = Buffer.from("NOEMA-PARTICIPANT-AUTH/0.1\0", "utf8");
const message = Buffer.concat([domain, Buffer.from(canonical(envelope), "utf8")]);
const expected = vector.expected;

assert.equal(message.toString("hex"), expected.signing_bytes_hex,
  "canonical signing bytes differ from the published vector");
assert.equal(createHash("sha256").update(message).digest("hex"),
  expected.signing_bytes_sha256, "signing-byte digest differs from vector");

const spkiPrefix = Buffer.from("302a300506032b6570032100", "hex");
const publicKey = createPublicKey({
  key: Buffer.concat([spkiPrefix, Buffer.from(expected.public_key_base64, "base64")]),
  format: "der",
  type: "spki",
});
assert.equal(verify(null, message, publicKey,
  Buffer.from(expected.signature_base64, "base64")), true,
  "Ed25519 signature verification failed");

process.stdout.write("NOEMA participant-auth 0.1 vector: canonical bytes and Ed25519 signature verified\n");
