"""Static policy guards replacing machine-checkable prose rules in AGENTS.md."""
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DOCS = ("README.md", "README.en.md")
SHELL_SCRIPTS = ("build.sh", "install.sh", "uninstall.sh")

PRIVACY_PATTERNS = (
    ("personal_username", re.compile(r"\bwuwendi\b", re.I)),
    ("mac_user_abs_path", re.compile(r"/Users/[A-Za-z0-9._-]+/")),
    ("extssd_abs_path", re.compile(r"/Volumes/ExtSSD")),
    ("lan_ip_192", re.compile(r"\b192\.168\.\d+\.\d+\b")),
    ("lan_ip_10", re.compile(r"\b10\.\d+\.\d+\.\d+\b")),
    ("bearer_or_secret", re.compile(r"\b(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,})\b")),
)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


class CommanderGuardPolicyGuardsTests(unittest.TestCase):
    def test_public_readmes_contain_no_private_host_or_credential_leaks(self):
        for name in PUBLIC_DOCS:
            path = ROOT / name
            self.assertTrue(path.is_file(), f"Missing public doc: {name}")
            text = path.read_text(encoding="utf-8")
            for label, pattern in PRIVACY_PATTERNS:
                self.assertIsNone(
                    pattern.search(text),
                    f"Privacy violation ({label}) found in {name}",
                )

    def test_public_readmes_have_no_broken_local_links(self):
        for name in PUBLIC_DOCS:
            text = (ROOT / name).read_text(encoding="utf-8")
            for raw in LINK_RE.findall(text):
                target = raw.strip().split()[0]
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                rel = target.split("#", 1)[0]
                if not rel:
                    continue
                self.assertTrue(
                    (ROOT / rel).exists(),
                    f"Broken relative link '{raw}' in {name}",
                )

    def test_shell_scripts_pass_bash_syntax_check(self):
        for name in SHELL_SCRIPTS:
            path = ROOT / name
            self.assertTrue(path.is_file(), f"Missing shell script: {name}")
            res = subprocess.run(
                ["bash", "-n", str(path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                res.returncode,
                0,
                f"bash -n failed for {name}: {res.stderr.strip()}",
            )

    def test_swift_source_preserves_self_test_and_preview_entrypoints(self):
        swift_path = ROOT / "CommanderGuard.swift"
        self.assertTrue(swift_path.is_file())
        source = swift_path.read_text(encoding="utf-8")
        for flag in ("--self-test", "--preview-ui", "--verify-ui"):
            self.assertIn(
                flag,
                source,
                f"CommanderGuard.swift must retain '{flag}' verification entrypoint",
            )

    def test_agents_md_references_global_contract(self):
        agents = ROOT / "AGENTS.md"
        self.assertTrue(agents.is_file() and not agents.is_symlink())
        content = agents.read_text(encoding="utf-8")
        self.assertIn("/Volumes/ExtSSD/AGENTS.md", content)


if __name__ == "__main__":
    unittest.main()
