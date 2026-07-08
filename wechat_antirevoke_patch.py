#!/usr/bin/env python3
import argparse
import hashlib
import shutil
from pathlib import Path

EXPECTED_SHA256 = "e476a594325da076ea83432aa131695f7314b2d663f2035b8fab63261440da9b"
DEFAULT_BINARY = Path("/tmp/wechat-antirevoke-work/squashfs-root/opt/wechat/wechat")

# Candidate 2: skip the dedicated revokemsg dispatch handler.
#
# VA 0x4a6f4dc calls the revokemsg predicate. If it returns true, the
# original code falls through into the revoke handler at 0x4d27780.
# This changes the following conditional branch into an unconditional jump
# to the next XML/sysmsg handler chain at 0x4a6f5c6.
PATCH_OFFSET = 0x4A6E4E3
ORIGINAL = bytes.fromhex("0f 84 dd 00 00 00")
PATCHED = bytes.fromhex("e9 de 00 00 00 90")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_bytes(path: Path) -> bytes:
    with path.open("rb") as f:
        f.seek(PATCH_OFFSET)
        return f.read(len(ORIGINAL))


def write_bytes(path: Path, data: bytes) -> None:
    with path.open("r+b") as f:
        f.seek(PATCH_OFFSET)
        f.write(data)


def backup_path(path: Path, override: Path | None = None) -> Path:
    return override if override is not None else path.with_name(path.name + ".orig")


def ensure_backup(path: Path, backup: Path) -> None:
    if backup.exists():
        digest = sha256(backup)
        if digest != EXPECTED_SHA256:
            raise SystemExit(
                f"backup refused: existing backup has unexpected sha256: {backup}"
            )
        print(f"backup: {backup} already exists")
        return

    if sha256(path) != EXPECTED_SHA256:
        raise SystemExit("backup refused: target is not the verified original binary")

    shutil.copy2(path, backup)
    print(f"backup created: {backup}")


def status(path: Path) -> str:
    current = read_bytes(path)
    if current == ORIGINAL:
        return "original"
    if current == PATCHED:
        return "patched"
    return f"unknown:{current.hex(' ')}"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Patch WeChat 4.1.1 Linux ELF anti-revoke candidate."
    )
    parser.add_argument(
        "action",
        choices=["status", "verify", "backup", "apply", "revert", "restore"],
    )
    parser.add_argument("binary", type=Path, nargs="?", default=DEFAULT_BINARY)
    parser.add_argument(
        "--backup",
        type=Path,
        default=None,
        help="backup path, default: <binary>.orig",
    )
    args = parser.parse_args()

    if not args.binary.is_file():
        raise SystemExit(f"not a file: {args.binary}")

    backup = backup_path(args.binary, args.backup)
    digest = sha256(args.binary)
    st = status(args.binary)
    print(f"path: {args.binary}")
    print(f"sha256: {digest}")
    print(f"offset: 0x{PATCH_OFFSET:x}")
    print(f"status: {st}")
    print(f"backup: {backup}")

    if args.action == "status":
        if backup.exists():
            print(f"backup sha256: {sha256(backup)}")
        else:
            print("backup status: missing")
        return 0

    if args.action == "verify":
        if digest != EXPECTED_SHA256 and st != "patched":
            raise SystemExit("verify failed: unexpected hash and not already patched")
        if st not in ("original", "patched"):
            raise SystemExit("verify failed: patch bytes do not match known states")
        if backup.exists() and sha256(backup) != EXPECTED_SHA256:
            raise SystemExit("verify failed: backup exists but is not original")
        return 0

    if args.action == "backup":
        ensure_backup(args.binary, backup)
        return 0

    if args.action == "apply":
        ensure_backup(args.binary, backup)
        digest = sha256(args.binary)
        st = status(args.binary)
        if digest != EXPECTED_SHA256:
            raise SystemExit("apply refused: unexpected original binary sha256")
        if st != "original":
            raise SystemExit("apply refused: target bytes are not original")
        write_bytes(args.binary, PATCHED)
        print(f"new status: {status(args.binary)}")
        print(f"new sha256: {sha256(args.binary)}")
        return 0

    if args.action == "revert":
        if st != "patched":
            raise SystemExit("revert refused: target bytes are not patched")
        write_bytes(args.binary, ORIGINAL)
        print(f"new status: {status(args.binary)}")
        print(f"new sha256: {sha256(args.binary)}")
        return 0

    if args.action == "restore":
        if not backup.is_file():
            raise SystemExit(f"restore refused: backup not found: {backup}")
        if sha256(backup) != EXPECTED_SHA256:
            raise SystemExit("restore refused: backup is not the verified original")
        shutil.copy2(backup, args.binary)
        print(f"restored from: {backup}")
        print(f"new status: {status(args.binary)}")
        print(f"new sha256: {sha256(args.binary)}")
        return 0

    raise SystemExit("unreachable")


if __name__ == "__main__":
    raise SystemExit(main())
