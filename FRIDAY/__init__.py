"""FRIDAY agent package.

FRG-045: makes ``FRIDAY.tests`` a distinct pytest package so
``FRIDAY/tests/conftest.py`` imports as ``FRIDAY.tests.conftest`` instead of
colliding with the other agents' ``tests.conftest`` in a full-repo run.
"""
