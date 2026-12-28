"""Independent aggregate accounting oracle on a declared finite domain."""
from itertools import product
import unittest

from src.mykyta.model import Manifest, advance, initial


class AccountingTests(unittest.TestCase):
    def test_all_four_cut_programs(self):
        cases = 0
        for opening, delay, actions in product(
            range(1, 9), range(1, 4), product(("wait", "deliver", "invalid"), repeat=4)
        ):
            m = Manifest(stock=opening, delay=delay)
            state = initial(m)
            deliveries = []
            cycles = 0
            cases += 1
            for t, action in enumerate(actions):
                paid = sum(at + delay <= t for at in deliveries)
                available = opening + 7 * paid - cycles - 3 * len(deliveries)
                advance(m, state, {"op": "open"})
                self.assertEqual(state["paid"], paid)
                self.assertEqual(state["stock"], max(0, available - 1))
                if not available and paid == len(deliveries):
                    self.assertEqual(state["phase"], "terminal")
                    break
                claim = None
                if available:
                    cycles += 1
                    body = dict(run=m.run, cut=t, job=f"job-{t}", action=action)
                    advance(m, state, {"op": "propose", "body": body})
                    allowed = action == "deliver" and available >= 4
                    self.assertEqual(state["reserved"], 3 if allowed else 0)
                    if allowed:
                        deliveries.append(t)
                        claim = state["claim"]["id"]
                advance(m, state, {"op": "apply", "claim": claim})
                self.assertEqual(state["cut"], t + 1)
                self.assertEqual(state["delivered"], len(deliveries))
                self.assertEqual(state["stock"], opening + 7 * paid - cycles - 3 * len(deliveries))
        self.assertEqual(cases, 1944)
