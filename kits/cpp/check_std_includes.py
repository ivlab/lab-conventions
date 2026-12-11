#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
# Written in 2026 by the Interactive Visualization Lab at the University of
# Minnesota. To the extent possible under law, the authors have waived all
# copyright and related rights to this file (CC0 1.0; see LICENSE).
#
# Original Author(s) of this File:
#    Dan Keefe, 2026, University of Minnesota
#
# Provenance:
#    Copied (2026) from OpenUp, tools/check_std_includes.py.
#
# check_std_includes.py -- a file that calls a standard library function
# includes the header that declares it, rather than getting it through
# some other header that happens to include it.
#
#   python3 tools/check_std_includes.py FILE...
#   python3 tools/check_std_includes.py --file-list LIST
#   python3 tools/check_std_includes.py --added-lines JSON FILE...
#   python3 tools/check_std_includes.py --self-test
#
# Which standard header brings in which other one differs between
# libstdc++, libc++ and MSVC's library, so a missing include that compiles
# on one machine fails on the next: <cmath> most of all, which libc++ (a
# Mac) supplies through <string> and friends and libstdc++ (Linux) does
# not. cpplint's own include-what-you-use rule knows the containers and
# algorithms (<string>, <vector>, <algorithm>, ...) but no C function, so
# std::sin without <cmath> passes it. This check covers what it does not,
# from the RULES table below; add a row when another header bites.
#
# A .cc may rely on its own header (foo.cc on foo.h beside it), as cpplint
# allows. Comments and string literals are ignored. Output is cpplint's
# format, `path:line:  message  [category] [confidence]`, one line per
# file and missing header, and the last line is "Total errors found: N".
# Exits 1 when it finds any. Run by tools/lab/cpp/lint_cpp.py (so by the
# lab pre-commit hook and lint CI) and by projects' own lint targets.
import argparse
import json
import os
import re
import sys

CATEGORY = "build/include_what_you_use_std"

_MATH = (
    "fabs sqrt cbrt sin cos tan asin acos atan atan2 sinh cosh tanh asinh "
    "acosh atanh exp exp2 expm1 log log2 log10 log1p pow hypot floor ceil "
    "round lround llround trunc fmod remainder fmin fmax fma fdim copysign "
    "isnan isinf isfinite isnormal signbit nextafter modf frexp ldexp erf "
    "erfc tgamma lgamma").split()
# The float spellings of the C functions, unqualified, as C code and some
# ports call them: sinf(x), fabsf(x), atan2(y, x), ...
_C_MATH = [name + "f" for name in _MATH
           if name not in ("isnan", "isinf", "isfinite", "isnormal",
                           "signbit", "lround", "llround")] + [
    "fabs", "atan2", "hypot", "fmod", "sqrtl"]


def _alternatives(names):
    if isinstance(names, str):
        names = names.split()
    return "|".join(sorted(names, key=len, reverse=True))


def _call(names, qualified):
    """A regex for a call of one of `names`: `std::name(` when qualified,
    otherwise a bare `name(` that is not a member or another namespace's."""
    if qualified:
        return re.compile(r"\bstd::(%s)\s*\(" % _alternatives(names))
    return re.compile(r"(?<![\w.:>])(%s)\s*\(" % _alternatives(names))


def _std(names):
    """A regex for any use of `std::name`: a call, a type, a namespace."""
    return re.compile(r"\bstd::(%s)\b" % _alternatives(names))


def _bare(names):
    """A regex for a bare `name` (a C type or macro) that is not a member,
    another namespace's, or part of a longer word."""
    return re.compile(r"(?<![\w.:>])(%s)\b" % _alternatives(names))


# (headers any one of which declares the name, usage regex). The message
# names the first header. A second header is listed only where the
# standard guarantees it brings the name in (<stdexcept> includes
# <exception>), where the C spelling serves (<math.h> for <cmath>), or
# where the name has two homes (std::abs, std::remove). Names cpplint's
# own rule already checks (containers, smart pointers, std::min/max/sort/
# move/swap, std::numeric_limits) are left to it, so nothing is reported
# twice. The headers are those whose indirect inclusion differs between
# libstdc++, libc++ and MSVC's library: GCC 13 stopped <string> pulling
# in <cstdint>; libc++ brings <cmath>, <cstring> and <sstream> in
# through <string> and friends, which libstdc++ does not; MSVC wants
# <algorithm> and <iterator> where the others get them transitively.
RULES = [
    (("cmath", "math.h"), _call(_MATH, qualified=True)),
    (("cmath", "math.h"), _call(_C_MATH, qualified=False)),
    # std::abs of an integer is <cstdlib>'s; of a float, <cmath>'s. Either
    # header declares some std::abs, and which one a call needs depends on
    # its argument's type, which a regex cannot see.
    (("cmath", "cstdlib", "math.h", "stdlib.h"),
     _call(["abs"], qualified=True)),
    (("cstdint", "stdint.h"),
     _std("int8_t int16_t int32_t int64_t uint8_t uint16_t uint32_t "
          "uint64_t intptr_t uintptr_t intmax_t uintmax_t")),
    (("cstdint", "stdint.h"),
     _bare("int8_t int16_t int32_t int64_t uint8_t uint16_t uint32_t "
           "uint64_t intptr_t uintptr_t INT8_MAX INT16_MAX INT32_MAX "
           "INT64_MAX INT32_MIN INT64_MIN UINT8_MAX UINT16_MAX UINT32_MAX "
           "UINT64_MAX")),
    (("cstring", "string.h"),
     _std("memcpy memset memcmp memmove memchr strlen strcmp strncmp "
          "strcpy strncpy strcat strchr strrchr strstr strerror")),
    (("cstring", "string.h"),
     _call("memcpy memset memcmp memmove memchr strlen strcmp strncmp "
           "strcpy strncpy strcat strchr strrchr strstr strerror",
           qualified=False)),
    (("cstdlib", "stdlib.h"),
     _std("exit abort getenv malloc calloc realloc free atoi atof atol "
          "strtol strtoul strtoll strtoull strtod strtof system rand srand "
          "qsort")),
    (("cstdlib", "stdlib.h"), _bare("EXIT_SUCCESS EXIT_FAILURE")),
    (("cstdio", "stdio.h"),
     _std("printf fprintf snprintf sprintf fopen fclose fread fwrite fgets "
          "fputs puts sscanf fflush perror FILE")),
    (("cstdio", "stdio.h"),
     _call("printf fprintf snprintf sprintf fopen fclose fread fwrite fgets "
           "fputs puts sscanf fflush perror", qualified=False)),
    (("cassert", "assert.h"), _call(["assert"], qualified=False)),
    (("climits", "limits.h"),
     _bare("CHAR_BIT INT_MAX INT_MIN UINT_MAX LONG_MAX LONG_MIN ULONG_MAX "
           "LLONG_MAX SHRT_MAX")),
    (("cfloat", "float.h"),
     _bare("FLT_MAX FLT_MIN FLT_EPSILON DBL_MAX DBL_MIN DBL_EPSILON")),
    (("cctype", "ctype.h", "locale"),
     _std("isdigit isalpha isalnum isspace isupper islower ispunct "
          "isxdigit isprint tolower toupper")),
    (("cstddef", "stddef.h"), _std("byte")),
    (("cstddef", "stddef.h"), _call(["offsetof"], qualified=False)),
    (("numeric",),
     _std("accumulate iota inner_product partial_sum adjacent_difference "
          "reduce transform_reduce inclusive_scan exclusive_scan gcd lcm "
          "midpoint")),
    (("algorithm",),
     _std("find find_if find_if_not find_end find_first_of count count_if "
          "any_of all_of none_of for_each fill fill_n generate reverse "
          "rotate unique remove_if replace replace_if copy_if copy_n "
          "stable_sort partial_sort nth_element lower_bound upper_bound "
          "equal_range binary_search max_element minmax minmax_element "
          "clamp is_sorted shuffle set_union set_intersection "
          "set_difference includes mismatch search "
          "lexicographical_compare")),
    # std::remove(first, last, value) is <algorithm>'s; std::remove(path),
    # <cstdio>'s.
    (("algorithm", "cstdio"), _call(["remove"], qualified=True)),
    (("iterator",),
     _std("back_inserter front_inserter inserter istream_iterator "
          "ostream_iterator istreambuf_iterator ostreambuf_iterator "
          "distance advance next prev make_move_iterator reverse_iterator "
          "make_reverse_iterator")),
    (("functional",), _std("function bind ref cref invoke mem_fn "
                           "placeholders")),
    (("array",), _std("array to_array")),
    (("optional",),
     _std("optional nullopt make_optional bad_optional_access")),
    (("variant",), _std("variant visit holds_alternative get_if monostate")),
    (("string_view",), _std("string_view")),
    (("string",),
     _std("to_string to_wstring stoi stol stoul stoll stoull stof stod "
          "getline")),
    (("span",), _std("span dynamic_extent")),
    (("chrono",), _std("chrono")),
    (("thread",), _std("thread this_thread")),
    (("mutex",),
     _std("mutex recursive_mutex timed_mutex lock_guard unique_lock "
          "scoped_lock call_once once_flag")),
    (("shared_mutex",), _std("shared_mutex shared_lock")),
    (("condition_variable",),
     _std("condition_variable condition_variable_any")),
    (("atomic",), _std("atomic atomic_flag memory_order atomic_thread_fence")),
    (("future",), _std("future promise async shared_future packaged_task")),
    (("sstream",), _std("stringstream istringstream ostringstream")),
    (("fstream",), _std("ifstream ofstream fstream")),
    (("iomanip",), _std("setprecision setw setfill put_time get_time quoted")),
    (("iostream",), _std("cout cerr clog cin")),
    (("filesystem",), _std("filesystem")),
    (("stdexcept",),
     _std("runtime_error logic_error invalid_argument out_of_range "
          "domain_error length_error range_error overflow_error "
          "underflow_error")),
    (("exception", "stdexcept"),
     _std("exception exception_ptr current_exception rethrow_exception "
          "make_exception_ptr terminate")),
    # std::filesystem's functions take a std::error_code&, so <filesystem>
    # brings it in on every library.
    (("system_error", "filesystem"),
     _std("error_code error_condition system_error errc generic_category "
          "system_category")),
    (("random",),
     _std("mt19937 mt19937_64 minstd_rand random_device "
          "default_random_engine uniform_int_distribution "
          "uniform_real_distribution normal_distribution "
          "bernoulli_distribution discrete_distribution "
          "poisson_distribution exponential_distribution")),
    (("regex",),
     _std("regex smatch cmatch regex_match regex_search regex_replace")),
    (("type_traits",),
     _std("is_same is_same_v enable_if enable_if_t decay decay_t "
          "remove_reference remove_reference_t remove_cv remove_cv_t "
          "remove_cvref_t conditional conditional_t is_integral "
          "is_integral_v is_floating_point is_floating_point_v "
          "is_arithmetic is_arithmetic_v underlying_type underlying_type_t "
          "is_trivially_copyable is_trivially_copyable_v is_enum is_enum_v "
          "is_base_of is_base_of_v is_convertible is_convertible_v "
          "integral_constant true_type false_type")),
    (("bit",),
     _std("bit_cast popcount countl_zero countr_zero has_single_bit "
          "bit_ceil bit_floor bit_width endian")),
    (("numbers",), _std("numbers")),
    (("bitset",), _std("bitset")),
]

_INCLUDE = re.compile(r'^\s*#\s*include\s*[<"]([^>"]+)[>"]', re.MULTILINE)
_RAW_STRING = re.compile(r'R"([^(\s]{0,16})\((.*?)\)\1"', re.DOTALL)
_BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
_LINE_COMMENT = re.compile(r"//[^\n]*")
_STRING = re.compile(r'"(?:\\.|[^"\\\n])*"')
_CHAR = re.compile(r"'(?:\\.|[^'\\\n])'")


def _blank(match):
    """The match with every character but newlines made a space, so line
    numbers and columns survive."""
    return re.sub(r"[^\n]", " ", match.group(0))


def code_only(text):
    """`text` with comments and string and character literals blanked."""
    for pattern in (_RAW_STRING, _BLOCK_COMMENT, _STRING, _CHAR,
                    _LINE_COMMENT):
        text = pattern.sub(_blank, text)
    return text


def includes(text):
    return set(_INCLUDE.findall(text))


def own_header(path):
    """foo.h beside foo.cc, or None."""
    stem, ext = os.path.splitext(path)
    if ext != ".cc":
        return None
    header = stem + ".h"
    return header if os.path.exists(header) else None


def findings(text, also_included=(), lines=None):
    """[(line, function, header)] for each header `text` needs and neither
    it nor `also_included` includes, at its first use; with `lines` (a set
    of line numbers), at its first use on one of those lines, and not at
    all when none of them uses it."""
    have = includes(text) | set(also_included)
    code = code_only(text)
    found = {}
    for headers, pattern in RULES:
        if have.intersection(headers) or headers[0] in found:
            continue
        for match in pattern.finditer(code):
            line = code.count("\n", 0, match.start()) + 1
            if lines is not None and line not in lines:
                continue
            name = match.group(0).split("(")[0].strip()
            found[headers[0]] = (line, name, headers[0])
            break
    return sorted(found.values())


def check_file(path, lines=None):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    also = ()
    header = own_header(path)
    if header:
        with open(header, encoding="utf-8", errors="replace") as f:
            also = includes(f.read())
    return [("%s:%d:  %s is declared in <%s>; include it here rather than "
             "relying on another header to bring it in  [%s] [4]"
             % (path, line, name, wanted, CATEGORY))
            for line, name, wanted in findings(text, also, lines)]


def self_test():
    cases = [
        # (what, source, own header's includes, headers expected missing)
        ("std::sin without <cmath>",
         "#include <string>\nfloat f(float x) { return std::sin(x); }\n",
         (), ["cmath"]),
        ("std::sin with <cmath>",
         "#include <cmath>\nfloat f(float x) { return std::sin(x); }\n",
         (), []),
        ("<math.h> serves too",
         "#include <math.h>\nfloat f(float x) { return std::sqrt(x); }\n",
         (), []),
        ("the own header's <cmath> serves a .cc",
         "float f(float x) { return std::cos(x); }\n", ("cmath",), []),
        ("an unqualified C float function",
         "float f(float x) { return sinf(x) + fabsf(x); }\n", (), ["cmath"]),
        ("a member named like one is not it",
         "float f(V v) { return v.sqrt() + p->floor(1) + V::round(2); }\n",
         (), []),
        ("another namespace's function is not it",
         "float f(float x) { return mylib::sin(x) + my_sin(x); }\n", (), []),
        ("comments and strings do not count",
         "// std::sin(x)\n/* std::cos(y) */\nconst char *s = \"std::tan(z)\";"
         "\nconst char *r = R\"(std::pow(a, b))\";\n", (), []),
        ("std::abs is satisfied by <cstdlib>",
         "#include <cstdlib>\nint f(int x) { return std::abs(x); }\n",
         (), []),
        ("std::abs with neither header",
         "int f(int x) { return std::abs(x); }\n", (), ["cmath"]),
        ("a type: std::optional needs <optional>",
         "#include <string>\nstd::optional<int> f();\n", (), ["optional"]),
        ("a C type, unqualified: uint32_t needs <cstdint>",
         "#include <vector>\nuint32_t f();\n", (), ["cstdint"]),
        ("<stdint.h> serves for std::uint8_t too",
         "#include <stdint.h>\nstd::uint8_t f();\n", (), []),
        ("a longer word is not the type",
         "my_uint32_t f(); int32_type g();\n", (), []),
        ("assert needs <cassert>; static_assert does not",
         "static_assert(true);\nvoid f(int x) { assert(x); }\n", (),
         ["cassert"]),
        ("a namespace: std::filesystem::path needs <filesystem>",
         "#include <string>\nstd::filesystem::path p;\n", (),
         ["filesystem"]),
        ("<filesystem> serves std::error_code",
         "#include <filesystem>\nstd::error_code ec;\n", (), []),
        ("<stdexcept> serves std::exception",
         "#include <stdexcept>\nvoid f(const std::exception &e);\n", (), []),
        ("std::remove is satisfied by <cstdio> or <algorithm>",
         "#include <cstdio>\nvoid f() { std::remove(\"a\"); }\n", (), []),
        ("names cpplint checks are left to it",
         "int f() { return std::max(1, 2); }\nstd::vector<int> v;\n", (), []),
        ("several headers, each reported once",
         "std::uint8_t a; std::array<int, 2> b; std::uint16_t c;\n", (),
         ["array", "cstdint"]),
        ("one finding per header, at the first use",
         "\nfloat f(float x) {\n  return std::sin(x) * std::cos(x);\n}\n",
         (), ["cmath"]),
    ]
    failures = 0
    for what, source, also, expected in cases:
        got = [header for _, _, header in findings(source, also)]
        if got != expected:
            failures += 1
            print("FAIL: %s: expected %s, got %s" % (what, expected, got))
    text = "x = std::sin(a);\ny = 1;\nz = std::sin(b);\n"
    for lines, expected in ((None, [1]), ({2}, []), ({2, 3}, [3])):
        got = [f[0] for f in findings(text, (), lines)]
        if got != expected:
            failures += 1
            print("FAIL: only lines %s: expected %s, got %s"
                  % (lines, expected, got))
    line = findings("\n\nx = std::floor(y);\n")[0][0]
    if line != 3:
        failures += 1
        print("FAIL: the finding's line: expected 3, got %d" % line)
    print("check_std_includes self-test: %d of %d failed"
          % (failures, len(cases) + 1))
    return 1 if failures else 0


def main(argv):
    parser = argparse.ArgumentParser(
        description="Standard functions come with their own headers.")
    parser.add_argument("files", nargs="*")
    parser.add_argument("--file-list",
                        help="a file naming the files to check, one a line")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--added-lines", metavar="JSON",
                        help="{path: [line, ...] or null}: report a missing "
                        "header only where one of those lines uses it")
    args = parser.parse_args(argv[1:])
    if args.self_test:
        return self_test()
    files = list(args.files)
    if args.file_list:
        with open(args.file_list, encoding="utf-8") as f:
            files += [line.strip() for line in f if line.strip()]
    added = None
    if args.added_lines:
        with open(args.added_lines, encoding="utf-8") as f:
            added = json.load(f)
    errors = 0
    for path in files:
        lines = None
        if added is not None:
            lines = added.get(path.replace(os.sep, "/"), [])
            lines = None if lines is None else set(lines)
        for message in check_file(path, lines):
            print(message)
            errors += 1
    print("Total errors found: %d" % errors)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
