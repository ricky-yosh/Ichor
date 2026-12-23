"""Sign the staged macOS payload inside out. Verify it again after download."""

import base64
from contextlib import contextmanager
import json
import os
from pathlib import Path
import plistlib
import re
import secrets
import subprocess
import tempfile

APPS = ("Ichor.app", "Ichor Player.app")
CLI = ("ichor", "ichord", "ichor-install")
DICTATION = ("Ichor.app", "ichor-speech")
AUDIO = {"com.apple.security.device.audio-input": True}
CREDENTIALS = ("MACOS_CERTIFICATE_BASE64", "MACOS_CERTIFICATE_PASSWORD",
               "MACOS_NOTARY_KEY_BASE64", "MACOS_NOTARY_KEY_ID", "MACOS_NOTARY_ISSUER_ID")
# Apple's TN3127 Developer ID CA and Developer ID Application extensions.
DEVELOPER_ID = ("anchor apple generic and certificate 1[field.1.2.840.113635.100.6.2.6] exists "
                "and certificate leaf[field.1.2.840.113635.100.6.1.13] exists")


def run(tool, action, *args, timeout=120):
    # Never echo argv, output or subprocess exceptions, even on credential errors.
    env = {key: os.environ[key] for key in ("HOME", "TMPDIR", "DEVELOPER_DIR") if key in os.environ}
    env.update(PATH="/usr/bin:/bin:/usr/sbin:/sbin", LC_ALL="C")
    try:
        return subprocess.run([f"/usr/bin/{tool}", action, *args], check=True, env=env,
                              stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError, ValueError):
        raise ValueError(f"{tool} {action} failed") from None


def targets(stage):
    for name in ("ichor", "ichord", "ichor-speech"):
        yield stage / "Ichor.app/Contents/MacOS" / name
    for name in CLI:
        yield stage / "Ichor-CLI" / name
    for name in APPS:
        yield stage / name


@contextmanager
def identity(root, certificate, password):
    if not certificate:
        yield ("--sign", "-")
        return
    p12 = root / "signing.p12"
    p12.write_bytes(base64.b64decode(certificate, validate=True))
    chain = root / "signing.keychain-db"
    unlock = secrets.token_hex(32)
    run("security", "create-keychain", "-p", unlock, chain)
    try:
        run("security", "unlock-keychain", "-p", unlock, chain)
        run("security", "import", p12, "-k", chain, "-f", "pkcs12", "-P", password,
            "-x", "-T", "/usr/bin/codesign")
        run("security", "set-key-partition-list", "-S", "apple-tool:,apple:", "-s", "-k", unlock, chain)
        listing = run("security", "find-identity", "-v", "-p", "codesigning", chain).stdout
        ids = re.findall(rb'\b([A-Fa-f0-9]{40}) "Developer ID Application: ', listing)
        if len(ids) != 1:
            raise ValueError("Expected one valid Developer ID Application identity")
        yield ("--sign", ids[0].decode(), "--keychain", chain, "--timestamp")
    finally:
        run("security", "delete-keychain", chain)


def notarize(stage, root, key, key_id, issuer):
    # Submit every shipped executable together. Only the bundles support stapling.
    archive = root / "submission.zip"
    private_key = root / "AuthKey.p8"
    private_key.write_bytes(base64.b64decode(key, validate=True))
    run("ditto", "-c", "-k", "--norsrc", stage, archive)
    result = run("xcrun", "notarytool", "submit", archive, "--key", private_key, "--key-id", key_id,
                 "--issuer", issuer, "--output-format", "json", "--wait", "--timeout", "20m", timeout=1320)
    if json.loads(result.stdout).get("status") != "Accepted":
        raise ValueError("Apple did not accept the notarization submission")
    for app in APPS:
        run("xcrun", "stapler", "staple", stage / app)


def sign(stage: Path) -> str:
    certificate, password, key, key_id, issuer = (os.environ.pop(k, "") for k in CREDENTIALS)
    notary = (key, key_id, issuer)
    if bool(certificate) != bool(password) or (any(notary) and not (certificate and all(notary))):
        raise ValueError("Incomplete macOS signing or notarization credentials")
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        entitlements = root / "audio.plist"
        entitlements.write_bytes(plistlib.dumps(AUDIO))
        with identity(root, certificate, password) as signer:
            for path in targets(stage):
                options = []
                if path.name in DICTATION:
                    options = ["--entitlements", entitlements]
                elif path.name in CLI:
                    options = ["--identifier", f"org.ichor.{path.name}"]
                run("codesign", "--force", *signer, "--options", "runtime", *options, path)
        if key:
            notarize(stage, root, *notary)
            return "notarized"
        return "developer-id" if certificate else "ad-hoc"


def verify(stage: Path, status: str):
    if status not in ("ad-hoc", "developer-id", "notarized"):
        raise ValueError("Unknown macOS signing status")
    team = None
    for path in targets(stage):
        options = [] if status == "ad-hoc" else ["-R", DEVELOPER_ID]
        if status == "notarized" and path.parent.name == "Ichor-CLI":
            options.append("--check-notarization")
        run("codesign", "--verify", "--strict", *options, path)
        result = run("codesign", "--display", "--verbose=4", "--entitlements", "-", "--xml", path)
        info = result.stderr
        rights = plistlib.loads(result.stdout) if result.stdout else {}
        expected = AUDIO if path.name in DICTATION else {}
        if rights != expected or not re.search(rb"flags=0x[0-9a-f]+\([^)]*\bruntime\b", info):
            raise ValueError(f"Unexpected entitlements or runtime for {path.name}")
        if status == "ad-hoc":
            if b"Signature=adhoc" not in info.splitlines():
                raise ValueError(f"Expected an ad-hoc signature on {path.name}")
        else:
            signer = re.search(rb"^TeamIdentifier=([A-Z0-9]{10})$", info, re.M)
            if not signer or (team and team != signer[1]) or b"\nTimestamp=" not in info:
                raise ValueError(f"Unexpected signing team or missing timestamp on {path.name}")
            team = signer[1]
        if status == "notarized" and path.name in APPS:
            run("xcrun", "stapler", "validate", path)
