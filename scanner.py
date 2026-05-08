import argparse
import json
import socket
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from typing import Optional


@dataclass(frozen=True)
class ScanResult:
    port: int
    is_open: bool
    service: str
    banner: str


def parse_port_range(port_range: str) -> tuple[int, int]:
    try:
        start_text, end_text = port_range.split("-", maxsplit=1)
        start_port = int(start_text)
        end_port = int(end_text)
    except ValueError as exc:
        raise ValueError("Port range must be in the format START-END, e.g. 1-1024") from exc

    if start_port < 1 or end_port > 65535 or start_port > end_port:
        raise ValueError("Invalid port range. Use values between 1 and 65535 with START <= END.")

    return start_port, end_port


def resolve_service(port: int) -> str:
    try:
        return socket.getservbyport(port)
    except OSError:
        return "unknown"


def read_banner(sock: socket.socket, enable_banner: bool) -> str:
    if not enable_banner:
        return ""
    try:
        data = sock.recv(1024)
        if not data:
            return ""
        return data.decode(errors="replace").strip()
    except (socket.timeout, OSError):
        return ""


def scan_port(target: str, port: int, timeout: float, enable_banner: bool) -> ScanResult:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        try:
            sock.connect((target, port))
            service = resolve_service(port)
            banner = read_banner(sock, enable_banner)
            return ScanResult(port=port, is_open=True, service=service, banner=banner)
        except (ConnectionRefusedError, socket.timeout, OSError):
            return ScanResult(port=port, is_open=False, service="", banner="")


def run_scanner(
    target: str,
    start_port: int,
    end_port: int,
    timeout: float,
    workers: int,
    enable_banner: bool,
) -> list[ScanResult]:
    results: list[ScanResult] = []
    ports = range(start_port, end_port + 1)
    with ThreadPoolExecutor(max_workers=workers) as executor:
        future_to_port = {
            executor.submit(scan_port, target, port, timeout, enable_banner): port for port in ports
        }
        for future in as_completed(future_to_port):
            result = future.result()
            if result.is_open:
                results.append(result)
                banner_suffix = f" | banner: {result.banner}" if result.banner else ""
                print(f"Port {result.port} is open ({result.service}){banner_suffix}")
    return sorted(results, key=lambda item: item.port)


def write_json_output(path: str, results: list[ScanResult]) -> None:
    with open(path, "w", encoding="utf-8") as output_file:
        json.dump([asdict(result) for result in results], output_file, indent=2)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Simple multithreaded TCP port scanner")
    parser.add_argument("target", help="Target IPv4 address or hostname")
    parser.add_argument(
        "--ports",
        default="1-1024",
        help="Port range in START-END format (default: 1-1024)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=1.0,
        help="Socket timeout in seconds (default: 1.0)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=200,
        help="Number of concurrent scanning workers (default: 200)",
    )
    parser.add_argument(
        "--banner",
        action="store_true",
        help="Attempt banner grabbing on open ports",
    )
    parser.add_argument(
        "--json-output",
        default="",
        help="Optional file path to write open-port results as JSON",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.workers < 1:
        parser.error("--workers must be greater than 0")
    if args.timeout <= 0:
        parser.error("--timeout must be greater than 0")

    try:
        start_port, end_port = parse_port_range(args.ports)
    except ValueError as exc:
        parser.error(str(exc))

    started = time.perf_counter()
    print(f"Scanning {args.target} on ports {start_port}-{end_port} ...")
    open_ports = run_scanner(
        target=args.target,
        start_port=start_port,
        end_port=end_port,
        timeout=args.timeout,
        workers=args.workers,
        enable_banner=args.banner,
    )
    elapsed = time.perf_counter() - started

    if args.json_output:
        write_json_output(args.json_output, open_ports)
        print(f"Saved JSON report to {args.json_output}")

    print(f"Scan complete in {elapsed:.2f}s")
    print(f"Open ports found: {[result.port for result in open_ports]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())