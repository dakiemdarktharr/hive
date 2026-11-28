"""Comparable logical dispatch policies, backed by the SAME durable work graph.

Centralized active/active provides dispatcher failover only. It does not replicate SQLite,
model gateway, verifier, or the Colab VM. Episode inference remains serialized on one GPU.
"""
class PeerPull:
    name = "peer_pull"

    def assign(self, graph, task, peers, step):
        # Rotating first access prevents a permanent privileged recipient.
        ordered = peers[step % len(peers):] + peers[:step % len(peers)]
        for peer in ordered:
            lease = graph.claim(task, peer.identity, ttl=1800)
            if lease:
                return peer, lease
        raise RuntimeError("No runnable peer could claim task")


class CentralizedHA:
    name = "centralized_ha"

    def __init__(self):
        self.dispatchers = [True, True]
        self.dispatch_log = []

    def fail(self, index):
        self.dispatchers[index] = False

    def assign(self, graph, task, peers, step):
        # Durable task IDs, fencing and retry semantics are shared with peer pull.
        for dispatcher, alive in enumerate(self.dispatchers):
            if not alive:
                continue
            peer = peers[step % len(peers)]
            lease = graph.claim(task, peer.identity, ttl=1800)
            self.dispatch_log.append({"dispatcher": dispatcher, "task": task})
            if lease:
                return peer, lease
        raise RuntimeError("Dispatchers unavailable or work already leased")
