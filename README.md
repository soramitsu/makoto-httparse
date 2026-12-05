# httparse for Makoto

A Kamotsu source library for the Iroha observer's HTTP/1 response reader. The caller owns the byte buffer and can locate the end of a header section as network reads arrive. Parsing returns the status, the body offset, the framing method, the declared length and the byte range of the media type.

The parser accepts HTTP/1.0 and HTTP/1.1 with CRLF lines, status codes 100–599 and up to 128 header fields. A response needs exactly one Content-Length or a single HTTP/1.1 chunked transfer coding. Content-Length fits a u64. Content-Encoding, when present, must be identity. The chunk-size reader accepts one to sixteen hexadecimal digits from an unextended size line. The caller reads the entity, checks its media type and enforces its own byte budget.

## Usage

Add this library as a path dependency in the consumer's Kamotsu.toml. Use `httparse::header_end(&bytes, start, used)` to find a complete header, then `httparse::response(&bytes, used)` to parse it. Use `httparse::chunk_size(&line, used)` with the hexadecimal digits preceding CRLF.

## Conformance

`kamotsu test --native` runs the library tests. The comparison uses the Rust version in Iroha's Cargo.lock and exercises common response syntax, including mixed-case headers, content-type offsets, incomplete inputs, field limits and chunk sizes.

```sh
python3 conformance/compare.py --kamotsu "$(command -v kamotsu)"
```

## License

[Apache License 2.0](LICENSE)

The parser uses the Kamotsu `http` package for status-line digits and HTTP field-name bytes. It admits response statuses 100 through 599.
