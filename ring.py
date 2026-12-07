from network import TIMEOUT


class RingNode:
    def __init__(self, node_id, network):
        self.id = node_id
        self.network = network
        self.leader = None
        self.running = False
        self.round = 0

    def start_election(self):
        self.running = True
        self.round += 1
        self.forward("ELECTION", [self.id])
        self.network.timer(self, 2 * self.network.n * TIMEOUT, self.check_leader, self.round)

    def check_leader(self, round_number):
        if self.running and self.round == round_number:
            self.start_election()

    def forward(self, kind, data, step=1):
        target = (self.id - 1 + step) % self.network.n + 1
        self.network.send(kind, self, target, data, lambda: self.skip(kind, data, step, target))

    def skip(self, kind, data, step, target):
        if kind == "COORDINATOR" and target == self.leader:
            self.start_election()
        else:
            self.forward(kind, data, step + 1)

    def receive(self, kind, source, data):
        if kind == "ELECTION":
            if self.id in data:
                self.accept(max(data))
                self.forward("COORDINATOR", [self.leader, [self.id]])
            else:
                self.forward("ELECTION", data + [self.id])
        elif kind == "COORDINATOR":
            leader, visited = data
            if self.id not in visited:
                self.accept(leader)
                self.forward("COORDINATOR", [leader, visited + [self.id]])

    def accept(self, leader):
        self.running = False
        self.network.set_leader(self, leader)
