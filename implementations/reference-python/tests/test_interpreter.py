import unittest

from noema import NoemaError, run


class InterpreterTests(unittest.TestCase):
    def test_precedence_and_variables(self):
        result = run("let answer = 2 + 3 * 4\nprint answer")
        self.assertEqual(result.output, ("14",))
        self.assertEqual(result.variables["answer"], 14)

    def test_parentheses_and_unary(self):
        result = run("let value = -(2 + 3) * 2; print value")
        self.assertEqual(result.output, ("-10",))

    def test_strings_and_booleans(self):
        result = run(
            'let greeting = "noe" + "ma"\n'
            'let ready = true\n'
            'print greeting\n'
            'print ready'
        )
        self.assertEqual(result.output, ("noema", "true"))

    def test_unicode_identifiers_are_supported(self):
        result = run("let νόημα = 42\nprint νόημα")
        self.assertEqual(result.output, ("42",))

    def test_reserved_words_cannot_be_binding_names(self):
        with self.assertRaises(NoemaError):
            run("let true = 1")

    def test_crlf_line_endings_are_supported(self):
        result = run("let answer = 42\r\nprint answer\r\n")
        self.assertEqual(result.output, ("42",))

    def test_unknown_name_is_rejected(self):
        with self.assertRaises(NoemaError):
            run("print missing")

    def test_duplicate_binding_is_rejected(self):
        with self.assertRaises(NoemaError):
            run("let x = 1\nlet x = 2")

    def test_division_by_zero_is_rejected(self):
        with self.assertRaises(NoemaError):
            run("print 1 / 0")

    def test_invalid_character_is_rejected(self):
        with self.assertRaises(NoemaError):
            run("print @")

    def test_malformed_string_escape_is_reported_as_language_error(self):
        with self.assertRaises(NoemaError):
            run(r'print "\x"')

    def test_parenthesized_expression_may_span_lines(self):
        result = run("""let answer = (
 2 + 3
)
print answer""")
        self.assertEqual(result.output, ("5",))

    def test_noema_string_escapes_are_decoded(self):
        result = run(r'print "line\nnext"; print "\u03B1"')
        self.assertEqual(result.output, ("line\nnext", "α"))

    def test_literal_newline_inside_string_is_rejected(self):
        with self.assertRaises(NoemaError):
            run('print "first\nsecond"')

    def test_invalid_unicode_scalar_escape_is_rejected(self):
        with self.assertRaises(NoemaError):
            run(r'print "\uD800"')


    def test_backslash_and_quote_escapes_are_decoded(self):
        result = run(r'print "a\\b"; print "say \"hi\""')
        self.assertEqual(result.output, ("a\\b", 'say "hi"'))


if __name__ == "__main__":
    unittest.main()
