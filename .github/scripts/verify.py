"""Check a staged release before granting the publishing step a token."""
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def version(tag):
    require(re.fullmatch(r"v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", tag), "invalid tag")
    return tuple(map(int, tag[1:].split(".")))


def verify(root, tag, previous, temp):
    # Convert the pinned raw Ed25519 public key to SubjectPublicKeyInfo.
    pub = temp / "public.der"
    pub.write_bytes(bytes.fromhex("302a300506032b6570032100" + Path("market.pub").read_text()))
    sig = temp / "signature"

    def signed(file, signature):
        sig.write_bytes(bytes.fromhex(signature))
        subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-keyform", "DER",
                        "-inkey", pub, "-rawin", "-in", file, "-sigfile", sig],
                       stdout=subprocess.DEVNULL, check=True)

    require(not root.is_symlink() and all(f.is_file() and not f.is_symlink()
                                         for f in root.iterdir()), "invalid assets")
    index = root / "index.json"
    signed(index, (root / "index.json.sig").read_text())
    data = json.loads(index.read_bytes())
    current = version(tag)
    require(data["schema"] == 1 and data["release_tag"] == tag and data["sequence"] > 0,
            "wrong release")
    if previous:
        require(current > version(previous["release_tag"]) and
                data["sequence"] > previous["sequence"], "refusing rollback")
    require(0 < len(data["plugins"]) <= 512, "invalid catalogue")
    expected = {"index.json", "index.json.sig"}
    for plugin in data["plugins"]:
        ident = plugin["manifest"]["id"]
        require(re.fullmatch(r"com\.naviot\.[a-z0-9-]+\.[a-z0-9-]+", ident), "invalid id")
        require(set(plugin["targets"]) == {"darwin-arm64", "linux-amd64", "linux-arm64"},
                "incomplete targets")
        for platform, target in plugin["targets"].items():
            name = target["file"]
            digest = target["sha256"]
            require(re.fullmatch("[a-f0-9]{64}", digest) and
                    name == f"{ident}-{platform}-{digest[:16]}.nvpkg" and
                    name not in expected, "invalid filename")
            expected.add(name)
            package = root / name
            require(0 < package.stat().st_size == target["size"] <= 64 << 20, name)
            require(hashlib.sha256(package.read_bytes()).hexdigest() == digest, name)
            signed(package, target["signature"])
    require(expected == {p.name for p in root.iterdir()}, "unexpected assets")
    print(f'{tag} verified, {len(data["plugins"])} plugins, {len(expected)-2} packages')


if __name__ == "__main__":
    previous_index = Path(sys.argv[3])
    old = json.loads(previous_index.read_bytes()) if previous_index.exists() else None
    with tempfile.TemporaryDirectory() as tmp:
        verify(Path(sys.argv[1]), sys.argv[2], old, Path(tmp))
