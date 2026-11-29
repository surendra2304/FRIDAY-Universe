"""Forge agent package.

FRG-045: makes ``Forge.tests`` a distinct pytest package so
``Forge/tests/conftest.py`` imports as ``Forge.tests.conftest`` instead of
colliding with the other agents' ``tests.conftest`` in a full-repo run.
"""
