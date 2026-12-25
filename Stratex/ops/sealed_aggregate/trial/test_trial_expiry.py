"""Offline overlay/expiry guard tests, run root in a no-network test namespace."""
import configparser
import os
from pathlib import Path
import tempfile
import unittest

import expire_trial as guard


class OverlayTests(unittest.TestCase):
    def test_path_and_same_service_fallback(self):
        root=Path(__file__).parent
        p=configparser.ConfigParser(strict=False);p.read(root/"stratex-sealed-aggregate.path")
        self.assertEqual(p["Path"]["Unit"],guard.SENDER)
        self.assertEqual(p["Path"]["PathChanged"],"/opt/friday_universe/Stratex/state/daemon_heartbeat.json")
        self.assertEqual(p["Path"]["TriggerLimitIntervalSec"],"60s")
        self.assertEqual(p["Path"]["TriggerLimitBurst"],"8")
        self.assertNotIn("Install",p)
        original_timer=configparser.ConfigParser();original_timer.read(root.parent/"stratex-sealed-aggregate.timer")
        self.assertEqual(original_timer["Timer"]["Unit"],guard.SENDER)
        self.assertEqual(original_timer["Timer"]["OnUnitInactiveSec"],"15s")
        original_service=configparser.ConfigParser(strict=False);original_service.read(root.parent/"stratex-sealed-aggregate.service")
        self.assertEqual(original_service["Service"]["Type"],"oneshot")
        for name in ("stratex-sealed-aggregate.path","stratex-sealed-aggregate.service.d/trial-gate.conf",
                     "stratex-sealed-aggregate.timer.d/trial-gate.conf"):
            raw=(root/name).read_text()
            self.assertIn("ConditionPathExists="+str(guard.MARKER),raw)
            self.assertIn("ConditionPathExists=/opt/friday_universe/Stratex/state/daemon_heartbeat.json",raw)


@unittest.skipUnless(os.geteuid()==0, "root-only synthetic config test")
class ExpiryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        root=Path(self.tmp.name)
        self.config=root/"config"/"public.conf";self.config.parent.mkdir(mode=0o700)
        self.marker=root/"run"/"enabled";self.marker.parent.mkdir(mode=0o700)
        self.config.write_bytes(guard.ENABLED);self.config.chmod(0o600)
        self.marker.touch(mode=0o400)
        self.stops=[]

    def tearDown(self):self.tmp.cleanup()

    def stop(self, unit):self.stops.append(unit)
    def state(self, unit):return "inactive"
    def run_expire(self):
        return guard.expire(config=self.config,marker=self.marker,stop=self.stop,state=self.state)

    def test_stop_both_and_disabled_exact(self):
        self.assertTrue(self.run_expire())
        self.assertEqual(self.stops,[guard.PATH,guard.TIMER,guard.SENDER])
        self.assertFalse(self.marker.exists())
        self.assertEqual(self.config.read_bytes(),guard.DISABLED)
        self.assertEqual(self.config.stat().st_mode&0o777,0o600)
        self.assertTrue(self.run_expire())

    def test_failed_stop_does_not_skip_other_safety_gates(self):
        def bad(unit):
            self.stops.append(unit)
            if unit==guard.PATH:raise TimeoutError()
        self.assertFalse(guard.expire(config=self.config,marker=self.marker,stop=bad,state=self.state))
        self.assertEqual(self.stops,[guard.PATH,guard.TIMER,guard.SENDER])
        self.assertFalse(self.marker.exists())
        self.assertEqual(self.config.read_bytes(),guard.DISABLED)

    def test_path_failed_counts_inactive_but_active_sender_never_success(self):
        self.assertFalse(guard.expire(config=self.config,marker=self.marker,stop=self.stop,
                                     state=lambda u:"active" if u==guard.SENDER else "failed"))
        self.assertEqual(self.config.read_bytes(),guard.DISABLED)
        self.assertFalse(self.marker.exists())
        self.assertTrue(guard.expire(config=self.config,marker=self.marker,stop=self.stop,state=lambda _: "failed"))

    def test_unknown_config_is_not_overwritten(self):
        self.config.write_bytes(b"other config")
        self.assertFalse(self.run_expire())
        self.assertEqual(self.config.read_bytes(),b"other config")
        self.assertFalse(self.marker.exists())
        self.assertEqual(self.stops,[guard.PATH,guard.TIMER,guard.SENDER])

    def test_symlink_rejected_without_mutating_target(self):
        self.config.unlink()
        target=self.config.parent/"other";target.write_bytes(guard.ENABLED);target.chmod(0o600)
        self.config.symlink_to(target)
        self.assertFalse(self.run_expire())
        self.assertEqual(target.read_bytes(),guard.ENABLED)
        self.assertFalse(self.marker.exists())

    def test_world_readable_config_refused(self):
        self.config.chmod(0o644)
        self.assertFalse(self.run_expire())
        self.assertEqual(self.config.read_bytes(),guard.ENABLED)
        self.assertFalse(self.marker.exists())


if __name__=="__main__":unittest.main()
