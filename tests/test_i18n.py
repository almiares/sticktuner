import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from string import Formatter
from i18n import EN, tr, set_language, translated_status, load_language, save_language
from analysis_core import ROLES, default_roles, is_centered, calculate_axis
from correction_core import SlotConfig, profile_payload, AxisConfig

class LanguageTests(unittest.TestCase):
    def tearDown(self):
        set_language("es")

    def test_language_roundtrip_and_fallback(self):
        with TemporaryDirectory() as root:
            self.assertEqual(load_language(root),"es")
            save_language(root,"en")
            self.assertEqual(load_language(root),"en")
            save_language(root,"es")
            self.assertEqual(load_language(root),"es")
            (Path(root)/"language.json").write_text('{"language":"xx"}')
            self.assertEqual(load_language(root),"es")
            (Path(root)/"language.json").write_text('invalid')
            self.assertEqual(load_language(root),"es")
            with self.assertRaises(ValueError):
                save_language(root,"xx")

    def test_translations_and_placeholders(self):
        for spanish,english in EN.items():
            def fields(text):
                return [(field,spec,conv) for _,field,spec,conv in Formatter().parse(text) if field is not None]
            self.assertEqual(sorted(fields(spanish)),sorted(fields(english)),spanish)
        set_language("en")
        self.assertEqual(tr("Diagnóstico"),"Diagnostic")
        self.assertEqual(tr("{0} dispositivo(s)",2),"2 device(s)")
        self.assertEqual(translated_status("Deriva · Retorno"),"Drift · Return")
        set_language("es")
        self.assertEqual(tr("Diagnóstico"),"Diagnóstico")

    def test_internal_roles_profiles_and_results_invariant(self):
        cfg=SlotConfig()
        before=profile_payload([cfg,cfg])
        spec=default_roles(4)
        result=calculate_axis([.02]*30,[-1,1]*20,[[.02]*30]*3)
        set_language("en")
        self.assertEqual(default_roles(4),spec)
        self.assertTrue(is_centered(ROLES[2]))
        self.assertEqual(profile_payload([cfg,cfg]),before)
        self.assertEqual(calculate_axis([.02]*30,[-1,1]*20,[[.02]*30]*3),result)
        self.assertIn("Drift",translated_status(result.status))
        with self.assertRaisesRegex(ValueError,"Axis index out of range"):
            AxisConfig(100).validate()

if __name__=="__main__":unittest.main()
