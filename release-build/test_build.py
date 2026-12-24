"""Fast checks without a game install. The full build also reads back the SGA."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("candidate", Path(__file__).with_name("build.py"))
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


class TestRelease(unittest.TestCase):
    def test_dominion_binding(self):
        source = b'local resourceRace = "example:house_of_stuart"\n'
        name = build.RECIPE["simulation"]
        entry = {"member": name, "sha256": hashlib.sha256(source).hexdigest()}
        doc = {"schema": "garrison.civilizations/v1", "owner": build.RECIPE["owner"],
               "scripts": [entry], "races": [{"sha256": "b" * 64}]}
        marker = json.dumps(doc).encode()
        with self.assertRaisesRegex(ValueError, "Invalid dispatcher declaration"):
            build.add_dominion(source + b"-- changed", marker)
        with self.assertRaisesRegex(ValueError, "Unexpected Dominion dispatcher"):
            build.add_dominion(source, marker)

        script = (build.HERE / "dominion.scar").read_bytes().rstrip(b"\r\n")
        expected = source + b"\n" + script + b"\r\n"
        entry["sha256"] = hashlib.sha256(expected).hexdigest()
        with patch.dict(build.RECIPE["members"], {name: entry["sha256"]}):
            updated, declaration = build.add_dominion(source, marker)
            self.assertEqual(updated, expected)
            self.assertEqual(json.loads(declaration), doc)
            with self.assertRaisesRegex(ValueError, "Unexpected Dominion dispatcher"):
                build.add_dominion(updated, declaration)

    @unittest.skipUnless(importlib.util.find_spec("lupa"), "Install lupa for the Lua 5.3 test")
    def test_dominion_lookup(self):
        from lupa.lua53 import LuaRuntime

        lua = LuaRuntime()
        source = (build.HERE / "dominion.scar").read_text(encoding="utf-8")
        install = lua.execute("return function(resourceRace)\n" + source + "\nend")
        race = build.RECIPE["owner"] + ":house_of_stuart"
        install(race)
        self.assertIsNone(lua.globals().Regicide_GetSquad)
        lua.execute("""
            function Regicide_GetSquad(race, kind) return race, kind end
            function BP_GetSquadBlueprint(name) return name end
        """)
        install(race)
        lookup = lua.globals().Regicide_GetSquad
        self.assertEqual(lookup(race, "king"), build.RECIPE["owner"] + ":stu_unit_king_1_eng")
        for other in ("english", "other:house_of_stuart", "house_of_stuart"):
            self.assertEqual(lookup(other, "king"), (other, "king"))
        self.assertEqual(lookup(race, "scout"), (race, "scout"))

    def test_texture_inputs(self):
        names = set()
        for name, sha256 in build.RECIPE["members"].items():
            if not name.startswith("ui/"):
                continue
            path = build.HERE / "textures" / name
            self.assertEqual(build.digest(path), sha256)
            with path.open("rb") as stream:
                header = stream.read(384)
            self.assertIn(name[:-6].replace("/", "\\").encode() + b"\0", header)
            names.add(path.stem)
        self.assertNotIn("flag_tile", names)
        self.assertTrue({"flag_list", "flag_list_small", "flag_secondary", "flag_secondary_small",
                         "flag_pattern", "flag_fade", "flag_mastery", "flag_background",
                         "flag_loading"} <= names)

    def test_unrelated_zip_cannot_produce_a_bundle(self):
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder) / "base.zip"
            out = Path(folder) / "candidate.sga"
            bad.write_bytes(b"wrong revision")
            with self.assertRaisesRegex(ValueError, "Wrong release ZIP"):
                build.extract_bundle(bad, build.RECIPE["base"], out)
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
