"""Deterministic robustness tests for malformed and resource-heavy NOEMA input."""
import random
import unittest

from noema.interpreter import (
    MAX_EXPRESSION_NODES,
    MAX_INTEGER_DIGITS,
    MAX_STRING_CHARS,
    MAX_PARSE_NESTING,
    MAX_SOURCE_CHARS,
    MAX_TOKENS,
    NoemaError,
    NoemaSyntaxError,
    run,
)


class InterpreterResourceBoundaryTests(unittest.TestCase):
    def test_non_text_source_is_a_language_error(self):
        with self.assertRaises(NoemaSyntaxError):
            run(None)

    def test_source_character_limit_is_enforced(self):
        with self.assertRaises(NoemaSyntaxError):
            run(" " * (MAX_SOURCE_CHARS + 1))

    def test_token_limit_includes_newlines(self):
        source = "\n" * (MAX_TOKENS + 1)
        with self.assertRaises(NoemaSyntaxError):
            run(source)

    def test_integer_digit_limit_is_enforced(self):
        with self.assertRaises(NoemaSyntaxError):
            run("print " + "9" * (MAX_INTEGER_DIGITS + 1))

    def test_non_finite_decimal_literal_is_rejected(self):
        with self.assertRaises(NoemaSyntaxError):
            run("print " + "9" * 309 + ".0")

    def test_parenthesis_nesting_limit_is_enforced(self):
        depth = MAX_PARSE_NESTING + 1
        with self.assertRaises(NoemaSyntaxError):
            run("print " + "(" * depth + "1" + ")" * depth)

    def test_unary_nesting_limit_is_enforced(self):
        depth = MAX_PARSE_NESTING + 1
        with self.assertRaises(NoemaSyntaxError):
            run("print " + "-" * depth + "1")

    def test_expression_node_limit_is_enforced(self):
        terms = MAX_EXPRESSION_NODES + 1
        with self.assertRaises(NoemaSyntaxError):
            run("print " + " + ".join("1" for _ in range(terms)))


    def test_string_literals_count_toward_expression_node_limit(self):
        terms = (MAX_EXPRESSION_NODES + 1) // 2
        expression = " + ".join('"x"' for _ in range(terms))
        with self.assertRaises(NoemaSyntaxError):
            run("print " + expression)

    def test_computed_string_growth_is_bounded(self):
        statements = ['let s0 = "x"']
        doublings = MAX_STRING_CHARS.bit_length()
        for index in range(1, doublings + 1):
            statements.append(f"let s{index} = s{index - 1} + s{index - 1}")
        statements.append(f"print s{doublings}")
        with self.assertRaises(NoemaError):
            run("\n".join(statements))

    def test_computed_integer_growth_is_bounded(self):
        number = "9" * MAX_INTEGER_DIGITS
        with self.assertRaises(NoemaError):
            run(f"print {number} * {number}")

    def test_float_arithmetic_overflow_is_a_language_error(self):
        number = "9" * 308 + ".0"
        with self.assertRaises(NoemaError):
            run(f"print {number} * {number}")

    def test_large_integer_division_overflow_is_a_language_error(self):
        number = "9" * MAX_INTEGER_DIGITS
        with self.assertRaises(NoemaError):
            run(f"print {number} / 1")


class DeterministicMalformedInputFuzzTests(unittest.TestCase):
    def test_seeded_valid_expression_corpus_matches_independent_oracle(self):
        generator = random.Random(20261210)

        def expression(depth):
            if depth == 0 or generator.random() < 0.3:
                value = generator.randint(-9, 9)
                source = f"(-{abs(value)})" if value < 0 else str(value)
                return source, value

            left_source, left_value = expression(depth - 1)
            right_source, right_value = expression(depth - 1)
            operator = generator.choice(("+", "-", "*", "/"))
            if operator == "/":
                if right_value == 0:
                    right_source, right_value = "1", 1
                expected = left_value / right_value
            elif operator == "+":
                expected = left_value + right_value
            elif operator == "-":
                expected = left_value - right_value
            else:
                expected = left_value * right_value
            return f"({left_source} {operator} {right_source})", expected

        for case_number in range(500):
            source, expected = expression(4)
            result = run(f"print {source}")
            self.assertEqual(
                result.output,
                (str(expected),),
                msg=f"generated case {case_number}: {source}",
            )

    def test_seeded_random_source_never_leaks_host_exceptions(self):
        generator = random.Random(20261209)
        alphabet = (
            "abcdefghijklmnopqrstuvwxyz"
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            "0123456789"
            "_+-*/()=;#'\""
            " \t\r\n"
            "αβγ漢字🙂"
        )
        for case_number in range(1_000):
            length = generator.randrange(0, 160)
            source = "".join(generator.choice(alphabet) for _ in range(length))
            try:
                run(source)
            except NoemaError:
                continue
            except Exception as exc:  # The fuzz contract is no raw host exception.
                self.fail(
                    f"case {case_number} leaked {type(exc).__name__}: {exc}; "
                    f"source={source!r}"
                )


if __name__ == "__main__":
    unittest.main()
