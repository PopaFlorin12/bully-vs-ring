from network import TIMEOUT


class BullyNode:
    def __init__(self, node_id, network):
        self.id = node_id
        self.network = network
        self.leader = None
        self.running = False
        self.got_ok = False
        self.round = 0

    def start_election(self):
        if self.running:
            return
        self.running = True
        self.got_ok = False
        self.round += 1
        higher = range(self.id + 1, self.network.n + 1)
        if not higher:
            self.become_leader()
            return
        for target in higher:
            self.network.send("ELECTION", self, target)
        self.network.timer(self, TIMEOUT, self.check_ok, self.round)
        self.network.timer(self, 3 * TIMEOUT, self.check_leader, self.round)

    def check_ok(self, round_number):
        if self.running and self.round == round_number and not self.got_ok:
            self.become_leader()

    def check_leader(self, round_number):
        if self.running and self.round == round_number:
            self.running = False
            self.start_election()

    def become_leader(self):
        self.running = False
        self.network.set_leader(self, self.id)
        for target in range(1, self.id):
            self.network.send("COORDINATOR", self, target)

    def receive(self, kind, source, data):
        if kind == "ELECTION":
            self.network.send("OK", self, source)
            self.start_election()
        elif kind == "OK":
            self.got_ok = True
        elif kind == "COORDINATOR":
            self.running = False
            self.network.set_leader(self, source)
