import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch,MagicMock
import sys, os
from startup_core import Preferences,Session,resolve_sources,registered_startup,set_startup,startup_command,RUN_NAME,migrate_legacy,legacy_startup_registered,LEGACY_RUN_NAME
from correction_core import SlotConfig, save_profile, read_profile
from sdl_identity import identity_of

A="a"*64
B="b"*64

def state(key,identity,connected=True,name="T.16000M"):
    return SimpleNamespace(connected=connected,snap=SimpleNamespace(key=key,identity=identity,name=name))

class StartupTest(unittest.TestCase):
    def test_preferences_defaults_and_roundtrip(self):
        with TemporaryDirectory() as td:
            p=Path(td)/"prefs.json"
            self.assertEqual(Preferences.load(p),Preferences())
            prefs=Preferences(restore=True,autostart=True,auto_output=True,start_hidden=True,close_to_tray=False)
            prefs.save(p)
            self.assertEqual(Preferences.load(p),prefs)
            p.write_text('{"version":1,"restore":"true"}')
            with self.assertRaises(ValueError):Preferences.load(p)
    def test_session_restore_and_legacy_profile(self):
        with TemporaryDirectory() as td:
            p=Path(td)/"session.json"
            left,right=SlotConfig(),SlotConfig()
            left.axes[0].center=-.1057;right.axes[2].deadzone=.5
            s=Session([left,right],[A,B]);s.save(p)
            self.assertEqual(Session.load(p),s)
            legacy=Path(td)/"old.json";save_profile(legacy,[left,right])
            self.assertEqual(read_profile(legacy),s.configs)
    def test_legacy_migration_keeps_source_and_disables_automatic_output(self):
        with TemporaryDirectory() as td:
            legacy=Path(td)/"HOSAS Monitor";root=Path(td)/"StickTuner"
            prefs=Preferences(restore=True,autostart=True,auto_output=True,close_to_tray=False)
            left,right=SlotConfig(),SlotConfig()
            left.axes[0].deadzone=.13;right.axes[2].center=-.1
            old=Session([left,right],[A,B])
            prefs.save(legacy/"preferences.json")
            old.save(legacy/"last_session.json")
            before={p.name:p.read_bytes() for p in legacy.iterdir()}
            self.assertTrue(migrate_legacy(root,legacy))
            self.assertEqual(Session.load(root/"last_session.json"),old)
            self.assertEqual(Preferences.load(root/"preferences.json"),Preferences(close_to_tray=False))
            self.assertEqual(before,{p.name:p.read_bytes() for p in legacy.iterdir()})
            old.configs[0].axes[0].deadzone=.19
            old.save(legacy/"last_session.json")
            self.assertEqual(migrate_legacy(root,legacy),[])
            self.assertAlmostEqual(Session.load(root/"last_session.json").configs[0].axes[0].deadzone,.13)
    def test_migration_never_overwrites_existing_new_settings(self):
        with TemporaryDirectory() as td:
            legacy=Path(td)/"old";root=Path(td)/"new"
            Preferences(auto_output=True).save(legacy/"preferences.json")
            prefs=Preferences(restore=False)
            prefs.save(root/"preferences.json")
            self.assertEqual(migrate_legacy(root,legacy),[])
            self.assertEqual(Preferences.load(root/"preferences.json"),prefs)
    def test_migration_rejects_invalid_session_and_defaults_to_safe_prefs(self):
        with TemporaryDirectory() as td:
            legacy=Path(td)/"old";root=Path(td)/"new";legacy.mkdir()
            (legacy/"preferences.json").write_text('{"version":2}')
            (legacy/"last_session.json").write_text('{"version":99}')
            messages=migrate_legacy(root,legacy)
            self.assertTrue(any("No se importó" in m for m in messages))
            self.assertFalse((root/"last_session.json").exists())
            self.assertEqual(Preferences.load(root/"preferences.json"),Preferences())
    def test_legacy_startup_is_read_only_and_distinct(self):
        fake=MagicMock();fake.QueryValueEx.return_value=("old.exe --startup",1)
        self.assertNotEqual(RUN_NAME,LEGACY_RUN_NAME)
        with patch.dict(sys.modules,{"winreg":fake}),patch("startup_core.os.name","nt"):
            self.assertTrue(legacy_startup_registered())
            self.assertEqual(fake.QueryValueEx.call_args.args[1],LEGACY_RUN_NAME)
            fake.SetValueEx.assert_not_called()
            fake.DeleteValue.assert_not_called()
    def test_no_legacy_creates_no_files(self):
        with TemporaryDirectory() as td:
            legacy=Path(td)/"old";root=Path(td)/"new"
            self.assertEqual(migrate_legacy(root,legacy),[])
            self.assertFalse(root.exists())
    def test_reordered_devices_match_identity(self):
        devices={123:state(123,B),999:state(999,A)}
        self.assertEqual(resolve_sources([A,B],devices),(999,123))
    def test_no_guess_missing_or_duplicate(self):
        self.assertIsNone(resolve_sources([A,B],{1:state(1,A)}))
        self.assertIsNone(resolve_sources([A,A],{1:state(1,A),2:state(2,A)}))
        self.assertIsNone(resolve_sources([A,B],{1:state(1,A),2:state(2,B),3:state(3,A)}))
        self.assertIsNone(resolve_sources([None,B],{1:state(1,None),2:state(2,B)}))
        self.assertIsNone(resolve_sources([A,B],{1:state(1,A),2:state(2,B,False)}))
        self.assertIsNone(resolve_sources([A,B],{1:state(1,A),2:state(2,B,name="vJoy Device")}))
    def test_identity_path_hash(self):
        self.assertEqual(identity_of("AA",b"USB-Abc"),identity_of("aa",b"usb-abc"))
        self.assertNotEqual(identity_of("AA",b"USB-1"),identity_of("AA",b"USB-2"))
        self.assertIsNone(identity_of("AA",None))
    def test_registry_opt_in_and_delete(self):
        fake=MagicMock()
        fake.KEY_SET_VALUE=2;fake.REG_SZ=1;fake.HKEY_CURRENT_USER=123
        with patch.dict(sys.modules,{"winreg":fake}),patch("startup_core.os.name","nt"),patch("startup_core.startup_command",return_value='"C:\\StickTuner.exe" --startup'):
            set_startup(True)
            self.assertEqual(fake.SetValueEx.call_args.args[1:],(RUN_NAME,0,1,'"C:\\StickTuner.exe" --startup'))
            fake.QueryValueEx.return_value=('"C:\\StickTuner.exe" --startup',1)
            self.assertTrue(registered_startup())
            set_startup(False);self.assertEqual(fake.DeleteValue.call_args.args[1],RUN_NAME)
    def test_startup_command(self):
        command=startup_command()
        self.assertIn("--startup",command)

if __name__=="__main__":unittest.main()
