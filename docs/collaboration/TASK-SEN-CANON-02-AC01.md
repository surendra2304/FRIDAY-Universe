#!/usr/bin/env python3
"""TASK-SEN-CANON-02 AC-01: execute the real Sentinel startup self-check
entrypoint code out-of-process, with the live service's exact environment.

Runs the two validators the lifespan() in sentinel/apps/api/main.py calls at
boot (enforce_startup_configuration + verify_telegram_channel_at_startup),
plus the readiness-check primitives /ready itself exercises (crypto sign
ping). Env is loaded from the unit's EnvironmentFile
(/opt/friday_universe/Sentinel/.env) + the unit's fixed Environment lines;
key VALUES are never printed (names/presence only). No service restart, no
state change: validation + presence checks only.
"""
import os
import sys
import time

os.chdir("/opt/friday_universe/Sentinel")
sys.path.insert(0, "/opt/friday_universe/Sentinel")
sys.path.insert(0, "/opt/friday_universe")

ENV_FILE = "/opt/friday_universe/Sentinel/.env"


def load_env_file(path):
    loaded = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k and k not in os.environ:
                os.environ[k] = v
                loaded.append(k)
    return loaded


t0 = time.time()
loaded = load_env_file(ENV_FILE)
print(f"env file keys loaded: {len(loaded)}")
os.environ.setdefault("PYTHONPATH", "/opt/friday_universe/Sentinel:/opt/friday_universe")
os.environ.setdefault("PORT", "8008")
os.environ.setdefault("STORAGE_BACKEND", "sqlite")

from sentinel.config.settings import get_settings  # noqa: E402
from sentinel.config.telegram_self_check import (  # noqa: E402
    verify_telegram_channel_at_startup,
)
from sentinel.config.validator import enforce_startup_configuration  # noqa: E402

settings = get_settings()
print(f"settings environment: {settings.environment}")
errors = enforce_startup_configuration(settings, fail_fast=False)
print(f"enforce_startup_configuration errors: {errors}")
print("STARTUP CONFIG VALIDATION:", "PASS (0 errors)" if not errors else "FAIL")

report = verify_telegram_channel_at_startup()
print(f"telegram configured: {report.configured} missing: {list(report.missing)}")
print("TELEGRAM SELF-CHECK:", "PASS" if report.configured else "FAIL")

# Crypto sign ping: the same primitive the /ready handler uses.
from sentinel.config.settings import get_settings as _gs  # noqa: E402,F401
try:
    from sentinel.core.security.crypto_gatekeeper import crypto_gatekeeper
    res = crypto_gatekeeper.sign({"ping": "ready"})
    print(f"crypto sign ping status: {res.get('status')}")
    print("CRYPTO SIGN PING:", "PASS" if res.get("status") == "success" else "FAIL")
except Exception as e:  # noqa: BLE001
    print(f"crypto sign ping ERROR: {type(e).__name__}: {e}")
    print("CRYPTO SIGN PING: FAIL")

print(f"elapsed_s: {round(time.time() - t0, 2)}")
print("AC-01 OUT-OF-PROCESS RE-EXECUTION DONE")
