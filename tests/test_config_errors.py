"""Broken configs: clear ValueError, last-good fallback, audible error in main."""
import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from omafon import config, main

GOOD = "owner_name: Oma\ncontacts:\n  - {name: Anna, number: '0301234567', emergency: 1}\n"


class ConfigErrors(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.p = self.d / "config.yaml"

    def write(self, text):
        self.p.write_text(text, encoding="utf-8")

    def err(self, text):
        self.write(text)
        with self.assertRaises(ValueError) as cm:
            config.load(self.p)
        return str(cm.exception)

    def test_invalid_yaml(self):
        self.assertIn("ungültiges YAML", self.err("contacts: [\n  - {"))

    def test_missing_contact_field(self):
        m = self.err("contacts:\n  - {name: Anna, number: '1'}\n  - {name: Bob}\n")
        self.assertIn("Kontakt Nr. 2", m)
        self.assertIn("'number'", m)
        self.assertIn(str(self.p), m)

    def test_unknown_contact_field(self):
        self.assertIn("Kontakt Nr. 1", self.err("contacts:\n  - {name: A, number: '1', foo: 1}\n"))

    def test_contact_not_mapping(self):
        self.assertIn("Kontakt Nr. 1", self.err("contacts:\n  - Anna\n"))

    def test_wrong_types(self):
        self.assertIn("quiet_hours", self.err("quiet_hours: nachts\n"))
        self.assertIn("quiet_hours", self.err("quiet_hours: [1]\n"))
        self.assertIn("phonebook", self.err("phonebook: [1, 2]\n"))
        self.assertIn("volume", self.err("volume: laut\n"))
        self.assertIn("contacts", self.err("contacts: Anna\n"))
        self.assertIn("'emergency'", self.err("contacts:\n  - {name: A, number: '1', emergency: eins}\n"))

    def test_top_level_not_mapping(self):
        self.assertIn(str(self.p), self.err("- a\n- b\n"))

    def test_good_config_and_examples_load(self):
        self.write(GOOD)
        self.assertEqual(config.load(self.p).contacts[0].name, "Anna")
        root = Path(__file__).resolve().parents[1]
        for n in ("config.festnetz.example.yaml", "config.hybrid.example.yaml"):
            config.load(root / n)

    def test_fallback_last_good(self):
        self.write(GOOD)
        cfg, err = config.load_with_fallback(self.p)
        self.assertIsNone(err)
        self.assertTrue((self.d / "config.yaml.last-good").exists())
        self.write("contacts: [\n")
        cfg, err = config.load_with_fallback(self.p)
        self.assertEqual(cfg.contacts[0].name, "Anna")
        self.assertIn("YAML", err)

    def test_fallback_none(self):
        self.write("volume: laut\n")
        cfg, err = config.load_with_fallback(self.p)
        self.assertIsNone(cfg)
        self.assertIn("volume", err)

    def test_missing_file(self):
        cfg, err = config.load_with_fallback(self.d / "nope.yaml")
        self.assertIsNone(cfg)
        self.assertIn("nicht lesbar", err)

    def test_main_announces_and_does_not_crash(self):
        self.write("volume: laut\n")
        args = mock.Mock(config=str(self.p), sim=False)
        spoken = []

        async def stop(_):
            raise asyncio.CancelledError

        with mock.patch.object(main, "speak_config_error", lambda *a: spoken.append(a)), \
                mock.patch.object(main.asyncio, "sleep", stop):
            with self.assertRaises(asyncio.CancelledError):
                asyncio.run(main.amain(args))
        self.assertEqual(len(spoken), 1)
        self.assertIn("Konfiguration fehlerhaft", main.CONFIG_ERROR_TEXT)

    def test_speak_passes_text_to_espeak(self):
        with mock.patch("subprocess.run") as run:
            main.speak_config_error(main.CONFIG_FALLBACK_TEXT)
            main.speak_config_error()
        self.assertEqual(run.call_args_list[0].args[0], ["espeak-ng", "-v", "de", main.CONFIG_FALLBACK_TEXT])
        self.assertEqual(run.call_args_list[1].args[0], ["espeak-ng", "-v", "de", main.CONFIG_ERROR_TEXT])

    def test_fallback_path_speaks_fallback_text(self):
        self.write("volume: laut\n")
        (self.d / "config.yaml.last-good").write_text(
            (Path(__file__).parent.parent / "config.festnetz.example.yaml").read_text())
        args = mock.Mock(config=str(self.p), sim=True, data=str(self.d))
        with mock.patch("subprocess.run") as run, \
                mock.patch.object(main, "create_backend", side_effect=RuntimeError("stop")):
            with self.assertRaises(RuntimeError):
                asyncio.run(main.amain(args))
        texts = [c.args[0][-1] for c in run.call_args_list]
        self.assertEqual(texts, [main.CONFIG_FALLBACK_TEXT])


if __name__ == "__main__":
    unittest.main()
