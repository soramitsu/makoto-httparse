"""Compare the checked Makoto and interpreter results with Rust httparse 1.10.1."""

import argparse
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent


def run(command, packet):
    return subprocess.check_output(command, input=packet, cwd=HERE).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kamotsu", required=True, type=Path)
    compiler = parser.parse_args().kamotsu.resolve()
    subprocess.run(["cargo", "build", "--locked", "--quiet"], cwd=HERE, check=True)
    subprocess.run([compiler, "build"], cwd=HERE, check=True)
    rust = [HERE / "target/debug/reference"]
    native = [HERE / "target/debug/http_probe"]
    interpreter = [compiler, "run"]
    fixed = b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nab"
    responses = [
        fixed, fixed[:-3],
        b"HTTP/1.0 404 Unknown\r\nContent-Length: 0\r\n\r\n",
        b"HTTP/1.1 201 Created\r\ncontent-length: 18446744073709551615\r\n\r\n",
        b"HTTP/1.1 200 OK\r\ncOnTent-tYpe:\t text/plain \t\r\nTransfer-Encoding: CHUNKED\r\n\r\n",
        b"HTTP/1.1 206 Partial\r\nX-Trace: trace\r\nContent-Type: application/norito\r\nContent-Length: 004\r\n\r\n",
        b"HTTP/1.1 nope\r\nContent-Length: 0\r\n\r\n",
        b"HTTP/1.1 200 OK\r\nBad Name: value\r\nContent-Length: 0\r\n\r\n",
        b"HTTP/1.1 200 OK\r\n" + b"X: v\r\n" * 127 + b"Content-Length: 0\r\n\r\n",
        b"HTTP/1.1 200 OK\r\n" + b"X: v\r\n" * 128 + b"Content-Length: 0\r\n\r\n",
    ]
    sizes = [b"0", b"F", b"aBc", b"0000000000000001", b"FFFFFFFFFFFFFFFF",
             b"10000000000000000", b"x2", b"-1"]
    cases = [b"H" + packet for packet in responses] + [b"C" + size for size in sizes]
    for index, case in enumerate(cases):
        expected = run(rust, case)
        for name, command in [("native", native), ("interpreter", interpreter)]:
            actual = run(command, case)
            if actual != expected:
                raise ValueError(f"{name} case {index}: expected {expected!r}, got {actual!r}")
    print(f"Makoto native and interpreter matched Rust httparse 1.10.1 on {len(cases)} cases.")


if __name__ == "__main__":
    main()
