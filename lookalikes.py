"""Find Arabic names that imitate a trusted name with look-alike letters."""
import argparse
import sys
import unicodedata

# Letters that most fonts draw the same, or nearly the same, as an Arabic letter.
SAME_SHAPE = {
    "\u06a9": "\u0643",  # Persian keheh -> kaf
    "\u06aa": "\u0643",  # swash kaf -> kaf
    "\u06c1": "\u0647",  # Urdu heh goal -> heh
    "\u06be": "\u0647",  # heh doachashmee -> heh
    "\u06d5": "\u0647",  # ae -> heh
    "\u06c3": "\u0629",  # teh marbuta goal -> teh marbuta
    "\u0671": "\u0627",  # alef wasla -> alef
}
# Persian digits, except 4, 5 and 6, which have their own shapes.
SAME_SHAPE.update({chr(0x06F0 + n): chr(0x0660 + n) for n in (0, 1, 2, 3, 7, 8, 9)})

FARSI_YEH, YEH, ALEF_MAKSURA = "\u06cc", "\u064a", "\u0649"

# Letters that share a base shape and differ only by dots, hamza or madda.
SAME_BASE = {letter: group[0] for group in (
    "\u0627\u0623\u0625\u0622",  # alef
    "\u0628\u062a\u062b",        # beh teh theh
    "\u062d\u062c\u062e",        # hah jeem khah
    "\u062f\u0630",              # dal thal
    "\u0631\u0632",              # reh zain
    "\u0633\u0634",              # seen sheen
    "\u0635\u0636",              # sad dad
    "\u0637\u0638",              # tah zah
    "\u0639\u063a",              # ain ghain
    "\u0648\u0624",              # waw
    "\u0647\u0629",              # heh, teh marbuta
    "\u0649\u064a\u0626",        # yeh
) for letter in group}
# Joined to a following letter, these also collapse to the same tooth or loop.
SAME_BASE_JOINED = {
    "\u0646": "\u0628", "\u064a": "\u0628", "\u0626": "\u0628", "\u0649": "\u0628",  # noon, yeh
    "\u0642": "\u0641",  # qaf -> feh
}


def invisible(char):
    """Tatweel, vowel marks, zero-width characters and direction controls."""
    return char == "\u0640" or unicodedata.category(char) in ("Mn", "Cf")


def decode_domain(name):
    """Turn xn-- labels into the letters a browser would show."""
    labels = []
    for label in name.split("."):
        if label.lower().startswith("xn--"):
            try:
                label = label[4:].encode("ascii").decode("punycode")
            except UnicodeError:
                pass  # not valid punycode, so compare it as written
        labels.append(label)
    return ".".join(labels)


def letters(name):
    """Return the visible letters, and what each one looks like."""
    text = unicodedata.normalize("NFKC", decode_domain(name)).casefold()
    visible = [char for char in text if not invisible(char)]
    shapes, bases = [], []
    for index, char in enumerate(visible):
        joined = index + 1 < len(visible) and visible[index + 1].isalpha()
        if char == FARSI_YEH:
            shape = YEH if joined else ALEF_MAKSURA
        else:
            shape = SAME_SHAPE.get(char, char)
        shapes.append(shape)
        bases.append(SAME_BASE_JOINED.get(shape) if joined and shape in SAME_BASE_JOINED
                     else SAME_BASE.get(shape, shape))
    return text, visible, shapes, bases


def describe(char):
    return f"U+{ord(char):04X} {unicodedata.name(char, 'UNNAMED')}"


def compare(trusted, name):
    """Return (verdict, reasons). The verdict is same, look-alike, similar or different."""
    text_a, visible_a, shapes_a, bases_a = letters(trusted)
    text_b, visible_b, shapes_b, bases_b = letters(name)
    if text_a == text_b:
        return "same", []
    if shapes_a == shapes_b:
        verdict = "look-alike"
    elif bases_a == bases_b:
        verdict = "similar"
    else:
        return "different", []
    reasons = [f"letter {place}: {describe(b)} instead of {describe(a)}"
               for place, (a, b) in enumerate(zip(visible_a, visible_b), 1) if a != b]
    hidden = sorted({char for char in text_b if invisible(char)}
                    - {char for char in text_a if invisible(char)})
    reasons += [f"hidden: {describe(char)}" for char in hidden]
    return verdict, reasons


def printable(text):
    """Escape controls so that a hostile name cannot rearrange the terminal output."""
    return "".join(char if char.isprintable() else f"<U+{ord(char):04X}>" for char in text)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", help="names or domains to check (default: read stdin)")
    parser.add_argument("--trust", action="append", required=True, metavar="NAME",
                        help="a real name to protect, can be repeated")
    args = parser.parse_args(argv)
    found = False
    for name in args.names or (line.strip() for line in sys.stdin):
        if not name:
            continue
        results = [(trusted, *compare(trusted, name)) for trusted in args.trust]
        if any(verdict == "same" for _, verdict, _ in results):
            print(f"same        {printable(name)}")
            continue
        for trusted, verdict, reasons in results:
            if verdict != "different":
                found = True
                print(f"{verdict:<11} {printable(name)}  imitates  {printable(trusted)}")
                for reason in reasons:
                    print(f"            {reason}")
    return int(found)


if __name__ == "__main__":
    # Windows often defaults to an encoding that has no Arabic letters.
    for stream in (sys.stdin, sys.stdout):
        stream.reconfigure(encoding="utf-8")
    sys.exit(main())
