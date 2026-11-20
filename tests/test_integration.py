import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class IntegrationTest(unittest.TestCase):
    def setUp(self):
        for module in ("pexpect", "packaging"):
            try:
                __import__(module)
            except ImportError:
                self.skipTest("%s is not installed" % module)
        if not shutil.which("xsltproc"):
            self.skipTest("xsltproc is not installed")

    @staticmethod
    def _cells(output, module):
        """Return the type and version cells for a module's row."""
        lines = output.splitlines()
        for i, line in enumerate(lines):
            if line.startswith('| align="center" | [') and line.endswith(
                " %s]" % module
            ):
                cells = []
                for cell in lines[i + 1 :]:
                    if cell.startswith('| align="center" |'):
                        cells.append(cell.split("|", 2)[2].strip())
                    else:
                        break
                return cells
        return None

    def _render(self, xml_text=None):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            if xml_text is None:
                config = tmp / "test.cfg"
                config.write_text(
                    "[Configuration]\n"
                    "style = lmod\n"
                    "command = %s -o spider-json\n"
                    "paths = /fake\n"
                    % (ROOT / "tests" / "fake-spider")
                )
                xml = tmp / "modules.xml"
                subprocess.run(
                    [
                        sys.executable,
                        str(ROOT / "modules.py"),
                        "-c",
                        str(config),
                        "-w",
                        str(ROOT / "module_wiki_page.json"),
                        "-o",
                        str(xml),
                    ],
                    check=True,
                    cwd=str(ROOT),
                )
            else:
                xml = tmp / "modules.xml"
                xml.write_text(xml_text)
            return subprocess.run(
                ["xsltproc", str(ROOT / "modules-to-mediawiki.xsl"), str(xml)],
                check=True,
                capture_output=True,
                text=True,
            ).stdout

    def test_stdenv_columns(self):
        output = self._render()

        self.assertIn(
            '! style="width: 12%" align="center" | StdEnv/2023', output
        )
        self.assertIn(
            '! style="width: 12%" align="center" | StdEnv/2026', output
        )
        self.assertNotIn('| align="center" | StdEnv', output)
        self.assertNotIn("rowspan", output)

        self.assertEqual(output.count("[https://gcc.gnu.org/ gcc]"), 1)
        self.assertEqual(
            self._cells(output, "gcc"), ["tools", "12.3", "15.3.0"]
        )
        self.assertEqual(
            self._cells(output, "python"), ["tools", "3.11.5", "3.15.2"]
        )
        self.assertEqual(
            self._cells(output, "openmpi"), ["mpi", "4.1.5", "5.0.10"]
        )
        self.assertEqual(
            self._cells(output, "cmake"), ["tools", "3.31.6", ""]
        )
        self.assertEqual(
            self._cells(output, "julia"), ["tools", "", "1.11.5"]
        )
        self.assertIsNone(self._cells(output, "hiddenpkg"))
        self.assertNotIn("| Other", output)

    def test_unknown_stack_column(self):
        xml_text = """<root>
  <module>
    <module_name>custom</module_name>
    <app_name>custom</app_name>
    <version>1.0</version>
    <help>Custom package</help>
    <prereq>-</prereq>
    <conflict>-</conflict>
    <module-load>-</module-load>
    <whatis>Description: Custom package.</whatis>
    <site>https://example.org/</site>
    <show>-</show>
    <type>tools</type>
    <stack>-</stack>
    <wikipage></wikipage>
  </module>
  <module>
    <module_name>gcc</module_name>
    <app_name>gcc</app_name>
    <version>12.3</version>
    <help>GNU Compiler Collection</help>
    <prereq>-</prereq>
    <conflict>-</conflict>
    <module-load>-</module-load>
    <whatis>Description: The GNU Compiler Collection.</whatis>
    <site>https://gcc.gnu.org/</site>
    <show>-</show>
    <type>tools</type>
    <stack>StdEnv/2023</stack>
    <wikipage></wikipage>
  </module>
</root>
"""
        output = self._render(xml_text)

        self.assertIn('! style="width: 12%" align="center" | StdEnv/2023', output)
        self.assertIn('! style="width: 12%" align="center" | Other', output)
        self.assertIn("[https://example.org/ custom]", output)
        self.assertEqual(self._cells(output, "custom"), ["tools", "", "1.0"])
        self.assertEqual(self._cells(output, "gcc"), ["tools", "12.3", ""])


if __name__ == "__main__":
    unittest.main()
