# Local tokenization proxy — raw payload gains, cold context losses

## Scope

NOEMA's communication research originally reported exact UTF-8 application bytes, not model tokens. To add a bounded, reproducible tokenization measurement, the public [OpenAI tiktoken 0.12.0](https://github.com/openai/tiktoken/tree/0.12.0) package ([MIT license](https://github.com/openai/tiktoken/blob/0.12.0/LICENSE)) was used locally with its documented `o200k_base` encoding. This is a byte-pair encoding **proxy**, not a measurement of any specific current model's input, output, chat-wrapper, reasoning, tool or billed tokens. No model was invoked and no private prompts or binary compressed inputs were tokenized.

The exact official CPython 3.12 x86-64 wheel SHA-256 was `edde1ec917dfd21c1f2f8046b86348b0f54a2c0547f68149d8600859598769ad`. Its six dependency wheels were individually pinned and hash-checked before an offline installation into an isolated local target; no global installation or model/API account was used. The exact [official encoding declaration](https://github.com/openai/tiktoken/blob/0.12.0/tiktoken_ext/openai_public.py) pins the public `o200k_base.tiktoken` asset SHA-256 `446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d` (3,613,922 bytes). Both package and asset pins were verified, with a prefilled explicit local cache. Measurement ran on Python 3.12.16 using `encode_ordinary` over each exact UTF-8 textual component separately, with no text normalization or special tokens. Every token sequence decoded back to exact original bytes; an audit guard rejected network operations and observed zero attempts during measurement.

Exact dependency wheel pins for this isolated Python 3.12 x86-64 environment (official PyPI file metadata; no source build):

| Wheel | SHA-256 |
|---|---|
| `regex-2025.11.3-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl` | `a12ab1f5c29b4e93db518f5e3872116b7e9b1646c9f9f426f777b50d44a09e8c` |
| `requests-2.32.5-py3-none-any.whl` | `2462f94637a34fd532264295e186976db0f5d453d1cdd31473c85a6a161affb6` |
| `urllib3-2.5.0-py3-none-any.whl` | `e6b01673c0fa6a13e374b50871808eb3bf7046c4b125b216f6bf1cc604cff0dc` |
| `certifi-2025.10.5-py3-none-any.whl` | `0f212c2744a9bb6de0c56639a6f68afe01ecd92d91f14ae897c4fe7bbeeef0de` |
| `charset_normalizer-3.4.4-py3-none-any.whl` | `7a32c560861a02ff789ad905a2fe94e3f840803362c84fecf1851cb4cf3dc37f` |
| `idna-3.11-py3-none-any.whl` | `771a87f49d9defaf64091e6e6fe9c18d4833f140bd19464795bc32d966ca37ea` |

The input contract and corpus were frozen before execution. These are existing public-source typed reports. Full matching explicit attribution is required between native and ordinary bound JSON. The earlier real model JSON/English messages did not carry that exact bound attribution; they are not silently substituted into this comparison. There is no equivalent full-attribution English carrier in this selected corpus and hence no new English token comparison. Earlier actual full-application English/JSON byte findings remain unchanged.

## Real010: exact public cross-project report intake

The existing [public Library archive](https://github.com/e-gnatakis/LibraryOfAlexandriAI/tree/7cf1ae2b60ef8ba96c0974d560eb96f2ab73eab4/experiments/noema-cnf-bridge) and [actual local data-plane study](real-data-plane-010.md) supply the equivalent native row and compact ordinary bound JSON texts, plus their actual complete typed direct or framed inputs. For framed arms the capability and exact delivery are distinct counted text components. For direct arms the context files and payload are counted separately, under their existing file-separated premise. Neither measured transport is an actual model prompt.

| Exact text / workflow | Native bytes | Named JSON bytes | Native proxy tokens | Named JSON proxy tokens |
|---|---:|---:|---:|---:|
| Raw equivalent payload only | 1,392 | 3,903 | **645** | 1,304 |
| Full framed cold: adaptive native / ordinary-only named | 6,791 | 7,272 | 2,748 | **2,628** |
| Direct typed: required context plus payload | 5,803 | 6,554 | 2,342 | **2,338** |

Raw native payload uses **50.54% fewer proxy tokens**. Cold framed native uses **4.57% more**, and direct native **0.17% more**, despite smaller raw byte totals. A shorter raw carrier does not guarantee a shorter tokenized full text transfer. Direct validation does not include selector capability or receipt framing; it remains a separate interface. All these exact typed records/attribution and raw-report comparisons matched in the prior actual local workflow; this measurement did not rerun AXIOM or a model.

The same task-specific public-data decision view (975 bytes) has 241 proxy tokens, versus 1,331 for the full normalized archive (4,013 bytes). The deterministic triage answer (1,044 bytes) has 256. The view is **not the equivalent full record**; it is sufficient for that fixed task only. The complete checked data remains retained. The model prompt was never sent in Real010 and was not tokenized here. Actual model invocations remain zero.

## Real008: nine exact equivalent-bound machine comparisons

The prior [actual row-reuse study](../row-schema-01/real-reuse-008.md) preserved original native sender payloads. Its later [offline machine transport comparisons](README.md#offline-replay-of-actual-earlier-messages) paired those exact native payloads with newly deterministic named bound JSON having the identical typed reports and explicit attribution. The ordinary alternative package was reconstructed to the original exact candidate digest, received and checked for the same normalized result. It is not the original historical model JSON response.

| Actual native sender scope | Native raw payload proxy tokens | New equivalent named payload proxy tokens |
|---|---:|---:|
| Source boundaries | 585 | 1,259 |
| Proof diagnostics | 576 | 1,259 |
| Witness and proof | 609 | 1,303 |
| Total | **1,770** | 3,821 |

Those raw payloads are not complete prompts. The exact capability plus delivery text for all nine cold/partial/warm machine cases gives the following content-only tokenization proxy (same cache declaration for both carriers in each case):

| Source task / exact installed context | Native proxy tokens | Equivalent named JSON proxy tokens |
|---|---:|---:|
| Source boundaries / cold | 2,844 | **2,789** |
| Source boundaries / manifest only | 1,653 | **1,598** |
| Source boundaries / warm | **1,123** | 1,691 |
| Proof diagnostics / cold | 2,849 | **2,805** |
| Proof diagnostics / manifest only | 1,651 | **1,607** |
| Proof diagnostics / warm | **1,112** | 1,690 |
| Witness and proof / cold | 2,906 | **2,867** |
| Witness and proof / manifest only | 1,693 | **1,654** |
| Witness and proof / warm | **1,144** | 1,735 |

Native payload becomes much smaller, but the complete text carrier loses all six cold/manifest-only comparisons and wins the three warm ones. The warm state is an explicit byte-verified cache, not presumed free context. The nine scenario sums are 16,975 and 18,436 respectively; these are not a sequential traffic forecast or model-inference comparison. In the actual earlier full model-application trials, native prompt/reply byte totals could be worse than ordinary JSON/English even with reused schema. No token count for those private prompts or unmatched historical carriers is claimed here.

## Reproduction on public source text

Use the exact isolated verified wheel and encoding cache described above. The public reproduction commands in [Real010](real-data-plane-010.md#reproduce-the-public-data-plane-and-byte-measurements) create `SOURCE` and `OUT` with exact public inputs and byte-checked received outputs. With `PYTHONPATH` pointing to the isolated package directory and `TIKTOKEN_CACHE_DIR` to the verified prefilled encoding cache, this short local check reproduces the four public full-text counts. The SHA-1 cache key is only a filename; provenance is checked using the official SHA-256.

```sh
python - <<'PY'
import hashlib, os
from pathlib import Path
import tiktoken
from importlib.metadata import version
assert version('tiktoken') == '0.12.0'
url = 'https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken'
asset = Path(os.environ['TIKTOKEN_CACHE_DIR']) / hashlib.sha1(url.encode()).hexdigest()
assert hashlib.sha256(asset.read_bytes()).hexdigest() == '446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d'
enc = tiktoken.get_encoding('o200k_base')
src, out = Path(os.environ['SOURCE']), Path(os.environ['OUT'])
cases = {'adaptive':[out/'adaptive.cap',out/'adaptive.delivery'],
         'named':[out/'named.cap',out/'named.delivery'],
         'direct-native':[src/'manifest.json',src/'prior.sx',src/'schema.sx',src/'wire.sx'],
         'direct-named':[src/'manifest.json',out/'compact.json']}
for name, files in cases.items():
    blobs = [p.read_bytes() for p in files]
    tokens = [enc.encode_ordinary(b.decode('utf-8')) for b in blobs]
    assert [enc.decode_bytes(t) for t in tokens] == blobs
    print(name, sum(map(len, blobs)), sum(map(len, tokens)))
PY
```

This abbreviated reproduction requires the verified cache already present; the audited experiment additionally enforced the network audit guard and exact source/package hashes. Do not fetch a model, upload source text, or send an API request to compute proxy tokens.

**Efficiency decision:** use the measured full cost of the real channel and context, not raw payload size alone. An exact shared installed context can make native row smaller in this bounded proxy; cold setup and ordinary named JSON remain competitive, and common compression can reverse even byte wins. Keep deterministic work out of model calls where possible. General model-token savings, provider billing, interoperability across model internals, and latent/trained language efficiency remain unestablished research questions.

For actual natural English and ordinary JSON rather than same-bound row packages, the separate [Real007 natural-format proxy 013](../discourse-05/real-natural-token-proxy-013.md) preserves the older real matched source task: all54/54 exact common fields but native full owner-sanitized visible proxy6,842 vs named JSON4,217 and natural English3,648. This is a different representation and corpus, not evidence of full bound-attribution equality or actual model tokens.
