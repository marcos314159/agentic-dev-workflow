import json
from unittest.mock import Mock

from support import LocalCase
from workflowlib import context, routing, tasks
from workflowlib.local import Invalid


class RoutingTests(LocalCase):
    def setUp(self):
        super().setUp()
        self.init()
        self.move(tasks.add, "work", "Synthetic", 5, ["AC=Count items"])
        self.move(tasks.claim, "worker")
        self.move(context.manifest, "work", ["pilot/spec.md"])
        self.packet = self.move(context.handoff, "work", "worker")
        self.reply = {key: self.packet[key] for key in routing.BINDING}
        self.reply.update(status="ready", criteria=["AC"])

    def test_delegation_limit_and_provider_handoff(self):
        self.assertEqual(routing.route(self.packet, "simple", "low"), "local")
        self.assertEqual(routing.route(self.packet, "complex", "low"), "remote-review")
        self.assertEqual(routing.route(self.packet, "simple", "high"), "human")
        for change in ({"current": False}, {"more": True}, {"state": "completed"}):
            self.assertEqual(routing.route(dict(self.packet, **change), "simple", "low"), "refresh")
        paused = dict(self.reply, status="limit", criteria=[])
        adapter = Mock(side_effect=[json.dumps(obj).encode() for obj in (paused, self.reply)])
        self.assertEqual(routing.assess(self.packet, adapter(self.packet), {}), "paused")
        resumed = self.move(context.handoff, "work", "worker", self.packet["cursor"])
        self.assertEqual(routing.assess(resumed, adapter(resumed), {"AC": True}), "verified")
        self.assertEqual(self.move(tasks.listing)[0]["state"], "running")

    def test_bad_result_requests_review_or_fresh_handoff(self):
        def assess(reply, verified):
            return routing.assess(self.packet, json.dumps(reply).encode(), verified)
        for change in ({"criteria": []}, {"criteria": ["AC", "AC"]}, {"command": "synthetic"}, {"status": "other"}):
            self.assertEqual(assess(dict(self.reply, **change), {"AC": True}), "review")
        for change in ({"attempt": True}, {"revision": 0}, {"to": "other"}, {"cursor": 0}):
            self.assertEqual(assess(dict(self.reply, **change), {"AC": True}), "refresh")
        for oracle in (None, {}, {"AC": False}, {"AC": 1}):
            self.assertEqual(assess(self.reply, oracle), "review")
        for data in (b"{", b" " * 16385):
            self.assertEqual(routing.assess(self.packet, data, {"AC": True}), "review")
        self.move(tasks.unsuccessful, "work", 1, "recover")
        self.move(tasks.claim, "worker")
        self.packet = self.move(context.handoff, "work", "worker")
        self.assertEqual(assess(self.reply, {"AC": True}), "refresh")

    def test_advisory_references_stay_within_selected_catalog(self):
        for provider, allowed in (("graphify", "pilot/spec.md"), ("context7", "python-3.13/json"),
                                  ("openviking", "work/rev-2"), ("code-review", "AC")):
            data = json.dumps({"ref": allowed}).encode()
            self.assertEqual(routing.reference(provider, data, {allowed}), allowed)
            with self.assertRaises(Invalid):
                routing.reference(provider, data, {"another-ref"})
            with self.assertRaises(Invalid):
                routing.reference(provider, b'{"ref":"AC","command":"other"}', {allowed})
