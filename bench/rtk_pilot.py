"""Measure direct commands and their opt-in RTK equivalents for Atlas AC-02."""

import argparse
from contextlib import nullcontext
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time


ROOT = Path(__file__).resolve().parents[1]
RTK_VERSION = "rtk 1.3.0"
# Digest of rtk extracted from the verified macOS arm64 release archive.
RTK_SHA256 = "8bb7c5b5c51f95a88195f0fd5480940ff917a3049331459c87651a61fcf0cf90"

FAILURE_TEST = "test_expected_value"
FAILURE_MESSAGE = "intentional RTK pilot failure"
BUILD_FILES = {
    "Makefile": (
        "CFLAGS = -Wall -Wextra -v\n"
        "libpilot.a: sum.o product.o\n"
        "\t$(AR) rcs $@ sum.o product.o\n"
    ),
    "sum.c": "int sum(int a, int b) { return a + b; }\n",
    "product.c": "int product(int a, int b) { return a * b; }\n",
}


def isolated_env(workspace):
    env = {
        "PATH": os.environ.get("PATH", os.defpath),
        "LC_ALL": "C",
        "TERM": "dumb",
        "NO_COLOR": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    for name, folder in {
        "HOME": "home", "XDG_CONFIG_HOME": "config", "XDG_CACHE_HOME": "cache",
        "XDG_DATA_HOME": "data", "TMPDIR": "tmp",
    }.items():
        path = workspace / folder
        path.mkdir()
        env[name] = str(path)
    return env


def run(argv, cwd, env, log=None):
    start = time.monotonic()
    result = subprocess.run(
        argv, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        timeout=180,
    )
    seconds = round(time.monotonic() - start, 3)
    if log is not None:
        log.write_bytes(result.stdout)
    return result, {
        "exit_code": result.returncode, "bytes": len(result.stdout), "seconds": seconds,
    }


def same_failure(baseline, candidate):
    # unittest's runtime varies independently of the diagnostic contents.
    timing = rb"(?m)^Ran 1 test in [0-9.]+s$"
    return re.sub(timing, b"Ran 1 test", baseline) == re.sub(timing, b"Ran 1 test", candidate)


def recover_failure(rtk, direct, wrapped, workspace, env, log):
    summary_identifies_test = FAILURE_TEST.encode() in wrapped
    if same_failure(direct, wrapped):
        return {
            "via": "wrapped output", "summary_identifies_test": True,
            "failing_test": FAILURE_TEST, "full_match": True,
        }
    hint = re.search(rb"\[full output: rtk recall ([0-9a-f]+)\]", wrapped)
    if not hint:
        return {"via": None, "summary_identifies_test": summary_identifies_test, "full_match": False}
    recall_id = hint[1].decode("ascii")
    result, metrics = run([rtk, "recall", "--full", recall_id], workspace, env, log)
    full_match = result.returncode == 0 and same_failure(direct, result.stdout)
    return {
        "via": "rtk recall --full", "summary_identifies_test": summary_identifies_test,
        "failing_test": FAILURE_TEST if full_match or summary_identifies_test else None,
        "recall_id": recall_id, "recall": metrics, "full_match": full_match,
    }


def measure(workspace, env, rtk, keep_logs):
    fixtures = workspace / "fixtures"
    fixtures.mkdir()
    (fixtures / "test_pilot_failure.py").write_text(
        "import unittest\n\n"
        "class PilotFailure(unittest.TestCase):\n"
        f"    def {FAILURE_TEST}(self):\n"
        f"        self.assertEqual(2 + 2, 5, {FAILURE_MESSAGE!r})\n",
        encoding="utf-8",
    )
    for name, contents in BUILD_FILES.items():
        (fixtures / name).write_text(contents, encoding="utf-8")

    cases = {
        "passing_suite": (ROOT, [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], "test", 0),
        "intentional_failure": (fixtures, [sys.executable, "-m", "unittest", "-v", "test_pilot_failure"], "test", 1),
        "verbose_build": (fixtures, ["make"], "summary", 0),
    }
    report = {"cases": {}, "rtk_version": RTK_VERSION if rtk else None}
    totals = {"direct": 0, "rtk": 0} if rtk else {"direct": 0}
    valid = True
    parity = False
    for name, (cwd, argv, wrapper, expected) in cases.items():
        entries = {"command": argv, "cwd": str(cwd), "expected_exit_code": expected}
        modes = {"direct": argv}
        if rtk:
            modes["rtk"] = [str(rtk), wrapper, "--", *argv]
            entries["rtk_command"] = modes["rtk"]
        for mode, command in modes.items():
            log = workspace / f"{name}.{mode}.log" if keep_logs else None
            result, metrics = run(command, cwd, env, log)
            entries[mode] = metrics
            totals[mode] += metrics["bytes"]
            valid &= result.returncode == expected
            if name == "passing_suite" and mode == "direct":
                count = re.search(rb"(?m)^Ran ([0-9]+) tests? in ", result.stdout)
                metrics["tests_run"] = int(count[1]) if count else 0
                valid &= metrics["tests_run"] > 0
            if name == "verbose_build":
                archive = fixtures / "libpilot.a"
                metrics["artifact_verified"] = False
                if result.returncode == 0 and archive.is_file():
                    listing, _ = run(["ar", "t", archive.name], cwd, env)
                    members = [line for line in listing.stdout.splitlines() if line.endswith(b".o")]
                    metrics["artifact_verified"] = listing.returncode == 0 and members == [b"sum.o", b"product.o"]
                valid &= metrics["artifact_verified"]
                for product in (archive, fixtures / "sum.o", fixtures / "product.o"):
                    product.unlink(missing_ok=True)
            if name == "intentional_failure" and mode == "direct":
                direct_failure = result.stdout
                valid &= all(marker in direct_failure for marker in (
                    FAILURE_TEST.encode(), b"Traceback (most recent call last):",
                    b"AssertionError: 4 != 5", FAILURE_MESSAGE.encode(),
                ))
            if name == "intentional_failure" and mode == "rtk":
                log = workspace / "intentional_failure.recalled.log" if keep_logs else None
                entries["diagnostics"] = recover_failure(rtk, direct_failure, result.stdout, workspace, env, log)
                parity = entries["diagnostics"]["full_match"]
        report["cases"][name] = entries

    report["terminal_bytes"] = totals
    report["pilot_result"] = ("PASS" if valid else "FAIL") if rtk else "NOT RUN (direct only)"
    report["adoption_decision"] = None
    if rtk:
        report["rtk_binary_sha256"] = RTK_SHA256
        report["diagnostic_parity"] = parity
        report["reduction_percent"] = round(100 * (1 - totals["rtk"] / totals["direct"]), 2)
        meets_threshold = 4 * totals["rtk"] <= 3 * totals["direct"]
        report["adoption_decision"] = "THRESHOLD MET" if valid and parity and meets_threshold else "KEEP OPT-IN"
        gain, _ = run([rtk, "gain", "--format", "json"], workspace, env)
        report["rtk_token_estimates"] = json.loads(gain.stdout)["summary"] if gain.returncode == 0 else None
    if keep_logs:
        report["logs"] = str(workspace)
    print(json.dumps(report, indent=2))
    return 0 if valid else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--rtk", type=Path, help="path to the verified RTK OSS v1.3.0 macOS arm64 binary")
    mode.add_argument("--direct", action="store_true", help="run the unfiltered baseline independently")
    parser.add_argument("--keep-logs", action="store_true", help="retain raw logs and isolated RTK state in temporary storage")
    args = parser.parse_args()

    rtk = args.rtk.resolve() if args.rtk else None
    if rtk and (not rtk.is_file() or not os.access(rtk, os.X_OK)):
        parser.error("RTK binary is unavailable or not executable. For the baseline, use --direct.")
    if rtk and hashlib.sha256(rtk.read_bytes()).hexdigest() != RTK_SHA256:
        parser.error("RTK binary does not match the pinned release. For the baseline, use --direct.")

    storage = (
        nullcontext(tempfile.mkdtemp(prefix="atlas-rtk-pilot-")) if args.keep_logs
        else tempfile.TemporaryDirectory(prefix="atlas-rtk-pilot-")
    )
    with storage as directory:
        workspace = Path(directory).resolve()
        if args.keep_logs:
            print(f"Pilot logs and isolated state: {workspace}", file=sys.stderr)
        env = isolated_env(workspace)
        try:
            if rtk:
                version, _ = run([rtk, "--version"], workspace, env)
                if version.returncode or version.stdout.decode().strip() != RTK_VERSION:
                    parser.error("RTK version check failed. For the baseline, use --direct.")
            return measure(workspace, env, rtk, args.keep_logs)
        except (OSError, subprocess.TimeoutExpired) as error:
            parser.exit(2, f"Pilot could not complete: {error}\n")


if __name__ == "__main__":
    sys.exit(main())
