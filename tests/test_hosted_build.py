"""Offline checks for the isolated Render build toolchain."""
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts import build_hosted as build


class HostedBuild(unittest.TestCase):
    def test_version_diagnostics_filter_output(self):
        with patch.object(subprocess, "check_output") as call:
            call.return_value = b"v22.13.1\n"
            self.assertEqual(build.version(["node"]), "v22.13.1")
            call.return_value = b"untrusted output\n12.1.0"
            self.assertEqual(build.version(["npm"]), "unknown")
            call.side_effect = FileNotFoundError
            self.assertEqual(build.version(["node"]), "unavailable")

    def test_bad_archive_never_extracted(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(
            build, "urlopen", return_value=io.BytesIO(b"wrong archive")
        ), patch.object(build.tarfile, "open") as extract:
            with patch.object(build.sys, "platform", "linux"), patch.object(
                build.platform, "machine", return_value="x86_64"
            ):
                with self.assertRaisesRegex(SystemExit, "SHA-256"):
                    build.install_node(Path(tmp))
            extract.assert_not_called()
