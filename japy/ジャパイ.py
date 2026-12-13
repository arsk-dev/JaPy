import builtins
import io
import keyword
import re
import tokenize
from collections.abc import Callable

KEYWORDS = keyword.kwlist

JAPY_KEYWORD_MAP = {
    # --- Logical and Constants ---
    "トゥルー": "True",
    "フォルス": "False",
    "ノン": "None",
    # --- Control Flow ---
    "イフ": "if",
    "エリフ": "elif",
    "エルス": "else",
    "フォー": "for",
    "ホワイル": "while",
    "ブレーク": "break",
    "コンティニュー": "continue",
    # --- Functions and Classes ---
    "デフ": "def",
    "クラス": "class",
    "リターン": "return",
    "イールド": "yield",
    "ラムダ": "lambda",
    # --- Operators ---
    "アンド": "and",
    "オア": "or",
    "ノット": "not",
    "イン": "in",
    "イズ": "is",
    # --- Error Handling ---
    "トライ": "try",
    "エクセプト": "except",
    "ファイナリー": "finally",
    "レイズ": "raise",
    # --- Modules and Scope ---
    "インポート": "import",
    "フロム": "from",
    "アズ": "as",
    "グローバル": "global",
    "ノンローカル": "nonlocal",
    # --- Async ---
    "エイシンク": "async",
    "アウェイト": "await",
    # --- Miscellaneous ---
    "パス": "pass",
    "デル": "del",
    "ウィズ": "with",
    "アサート": "assert",
}

PYTHON_TO_JAPY_MAP = {value: key for key, value in JAPY_KEYWORD_MAP.items()}

BUILTIN_FUNCTIONS = sorted(
    [
        name
        for name in dir(builtins)
        if not name.startswith("_")
        and callable(getattr(builtins, name))
        and not isinstance(getattr(builtins, name), type)
    ]
)

# Common built-in types that are frequently used as functions
BUILTIN_TYPES = sorted(
    [
        "bool",
        "int",
        "float",
        "str",
        "list",
        "tuple",
        "dict",
        "set",
        "frozenset",
        "bytes",
        "bytearray",
        "complex",
        "enumerate",
        "filter",
        "map",
        "range",
        "reversed",
        "slice",
        "zip",
        "memoryview",
        "object",
        "type",
        "super",
        "property",
        "classmethod",
        "staticmethod",
    ]
)

# All built-in objects that should have Japanese translations
ALL_BUILTINS = BUILTIN_FUNCTIONS + BUILTIN_TYPES

JAPY_BUILTINS_MAP = {
    # --- I/O and Interaction ---
    "プリント": "print",
    "インプット": "input",
    "ヘルプ": "help",
    # --- Data Structure & Collection ---
    "レン": "len",
    "サム": "sum",
    "マックス": "max",
    "ミン": "min",
    "ソーテッド": "sorted",
    "リバースド": "reversed",
    "ディル": "dir",
    # --- Functional / Iteration Tools ---
    "オール": "all",
    "エニー": "any",
    "マップ": "map",
    "フィルター": "filter",
    "ジップ": "zip",
    "スライス": "slice",
    "イター": "iter",
    "ネクスト": "next",
    "エイター": "aiter",
    "エイネクスト": "anext",
    "レンジ": "range",
    # --- Math & Numbers ---
    "エービーエス": "abs",
    "パウ": "pow",
    "ラウンド": "round",
    "ディブモッド": "divmod",
    # --- Object & Attribute ---
    "イズインスタンス": "isinstance",
    "イズサブクラス": "issubclass",
    "ハズアトリブ": "hasattr",
    "ゲットアトリブ": "getattr",
    "セットアトリブ": "setattr",
    "デルアトリブ": "delattr",
    # --- Representation & Encoding ---
    "アスキー": "ascii",
    "ビン": "bin",
    "レップ": "repr",
    "フォーマット": "format",
    "ヘックス": "hex",
    "オクト": "oct",
    "キャラ": "chr",
    "オーアールディー": "ord",
    # --- Other Core Functions ---
    "コーラブル": "callable",
    "コンパイル": "compile",
    "エバル": "eval",
    "エグゼック": "exec",
    "グローバルズ": "globals",
    "ハッシュ": "hash",
    "アイディー": "id",
    "ローカルズ": "locals",
    "オープン": "open",
    "バーズ": "vars",
    # --- Built-in Types ---
    "ブール": "bool",
    "イント": "int",
    "フロート": "float",
    "ストリング": "str",
    "リスト": "list",
    "タプル": "tuple",
    "ディクト": "dict",
    "セット": "set",
    "フローズンセット": "frozenset",
    "バイツ": "bytes",
    "バイトアレイ": "bytearray",
    "コンプレックス": "complex",
    "エニュメレート": "enumerate",
    "メモリビュー": "memoryview",
    # --- Advanced Types ---
    "オブジェクト": "object",
    "タイプ": "type",
    "スーパー": "super",
    "プロパティ": "property",
    "クラスメソッド": "classmethod",
    "スタティックメソッド": "staticmethod",
    # --- REPL/Environment Specific ---
    "ブレークポイント": "breakpoint",
    "コピーライト": "copyright",
    "クレジッツ": "credits",
    "エグジット": "exit",
    "ライセンス": "license",
    "クイット": "quit",
}

BUILTINS_PYTHON_TO_JAPY_MAP = {value: key for key, value in JAPY_BUILTINS_MAP.items()}

# Symbol mapping dictionary - supports Japanese symbol replacement
JAPY_SYMBOL_MAP = {
    # --- Brackets ---
    "（": "(",
    "）": ")",
    "【": "[",
    "】": "]",
    "｛": "{",
    "｝": "}",
    # --- Quotes ---
    "「": '"',
    "」": '"',
    "『": "'",
    "』": "'",
    # --- Punctuation ---
    "、": ",",
    "。": ".",
    "：": ":",
    "；": ";",
    "！": "!",
    "？": "?",
    "…": "...",
    # --- Operators ---
    "＋": "+",
    "－": "-",
    "×": "*",
    "÷": "/",
    "＝": "=",
    "＜": "<",
    "＞": ">",
    "％": "%",
    "＃": "#",
    "＠": "@",
    "＆": "&",
    "｜": "|",
    "＾": "^",
    "～": "~",
    "￥": "\\",
    # --- Other symbols ---
    "＿": "_",
    "＄": "$",
    "＊": "*",
    "／": "/",
    "＼": "\\",
    "・": ".",
}

# Full-width number mapping
JAPY_NUMBER_MAP = {
    "０": "0",
    "１": "1",
    "２": "2",
    "３": "3",
    "４": "4",
    "５": "5",
    "６": "6",
    "７": "7",
    "８": "8",
    "９": "9",
}

# Reverse mapping
SYMBOL_PYTHON_TO_JAPY_MAP = {value: key for key, value in JAPY_SYMBOL_MAP.items()}


# Check if all keywords are in JAPY_KEYWORD_MAP
def check_keywords():
    for word in KEYWORDS:
        if word not in PYTHON_TO_JAPY_MAP:
            raise ValueError(f"Keyword '{word}' not found in JAPY_KEYWORD_MAP")
    print("All keywords are in JAPY_KEYWORD_MAP")


# Check if all built-in functions are in JAPY_BUILTINS_MAP
def check_builtin_functions():
    missing = []
    for word in BUILTIN_FUNCTIONS:
        if word not in BUILTINS_PYTHON_TO_JAPY_MAP:
            missing.append(word)

    if missing:
        raise ValueError(
            f"Built-in functions not found in JAPY_BUILTINS_MAP: {missing}"
        )
    print("All built-in functions are in JAPY_BUILTINS_MAP")


# Check if all built-in types are in JAPY_BUILTINS_MAP
def check_builtin_types():
    missing = []
    for word in BUILTIN_TYPES:
        if word not in BUILTINS_PYTHON_TO_JAPY_MAP:
            missing.append(word)

    if missing:
        raise ValueError(f"Built-in types not found in JAPY_BUILTINS_MAP: {missing}")
    print("All built-in types are in JAPY_BUILTINS_MAP")


# Check if all built-ins (functions + types) are in JAPY_BUILTINS_MAP
def check_builtins():
    check_builtin_functions()
    check_builtin_types()

    # Additional comprehensive check
    missing = []
    for word in ALL_BUILTINS:
        if word not in BUILTINS_PYTHON_TO_JAPY_MAP:
            missing.append(word)

    if missing:
        raise ValueError(f"Built-ins not found in JAPY_BUILTINS_MAP: {missing}")

    print(f"All {len(ALL_BUILTINS)} built-ins are in JAPY_BUILTINS_MAP")
    print(f"  - Functions: {len(BUILTIN_FUNCTIONS)}")
    print(f"  - Types: {len(BUILTIN_TYPES)}")
    print(f"  - Total mappings: {len(JAPY_BUILTINS_MAP)}")


JAPY_TRANSLATION_MAP = {**JAPY_KEYWORD_MAP, **JAPY_BUILTINS_MAP}


# JaPy string delimiters: opening bracket -> (closing bracket, Python quote)
JAPY_QUOTES = {"「": ("」", '"'), "『": ("』", "'")}

# A string prefix (f, r, b, rb, ...) directly before a quote, not part of a name
_STRING_PREFIX = re.compile(r"(?<!\w)[rRbBfFuU]{1,2}$")

# Longest words first, so that e.g. イズインスタンス wins over イズ
_WORD_PATTERNS = [
    (re.compile(r"\b" + re.escape(japy_word) + r"\b"), JAPY_TRANSLATION_MAP[japy_word])
    for japy_word in sorted(JAPY_TRANSLATION_MAP, key=len, reverse=True)
]


def _replace_symbols(code: str) -> str:
    """Replace full-width numbers and symbols in a piece of code."""
    for japy_number, python_number in JAPY_NUMBER_MAP.items():
        code = code.replace(japy_number, python_number)
    # Sort by length descending to avoid partial replacement issues
    for japy_symbol in sorted(JAPY_SYMBOL_MAP, key=len, reverse=True):
        code = code.replace(japy_symbol, JAPY_SYMBOL_MAP[japy_symbol])
    return code


def _replace_words(code: str) -> str:
    """Replace keywords and builtins in a piece of code, by whole word."""
    for pattern, python_word in _WORD_PATTERNS:
        code = pattern.sub(python_word, code)
    return code


def _find_japy_string_end(source: str, start: int) -> int | None:
    """End index of the 「…」/『…』 string opening at start; nested pairs are text."""
    opening = source[start]
    closing = JAPY_QUOTES[opening][0]
    depth = 0
    for index in range(start, len(source)):
        if source[index] == opening:
            depth += 1
        elif source[index] == closing:
            depth -= 1
            if depth == 0:
                return index + 1
    return None


def _find_python_string_end(source: str, start: int) -> int | None:
    """End index of the '…' / "…" / triple-quoted string opening at start."""
    quote = source[start]
    delimiter = quote * 3 if source.startswith(quote * 3, start) else quote
    index = start + len(delimiter)
    while index < len(source):
        if source[index] == "\\":
            index += 2
            continue
        if len(delimiter) == 1 and source[index] == "\n":
            return None
        if source.startswith(delimiter, index):
            return index + len(delimiter)
        index += 1
    return None


def _translate_fstring_body(
    body: str, translate: Callable[[str], str], escape: Callable[[str], str]
) -> str:
    """Translate the {expressions} of an f-string body; escape the text between."""
    result: list[str] = []
    text: list[str] = []
    index = 0
    while index < len(body):
        char = body[index]
        if char in "{}" and body.startswith(char * 2, index):
            text.append(char * 2)
            index += 2
            continue
        if char == "{":
            depth, end = 1, index + 1
            while end < len(body) and depth:
                if body[end] == "{":
                    depth += 1
                elif body[end] == "}":
                    depth -= 1
                end += 1
            if depth == 0:
                result.append(escape("".join(text)))
                text = []
                expression = body[index + 1 : end - 1]
                result.append(
                    "{" + _translate_code_segments(expression, translate) + "}"
                )
                index = end
                continue
        text.append(char)
        index += 1
    result.append(escape("".join(text)))
    return "".join(result)


def _convert_string(prefix: str, literal: str, translate: Callable[[str], str]) -> str:
    """Turn one string literal into Python, keeping its text as written."""
    if literal[0] in JAPY_QUOTES:
        quote = JAPY_QUOTES[literal[0]][1]
        body = literal[1:-1]
        delimiter = quote * 3 if "\n" in body else quote

        def escape(text: str) -> str:
            # The text may hold the quote we now delimit with: escape it
            return re.sub(r"(?<!\\)" + quote, "\\" + quote, text)

    else:
        delimiter = literal[:3] if literal.startswith(literal[0] * 3) else literal[0]
        body = literal[len(delimiter) : -len(delimiter)]

        def escape(text: str) -> str:
            return text

    if "f" in prefix.lower():
        body = _translate_fstring_body(body, translate, escape)
    else:
        body = escape(body)
    return prefix + delimiter + body + delimiter


def _translate_code_segments(source: str, translate: Callable[[str], str]) -> str:
    """
    Apply translate() to the code in source, but not to the text of strings or
    comments: 「…」 and 『…』 become Python string literals with their contents
    unchanged, and only the {expressions} of f-strings are translated.
    """
    result: list[str] = []
    code_start = 0
    index = 0
    while index < len(source):
        char = source[index]
        if char in "#＃":
            end = source.find("\n", index)
            end = len(source) if end == -1 else end
            result.append(translate(source[code_start:index]))
            result.append("#" + source[index + 1 : end])
            index = code_start = end
            continue
        if char in JAPY_QUOTES or char in "\"'":
            if char in JAPY_QUOTES:
                end = _find_japy_string_end(source, index)
            else:
                end = _find_python_string_end(source, index)
            if end is None:
                # Unterminated: leave it to translate() like any other code
                index += 1
                continue
            prefix = _STRING_PREFIX.search(source[code_start:index])
            prefix_start = index - len(prefix.group()) if prefix else index
            result.append(translate(source[code_start:prefix_start]))
            result.append(
                _convert_string(
                    source[prefix_start:index], source[index:end], translate
                )
            )
            index = code_start = end
            continue
        index += 1
    result.append(translate(source[code_start:]))
    return "".join(result)


def transpile_japy(source_code: str, strict: bool = False) -> str:
    """
    Translates a JaPy source code string into an equivalent Python source string.

    Args:
        source_code: The JaPy source code to translate
        strict: If True, use tokenizer for more precise translation

    This function replaces JaPy keywords, function names, numbers, and symbols
    with their Python equivalents. The text of strings and comments is left as
    written in both modes; only their delimiters (「」『』＃) are converted.
    """
    if strict:
        return transpile_japy_strict(source_code)
    else:
        return transpile_japy_simple(source_code)


def transpile_japy_simple(source_code: str) -> str:
    """
    Simple mode: replaces symbols and whole words with regular expressions,
    in the code between strings and comments.
    """
    return _translate_code_segments(
        source_code, lambda code: _replace_words(_replace_symbols(code))
    )


def transpile_japy_strict(source_code: str) -> str:
    """
    Strict mode: Uses Python's tokenizer for more accurate code transformation.
    After the symbols are converted, the code is tokenized and only NAME tokens
    are replaced, so keywords are matched exactly as Python sees them.
    """
    original_source = source_code
    source_code = _translate_code_segments(source_code, _replace_symbols)

    def tokenize_code(code: str) -> list[tokenize.TokenInfo]:
        try:
            tokens = list(tokenize.tokenize(io.BytesIO(code.encode("utf-8")).readline))
            return tokens
        except tokenize.TokenError:
            return []

    def detokenize(tokens: list[tokenize.TokenInfo]) -> str:
        # untokenize restores the whitespace between tokens from their original
        # positions, so `デフ 挨拶` becomes `def 挨拶` rather than `def挨拶`.
        # Dropping the ENCODING token makes it return str instead of bytes.
        return tokenize.untokenize(
            token for token in tokens if token.type != tokenize.ENCODING
        )

    tokens = tokenize_code(source_code)
    if not tokens:
        return transpile_japy_simple(original_source)

    processed_tokens = []
    for token in tokens:
        if token.type == tokenize.NAME:
            if token.string in JAPY_TRANSLATION_MAP:
                processed_tokens.append(
                    token._replace(string=JAPY_TRANSLATION_MAP[token.string])
                )
            else:
                processed_tokens.append(token)
        else:
            processed_tokens.append(token)
    return detokenize(processed_tokens)


SOURCE_CODE = """
デフ メイン():
    プリント('ハロー、ジャパイ！')
メイン()
"""

if __name__ == "__main__":
    check_keywords()
    check_builtins()
    python_code = transpile_japy(SOURCE_CODE)
    print(python_code)
    exec(python_code)
