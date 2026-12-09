# NOEMA Core Grammar — Draft 0.1

**Status:** Provisional grammar for the first executable kernel.  
**Normative scope:** Only the constructs listed here.  
**Implementation:** Experimental Python reference interpreter.

This grammar is deliberately small. It is not the complete grammar for NOEMA's communicative or semantic layer.

## 1. Lexical conventions

- Source text is Unicode.
- Identifiers may contain Unicode letters, digits, and underscores, and must not begin with a digit.
- Identifiers are case-sensitive.
- The keywords \`let\`, \`print\`, \`true\`, and \`false\` are reserved and cannot be binding names.
- Numbers are decimal integers or decimal fractions with digits on both sides of the decimal point.
- Strings may use single or double quotes. The draft escape set is `\\`, `\"`, `\'`, `\n`, `\r`, `\t`, `\0`, `\u` followed by four hexadecimal digits, and `\U` followed by eight hexadecimal digits. Unicode escapes must denote scalar values; surrogates and values above U+10FFFF are rejected. Literal newlines inside strings are not permitted. Unsupported or malformed escapes are syntax errors.
- A hash (\`#\`) begins a line comment.
- Statements are separated by a newline or semicolon; LF and CRLF line endings are accepted by the reference interpreter.
- Spaces and tabs are insignificant outside strings.
- Unicode normalization, confusable-character handling, and exact identifier conformance are open specification issues.

## 2. EBNF

\`\`\`ebnf
program        = { separator }, [ statement, { separator, statement } ], { separator } ;
separator      = newline | ";" ;
statement      = binding | output ;
binding        = "let", identifier, "=", expression ;
output         = "print", expression ;

expression     = additive ;
additive       = multiplicative, { ("+" | "-"), multiplicative } ;
multiplicative = unary, { ("*" | "/"), unary } ;
unary          = { "+" | "-" }, primary ;
primary        = number
               | string
               | "true"
               | "false"
               | identifier
               | "(", { newline }, expression, { newline }, ")" ;
\`\`\`

This EBNF omits lexical productions for identifiers, numbers, strings, and comments; those details are described above and will be formalised further.

## 3. Examples

Valid:

\`\`\`noema
let answer = 6 * 7
print answer

let greeting = "γειά" + " σου"
print greeting

let νόημα = 42
print νόημα
\`\`\`

Invalid in draft 0.1:

\`\`\`noema
let 2fast = 10       # identifier cannot begin with a digit
print unknown_name  # name is not defined
let x = 1
let x = 2            # duplicate binding in the same program scope
let true = 1         # reserved keyword cannot be a binding name
\`\`\`

## 4. Precedence and associativity

From highest to lowest:
1. Parentheses and primary expressions
2. Unary \`+\` and \`-\`
3. \`*\` and \`/\`
4. \`+\` and \`-\`

Binary operators are left-associative. Thus \`8 / 4 / 2\` means \`(8 / 4) / 2\`.

## 5. Deliberate omissions

The grammar does not yet define:
- functions, blocks, modules, imports, or user-defined types;
- conditionals, loops, pattern matching, or concurrency;
- declarations for concepts, lexicons, or contexts;
- natural-language or mixed-representation expressions;
- comments other than line comments;
- multiline string literals.

These omissions are intentional, not promises that the features will be added.
