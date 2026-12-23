"""Exercise release credential, policy and failure paths without accessing a keychain."""

import os
from pathlib import Path
import plistlib
import subprocess
import unittest
from unittest.mock import patch

import signing

STAGE = Path("stage")
CERT = ("Y2VydA==", "dummy-password")
NOTARY = ("a2V5", "KEY1234567", "12345678-1234-1234-1234-123456789012")
IDENTITY = b'  1) ' + b'A' * 40 + b' "Developer ID Application: Test (TEAM012345)"'


def responses(listing=IDENTITY, status="Accepted"):
    def respond(tool, action, *args, **kwargs):
        data = b'{"status":"%s"}' % status.encode() if action == "notarytool" else listing
        return subprocess.CompletedProcess(args, 0, stdout=data)
    return respond


class Signing(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, dict.fromkeys(signing.CREDENTIALS, ""))
        env.start()
        self.addCleanup(env.stop)

    def configure(self, *credentials):
        os.environ.update(zip(signing.CREDENTIALS, credentials))

    def test_incomplete_credentials_never_fall_back(self):
        for values in (CERT[:1], ("", CERT[1]), ("", "", *NOTARY), CERT + NOTARY[:2],
                       CERT + ("", *NOTARY[1:]), ("bad!", CERT[1])):
            with self.subTest(values=values), patch("signing.run") as run:
                self.configure(*values)
                with self.assertRaises(ValueError):
                    signing.sign(STAGE)
                run.assert_not_called()

    def test_import_failure_redacts_arguments_and_cleans_up(self):
        self.configure(*CERT)

        def fail_import(args, **kwargs):
            self.assertTrue(set(signing.CREDENTIALS).isdisjoint(kwargs["env"]))
            if args[1] == "import":
                raise subprocess.CalledProcessError(1, args, stderr=b"sensitive output")

        with patch("signing.subprocess.run", side_effect=fail_import) as run:
            with self.assertRaisesRegex(ValueError, "^security import failed$"):
                signing.sign(STAGE)
            last = run.call_args.args[0]
            self.assertEqual(last[1], "delete-keychain")
            self.assertFalse(last[-1].parent.exists())

    def test_identity_and_notary_failures(self):
        for listing in (b"", IDENTITY * 2, IDENTITY):
            with self.subTest(listing=listing), patch("signing.run") as run:
                self.configure(*CERT, *NOTARY)
                run.side_effect = responses(listing, "Invalid")
                with self.assertRaisesRegex(ValueError, "did not accept" if listing == IDENTITY else "identity"):
                    signing.sign(STAGE)
                self.assertFalse(any("stapler" in call.args for call in run.call_args_list))

    def test_signing_modes_and_order(self):
        for values, status in (((), "ad-hoc"), (CERT, "developer-id"), (CERT + NOTARY, "notarized")):
            with self.subTest(status=status), patch("signing.run") as run:
                self.configure(*values)
                run.side_effect = responses()
                self.assertEqual(signing.sign(STAGE), status)
                calls = [call.args for call in run.call_args_list]
                signed = [args for args in calls if args[0] == "codesign"]
                self.assertEqual([args[-1].name for args in signed],
                                 ["ichor", "ichord", "ichor-speech", "ichor", "ichord", "ichor-install",
                                  "Ichor.app", "Ichor Player.app"])
                for args in signed:
                    self.assertIn("runtime", args)
                    self.assertEqual("--timestamp" in args, bool(values))
                    self.assertEqual("--entitlements" in args, args[-1].name in ("Ichor.app", "ichor-speech"))
                staples = [args[-1].name for args in calls if "staple" in args]
                self.assertEqual(staples, list(signing.APPS) if status == "notarized" else [])

    def test_verify_checks_team_rights_staples_and_independent_tools(self):
        def display(tool, action, *args):
            team = b"OTHER12345" if args[-1].name == changed else b"TEAM012345"
            info = b"flags=0x10000(runtime)\nTimestamp=test\nTeamIdentifier=" + team + b"\n"
            audio = args[-1].name in ("Ichor.app", "ichor-speech") and not missing_audio
            return subprocess.CompletedProcess(args, 0, plistlib.dumps(signing.AUDIO) if audio else b"", info)

        with patch("signing.run", side_effect=display) as run:
            changed = None
            missing_audio = False
            signing.verify(STAGE, "notarized")
            calls = [call.args for call in run.call_args_list]
            self.assertEqual(sum(signing.DEVELOPER_ID in a for a in calls), 8)
            self.assertEqual([a[-1].name for a in calls if "validate" in a], list(signing.APPS))
            self.assertEqual([a[-1].name for a in calls if "--check-notarization" in a], list(signing.CLI))
            changed = "ichor-install"
            with self.assertRaisesRegex(ValueError, "signing team"):
                signing.verify(STAGE, "developer-id")
            with self.assertRaisesRegex(ValueError, "ad-hoc"):
                signing.verify(STAGE, "ad-hoc")
            missing_audio = True
            with self.assertRaisesRegex(ValueError, "entitlements"):
                signing.verify(STAGE, "developer-id")


if __name__ == "__main__":
    unittest.main()
