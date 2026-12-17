# What the wire format buys

[Recommendation](README.md) · [Local measurements](results.md) · [Compatibility](protocol.md)

## Standards and implementations

- [JSON-RPC 2.0, sections 1 and 4–6](https://www.jsonrpc.org/specification) uses
  JSON values. IDs correlate replies. Notifications have no reply and a
  server may execute an RPC batch concurrently. Ichor owns commit order,
  [atomic edits](../../architecture/tooling/agent-interface.md#contract-conventions)
  and recovery. Encoding the same maps in CBOR needs a private mapping
  and compatible clients. A `jsonrpc` field alone cannot supply interop.
- [Bevy Remote](https://docs.rs/bevy_remote/latest/bevy_remote/) separates
  its JSON-RPC-based service from transport plugins. The [Language Server
  Protocol](https://microsoft.github.io/language-server-protocol/specifications/lsp/3.17/specification/#baseProtocol)
  frames JSON by byte length and supports [semantic token deltas](https://microsoft.github.io/language-server-protocol/specifications/lsp/3.17/specification/#textDocument_semanticTokens)
  against a previous result ID. A smaller update can keep a readable wire.
  Neither implementation establishes Ichor's transaction semantics.
- [RFC 8949, sections 3–5](https://www.rfc-editor.org/rfc/rfc8949.html#section-3)
  supplies binary numbers, arrays and maps. It has multiple ways to encode
  equivalent values. [Chromium's inspector codec](https://chromium.googlesource.com/deps/inspector_protocol/+/87e75896dcfcafda7869b0c9714db9b6cdc4c765/crdtp/cbor.h)
  chooses its own envelopes and numeric limits. A format name alone leaves
  the wire contract underspecified.
- [CBOR sequences, section 2](https://www.rfc-editor.org/rfc/rfc8742.html#section-2)
  concatenate self-delimiting items. A malformed item can spoil subsequent
  decoding and a missing final item can go unnoticed. Bound frames before
  allocating and check cursors even on a reliable local connection.

## Published sizes

The [Sourcemeta benchmark](https://benchmark.sourcemeta.com/) lists minified
JSON and uncompressed CBOR for two CircleCI examples. **Blank** grows from
14 to 18 bytes. **Matrix** shrinks from 95 to 72. Its CBOR encoder was
Python `cbor2` 5.2.0. The [authors' study](https://arxiv.org/abs/2201.03051)
measures space on documents. These counts exclude Ichor envelopes, IPC,
validation and display. The [proxy](method.md) measures those costs only
to the extent described there.

## Why the sample matters

The [pinned CBOR writer](https://github.com/nlohmann/json/blob/v3.12.0/single_include/nlohmann/json.hpp#L17513-L17537)
uses 32-bit floats when the value round-trips exactly and otherwise
writes 64 bits. A JSON `0.0` costs three bytes versus five in this CBOR
profile. Longer decimals can reverse that result. Both repeat text keys.
The proxy has many constant rotations and scales. Repeat with captured
numeric distributions before extrapolating. The allocation counts belong
to this library and tree representation.

[Next · Compare the same trace](method.md)
