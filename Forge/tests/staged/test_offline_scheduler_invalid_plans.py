"""Exercise only Forge's real in-process scheduler; never run external commands."""
import re
import unittest

from forge_upgrade.dag import DagScheduler
from forge_upgrade.models import NodeStatus, PlanGraph, PlanNode, TaskPhase


def node(name, *dependencies):
    return PlanNode(name, name, "Local arithmetic fixture", TaskPhase.IMPLEMENT, dependencies)


class SchedulerPlanValidation(unittest.TestCase):
    def test_empty_graph_is_not_a_completed_build_even_before_validation(self):
        scheduler = DagScheduler(PlanGraph("empty-fixture", {}))
        self.assertFalse(scheduler.complete())
        self.assertEqual(scheduler.progress(), 0)
        self.assertEqual(scheduler.ready(), [])
        with self.assertRaisesRegex(ValueError, "no nodes"):
            scheduler.validate()

    def test_mismatched_persisted_node_identifier_produces_validation_not_key_error(self):
        broken = DagScheduler(PlanGraph("mismatched-fixture", {
            "base": node("base"), "next": node("not-next", "base"),
        }))
        with self.assertRaisesRegex(ValueError, "node key mismatch"):
            broken.validate()

    def test_missing_edge_and_cycle_remain_rejected(self):
        for nodes, error in [
            ({"base": node("base", "absent")}, "missing dependency: base->absent"),
            ({"base": node("base", "later"), "later": node("later", "base")}, "dependency cycle"),
        ]:
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, re.escape(error)):
                DagScheduler(PlanGraph("invalid-fixture", nodes)).validate()

    def test_valid_dependents_become_ready_once_and_complete_only_after_last_node(self):
        scheduler = DagScheduler(PlanGraph("valid-fixture", {
            "base": node("base"), "next": node("next", "base"),
        }))
        scheduler.validate()
        for name in ("base", "next"):
            self.assertFalse(scheduler.complete())
            self.assertEqual([n.node_id for n in scheduler.ready()], [name])
            self.assertEqual(scheduler.ready(), [])
            scheduler.mark_running(name)
            scheduler.mark_passed(name)
            self.assertEqual(scheduler.runtime[name].attempts, 1)
            self.assertEqual(scheduler.runtime[name].status, NodeStatus.PASSED)
        self.assertTrue(scheduler.complete())
        self.assertEqual(scheduler.progress(), 1)
