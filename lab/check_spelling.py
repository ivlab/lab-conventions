#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
# Written in 2026 by the Interactive Visualization Lab at the University of
# Minnesota. To the extent possible under law, the authors have waived all
# copyright and related rights to this file (CC0 1.0; see LICENSE).
#
# Original Author(s) of this File:
#    Dan Keefe, 2026, University of Minnesota
#
# check_spelling.py -- American English in code, comments and
# documentation (CONVENTIONS.md, section 6): flags the British spellings
# in WORDS below and names the American one.
#
# Words are found inside identifiers too: `m_Colour`, `colour_map` and
# `ColourMap` all yield "colour". A line containing `lab-spelling: ok`
# is skipped (for a quoted title, a third-party name, an API you don't
# own), and a repository can accept words with "spelling_allow" in
# .lab-conventions.json. Add a row when another word turns up.
#
#   python3 tools/lab/check_spelling.py [--allow WORD]... FILE...

import argparse
import re
import sys

# British -> American. Inflections are listed, not derived, so that no
# rule misfires on an American word that happens to share a stem.
WORDS = {}
for british, american in [
        ("colour", "color"), ("centre", "center"), ("behaviour", "behavior"),
        ("favour", "favor"), ("favourite", "favorite"), ("honour", "honor"),
        ("labour", "labor"), ("neighbour", "neighbor"),
        ("neighbourhood", "neighborhood"), ("grey", "gray"),
        ("greyscale", "grayscale"), ("licence", "license"),
        ("defence", "defense"), ("offence", "offense"),
        ("programme", "program"), ("metre", "meter"), ("litre", "liter"),
        ("fibre", "fiber"), ("catalogue", "catalog"),
        ("artefact", "artifact"), ("aluminium", "aluminum"),
        ("analyse", "analyze"), ("organise", "organize"),
        ("organisation", "organization"), ("recognise", "recognize"),
        ("realise", "realize"), ("initialise", "initialize"),
        ("initialisation", "initialization"), ("normalise", "normalize"),
        ("normalisation", "normalization"), ("visualise", "visualize"),
        ("visualisation", "visualization"), ("minimise", "minimize"),
        ("maximise", "maximize"), ("optimise", "optimize"),
        ("optimisation", "optimization"), ("serialise", "serialize"),
        ("serialisation", "serialization"), ("synchronise", "synchronize"),
        ("customise", "customize"), ("customisation", "customization"),
        ("summarise", "summarize"), ("utilise", "utilize"),
        ("authorise", "authorize"), ("authorisation", "authorization"),
        ("prioritise", "prioritize"), ("categorise", "categorize"),
        ("parametrise", "parameterize"),
]:
    WORDS[british] = american
    # Plurals and verb forms.
    if british.endswith("e"):
        stem_b, stem_a = british[:-1], american[:-1] if american.endswith(
            "e") else american
        WORDS[british + "s"] = american + "s"
        WORDS[stem_b + "ed"] = (stem_a + "ed") if american.endswith(
            "e") else american + "ed"
        WORDS[stem_b + "ing"] = (stem_a + "ing") if american.endswith(
            "e") else american + "ing"
        if british.endswith("re"):  # centre -> centred, centring
            WORDS[british[:-2] + "red"] = american[:-2] + "ered"
            WORDS[british[:-2] + "ring"] = american[:-2] + "ering"
    else:
        WORDS[british + "s"] = american + "s"
        WORDS[british + "ed"] = american + "ed"
        WORDS[british + "ing"] = american + "ing"
for british, american in [
        ("colourmap", "colormap"), ("colourmaps", "colormaps"),
        ("colourful", "colorful"), ("travelled", "traveled"),
        ("travelling", "traveling"), ("modelled", "modeled"),
        ("modelling", "modeling"), ("labelled", "labeled"),
        ("labelling", "labeling"), ("cancelled", "canceled"),
        ("cancelling", "canceling"), ("signalled", "signaled"),
        ("signalling", "signaling"), ("levelled", "leveled"),
        ("totalled", "totaled"), ("analysed", "analyzed"),
        ("analysing", "analyzing")]:
    WORDS[british] = american

# Generated forms that are also correct American English.
for american_too in ("programmed", "programming", "analyses"):
    WORDS.pop(american_too, None)

# Names other people chose, spelled their way wherever they appear.
NAMES = {"monobehaviour", "monobehaviours"}  # Unity's base class

SKIP_MARK = "lab-spelling: ok"
TOKEN = re.compile(r"[A-Za-z]+")
# Split CamelCase and camelCase: "ColourMap" -> "Colour", "Map".
CAMEL = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+")


def words_in(line):
    """(column, candidates) per token: the whole token first, then its
    camelCase parts, all lower case."""
    for match in TOKEN.finditer(line):
        token = match.group(0)
        parts = [p.lower() for p in CAMEL.findall(token)]
        yield match.start() + 1, [token.lower()] + [
            p for p in parts if p != token.lower()]


def check_file(path, allow=()):
    """A list of (line, column, message) for one file."""
    allow = {w.lower() for w in allow}
    findings = []
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for number, line in enumerate(f, 1):
                if SKIP_MARK in line:
                    continue
                for column, candidates in words_in(line):
                    if candidates[0] in NAMES:
                        continue
                    # One finding per token: the whole identifier when it
                    # is listed (colourmap), else its first listed part.
                    for word in candidates:
                        if word in WORDS and word not in allow:
                            findings.append(
                                (number, column, '"%s" is British '
                                 'spelling; use "%s" (CONVENTIONS.md, '
                                 'section 6)' % (word, WORDS[word])))
                            break
    except OSError as e:
        findings.append((1, 1, "cannot read: %s" % e))
    return findings


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--allow", action="append", default=[])
    parser.add_argument("files", nargs="*")
    args = parser.parse_args(argv)
    errors = 0
    for path in args.files:
        for line, column, message in check_file(path, args.allow):
            print("%s:%d:%d: %s" % (path, line, column, message))
            errors += 1
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
