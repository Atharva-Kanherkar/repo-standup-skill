import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "repo-standup" / "scripts" / "repo_standup.py"


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, check=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


class RepoStandupTests(unittest.TestCase):
    def test_repo_standup_outputs_corporate_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            run(["git", "init"], repo)
            run(["git", "config", "user.email", "test@example.com"], repo)
            run(["git", "config", "user.name", "Test User"], repo)
            (repo / "app.py").write_text("print('hello')\n# TODO: wire real implementation\n")
            run(["git", "add", "app.py"], repo)
            run(["git", "commit", "-m", "Add initial app"], repo)
            (repo / "app.py").write_text(
                "print('hello')\n# TODO: wire real implementation\nprint('work in progress')\n"
            )

            result = run(["python3", str(SCRIPT), str(repo), "--days", "30"], repo)

            self.assertIn("**Standup**", result.stdout)
            self.assertIn("**Completed**", result.stdout)
            self.assertIn("Add initial app", result.stdout)
            self.assertIn("**In Progress**", result.stdout)
            self.assertIn("app.py", result.stdout)
            self.assertIn("**Blockers/Risks**", result.stdout)
            self.assertIn("wire real implementation", result.stdout)


if __name__ == "__main__":
    unittest.main()
