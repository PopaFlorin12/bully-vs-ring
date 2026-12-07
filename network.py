import heapq

DELAY = 1
TIMEOUT = 3


class Network:
    def __init__(self, n, node_class, verbose=False):
        self.n = n
        self.verbose = verbose
        self.time = 0
        self.messages = 0
        self.converged_at = 0
        self.order = 0
        self.events = []
        self.alive = set(range(1, n + 1))
        self.nodes = {i: node_class(i, self) for i in self.alive}

    def log(self, text):
        if self.verbose:
            print(f"  t={self.time:<4} {text}")

    def schedule(self, delay, action, *args):
        self.order += 1
        heapq.heappush(self.events, (self.time + delay, self.order, action, args))

    def timer(self, node, delay, action, *args):
        self.schedule(delay, self.fire, node, action, args)

    def fire(self, node, action, args):
        if node.id in self.alive:
            action(*args)

    def send(self, kind, source, target, data=None, on_fail=None):
        self.messages += 1
        self.log(f"{source.id} -> {target}  {kind} {data or ''}")
        self.schedule(DELAY, self.deliver, kind, source, target, data, on_fail)

    def deliver(self, kind, source, target, data, on_fail):
        if target in self.alive:
            self.nodes[target].receive(kind, source.id, data)
        elif on_fail:
            self.timer(source, TIMEOUT - DELAY, on_fail)

    def crash(self, node_id):
        self.alive.discard(node_id)
        self.log(f"nodul {node_id} a cazut")

    def set_leader(self, node, leader):
        if node.leader != leader:
            node.leader = leader
            self.converged_at = self.time
            self.log(f"nodul {node.id} stie ca liderul este {leader}")

    def run(self):
        while self.events:
            self.time, _, action, args = heapq.heappop(self.events)
            action(*args)
        return {self.nodes[i].leader for i in self.alive}
