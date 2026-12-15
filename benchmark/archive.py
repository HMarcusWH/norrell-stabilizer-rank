"""Verify the two published campaigns or export Hunt's original inputs."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = "2e9950d86b0934a5fe04c27e5f5174c1060870cc"
# Each pair pins the Git tree (including modes) and the raw SHA256SUMS file.
CAMPAIGNS = {
    "round 1": (
        "63fde2a790bc26e31521e46d84050dbecd4842c1",
        "f59b180d4f88fbded081c1239bd9aca023a10f4b90fc52d249e28bff7d8d82d6",
    ),
    "round 2": (
        "d303f6920ec723b570fff411f5005e8590cae8bf",
        "bc511059307409bd9068fe2d40a4438b9d0fa88b5cd81368b2e3745ebdae8101",
    ),
}
HUNT = Path("round 1/inputs/norrell-product-stabilizer-rank-v1")
HUNT_SUMS = "52d72d03fa5e2b01a7ee201716c5b25e52f7dc168e99df5b97195cfa86123365"


def _git(root, *args):
    result = subprocess.run(
        ["git", "--no-optional-locks", *args], cwd=root, capture_output=True, text=True
    )
    if result.returncode:
        raise ValueError(f"Git check failed. Use a full checkout. {result.stderr.strip()}")
    return result.stdout.strip()


def _verify_files(folder, digest, manifest="SHA256SUMS"):
    """Only trust paths after authenticating the published manifest itself."""
    data = (folder / manifest).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Changed manifest: {folder / manifest}")
    expected = {manifest: digest}
    for line in data.decode().splitlines():
        checksum, name = line.split("  ", 1)
        expected[name] = checksum
    if folder.is_symlink():
        raise ValueError(f"Unexpected symlink: {folder}")
    for path in folder.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink: {path}")
        if path.is_dir():
            continue
        checksum = expected.pop(path.relative_to(folder).as_posix(), None)
        if not checksum or not path.is_file():
            raise ValueError(f"Unexpected file: {path}")
        # All files in the original trees have Git mode 100644.
        if os.name == "posix" and path.stat().st_mode & 0o100:
            raise ValueError(f"Unexpected executable mode: {path}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
            raise ValueError(f"Changed file: {path}")
    if expected:
        raise ValueError(f"Missing file: {folder / next(iter(expected))}")


def check(root=ROOT):
    for name, (tree, digest) in CAMPAIGNS.items():
        for ref in (SNAPSHOT, "HEAD"):
            if _git(root, "rev-parse", "--verify", f"{ref}:{name}") != tree:
                raise ValueError(f"Changed Git tree: {ref}:{name}")
        _verify_files(root / name, digest)
    staged = _git(root, "diff", "--cached", "--name-only", SNAPSHOT, "--", *CAMPAIGNS)
    if staged:
        raise ValueError(f"Staged archive changes: {staged}")
    _verify_files(root / HUNT, HUNT_SUMS, "SHA256SUMS.txt")


def export(destination, root=ROOT):
    """Export a new, standalone directory containing only Hunt's 15 files."""
    target = destination.resolve()
    for name in (*CAMPAIGNS, ".git"):
        protected = (root / name).resolve()
        if target == protected or protected in target.parents:
            raise ValueError(f"Protected destination: {target}")
    if destination.is_symlink() or target.exists():
        raise ValueError(f"Destination must be new: {destination}")
    check(root)
    shutil.copytree(root / HUNT, target)
    _verify_files(target, HUNT_SUMS, "SHA256SUMS.txt")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="check the published commit, HEAD, index and files")
    commands.add_parser("export", help="copy verified Hunt inputs").add_argument(
        "destination", type=Path, metavar="DEST"
    )
    args = parser.parse_args()
    try:
        if args.command == "check":
            check()
            print("Verified Round 1, Round 2 and Hunt v1.")
        else:
            export(args.destination)
            print(f"Verified and exported Hunt v1 to {args.destination}")
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Archive check failed: {exc}\n")


if __name__ == "__main__":
    main()
