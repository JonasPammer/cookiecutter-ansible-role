"""Regression tests for new and legacy Cookiecutter boolean contexts."""

import itertools
import tempfile
import unittest
from pathlib import Path

from cookiecutter.main import cookiecutter


TEMPLATE = Path(__file__).resolve().parents[1]


class BooleanOptionsTest(unittest.TestCase):
    def test_generated_role(self):
        renovate_options = [(True, True), (False, False), ("y", True), ("n", False)]
        become_options = [
            (True, True),
            (False, False),
            ("True", True),
            ("False", False),
        ]
        for (renovate, enabled), (become, required) in itertools.product(
            renovate_options, become_options
        ):
            with self.subTest(renovate=renovate, become=become):
                with tempfile.TemporaryDirectory() as temporary_dir:
                    root = Path(temporary_dir)
                    config = root / "cookiecutter.yml"
                    config.write_text(
                        f"replay_dir: {root / 'replay'}\n", encoding="utf-8"
                    )
                    project = Path(
                        cookiecutter(
                            str(TEMPLATE),
                            no_input=True,
                            config_file=str(config),
                            output_dir=str(root),
                            extra_context={
                                "role_name": "example",
                                "project_short_purpose": "Test boolean options",
                                "use_renovate": renovate,
                                "ansible_user_needs_to_become": become,
                            },
                        )
                    )
                    renovate_config = (
                        project / ".github" / "renovate.json5"
                    ).read_text(encoding="utf-8")
                    readme = (project / "README.orig.adoc").read_text(
                        encoding="utf-8"
                    )
                    self.assertIn(
                        f"enabled: {str(enabled).lower()},", renovate_config
                    )
                    self.assertNotIn(
                        f"enabled: {str(not enabled).lower()},", renovate_config
                    )
                    self.assertEqual(
                        "The Ansible User needs to be able to `become`." in readme,
                        required,
                    )


if __name__ == "__main__":
    unittest.main()
