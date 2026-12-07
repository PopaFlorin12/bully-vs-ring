from bully import BullyNode
from network import Network
from ring import RingNode

ALGORITHMS = {"Bully": BullyNode, "Ring": RingNode}


def simulate(node_class, n, crashed, starters, crash_later=None, verbose=False):
    network = Network(n, node_class, verbose)
    network.alive -= set(crashed)
    for node in network.nodes.values():
        node.leader = n if n in crashed else n - 1
    for node_id in starters:
        network.schedule(0, network.nodes[node_id].start_election)
    if crash_later:
        node_id, moment = crash_later
        network.schedule(moment, network.crash, node_id)
    leaders = network.run()
    leader = leaders.pop() if len(leaders) == 1 else "EROARE"
    return leader, network.messages, network.converged_at


def show_demo():
    for name, node_class in ALGORITHMS.items():
        print(f"\n=== {name}: 5 noduri, liderul 5 a cazut, nodul 1 observa ===")
        leader, messages, time = simulate(node_class, 5, [5], [1], verbose=True)
        print(f"  REZULTAT: lider={leader}, mesaje={messages}, timp={time}")


def show_sizes():
    print("\n=== Scalare: liderul a cazut, nodul 1 observa ===")
    print(f"{'noduri':>6} | {'mesaje Bully':>12} | {'mesaje Ring':>11} | {'timp Bully':>10} | {'timp Ring':>9}")
    for n in [5, 10, 20, 50, 100]:
        _, bully_messages, bully_time = simulate(BullyNode, n, [n], [1])
        _, ring_messages, ring_time = simulate(RingNode, n, [n], [1])
        print(f"{n:>6} | {bully_messages:>12} | {ring_messages:>11} | {bully_time:>10} | {ring_time:>9}")


def show_failures():
    scenarios = {
        "Cade liderul 5, observa nodul 1": ([5], [1], None),
        "Cade liderul 5, observa nodul 4": ([5], [4], None),
        "Cade liderul 5, observa toate": ([5], [1, 2, 3, 4], None),
        "Cad nodurile 4 si 5": ([4, 5], [1], None),
        "Cade 5, apoi 4 in timpul alegerii": ([5], [1], (4, 3.5)),
        "Nodul 5 revine in retea": ([], [5], None),
    }
    print("\n=== Comportament la defectari (5 noduri) ===")
    print(f"{'scenariu':<34} | {'algoritm':<8} | {'lider':>6} | {'mesaje':>6} | {'timp':>4}")
    for title, scenario in scenarios.items():
        for name, node_class in ALGORITHMS.items():
            leader, messages, time = simulate(node_class, 5, *scenario)
            print(f"{title:<34} | {name:<8} | {leader:>6} | {messages:>6} | {time:>4}")


if __name__ == "__main__":
    show_demo()
    show_sizes()
    show_failures()
