import unittest

from prototype import (
    Edge, Situation, decode_cycle, decode_graph, decode_mathematical,
    decode_sequence, encode_cycle, encode_graph, encode_mathematical,
    encode_sequence, round_trip,
)


class RepresentationComparisonTests(unittest.TestCase):
    def setUp(self):
        self.situation = Situation(
            nodes=frozenset({"A", "B", "C", "D"}),
            edges=frozenset({
                Edge("A", "B"), Edge("B", "C"), Edge("C", "D"),
                Edge("D", "A"), Edge("A", "C"),
            }),
            cycle_order=("A", "B", "C", "D"),
        )

    def test_all_four_forms_reconstruct_same_structure(self):
        for form in ("sequential", "graph", "cyclic", "mathematical"):
            with self.subTest(form=form):
                self.assertEqual(round_trip(self.situation, form).canonical(),
                                 self.situation.canonical())

    def test_sequential_round_trip(self):
        self.assertEqual(decode_sequence(encode_sequence(self.situation)).canonical(),
                         self.situation.canonical())

    def test_graph_round_trip_preserves_isolated_nodes(self):
        value = Situation(
            nodes=frozenset({"A", "B", "C"}),
            edges=frozenset({Edge("A", "B")}),
        )
        self.assertEqual(decode_graph(encode_graph(value)).canonical(), value.canonical())

    def test_cycle_requires_explicit_order(self):
        value = Situation(self.situation.nodes, self.situation.edges)
        with self.assertRaises(ValueError):
            encode_cycle(value)

    def test_cycle_order_must_be_present_in_edges(self):
        value = Situation(self.situation.nodes, self.situation.edges, ("A", "C", "B", "D"))
        with self.assertRaises(ValueError):
            encode_cycle(value)

    def test_malformed_cycle_is_rejected(self):
        with self.assertRaises(ValueError):
            decode_cycle("ring: A>B>C\nchords: ")

    def test_malformed_graph_is_rejected(self):
        with self.assertRaises(ValueError):
            decode_graph("V: A,B\nA: B")

    def test_unknown_mathematical_endpoint_is_rejected(self):
        with self.assertRaises(ValueError):
            decode_mathematical("V={A,B}\nR={(A,C)}")

    def test_unknown_representation_is_rejected(self):
        with self.assertRaises(ValueError):
            round_trip(self.situation, "spiral")

    def test_duplicate_cycle_node_is_rejected(self):
        with self.assertRaises(ValueError):
            decode_cycle("ring: A>B>A>C>A\nchords: ")


if __name__ == "__main__":
    unittest.main()
