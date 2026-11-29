"""Cortex agent package.

FRG-045: makes ``Cortex.tests`` a distinct pytest package so
``Cortex/tests/conftest.py`` imports as ``Cortex.tests.conftest`` instead of
colliding with the other agents' ``tests.conftest`` in a full-repo run.
"""
