# Arabic Look-alikes

Finds Arabic names that imitate a trusted name with look-alike letters.

These two names look almost the same, but they are not the same text:

```text
بنك النور
بنک النور
```

The second one uses the Persian letter ک (U+06A9) in place of the Arabic ك (U+0643). A person reads the same name, while a computer sees a different one. Attackers can use that trick in fake account names, file names and web addresses. Look-alike checks often focus on Latin and Cyrillic letters, so this one is only about Arabic.

## Try it

Requires Python 3.10 or later. No packages are needed.

```sh
python lookalikes.py --trust "بنك النور" "بنک النور" "بنك الثور" "بنـك النور" "بنك النور"
```

```text
look-alike  بنک النور  imitates  بنك النور
            letter 3: U+06A9 ARABIC LETTER KEHEH instead of U+0643 ARABIC LETTER KAF
similar     بنك الثور  imitates  بنك النور
            letter 7: U+062B ARABIC LETTER THEH instead of U+0646 ARABIC LETTER NOON
look-alike  بنـك النور  imitates  بنك النور
            hidden: U+0640 ARABIC TATWEEL
same        بنك النور
```

Repeat `--trust` to protect several names. Without names to check, it reads one per line from standard input. Domains written as `xn--` are decoded first. The exit code is 1 if an imitation is found and 0 if not.

## The three levels

| Result | Meaning | Example |
| --- | --- | --- |
| `same` | The same text, including old presentation forms of the letters | |
| `look-alike` | Same shapes, different characters, or something hidden inside | ك and ک |
| `similar` | Same shapes with different dots or hamza, easy to misread at a small size | ن and ث inside a word |

## Why position matters

Arabic letters change shape depending on their place in a word, so a simple list of look-alike pairs gives wrong answers.

- Persian ی has two dots in the middle of a word, where it matches Arabic ي. At the end it has none, so there it matches ى.
- ن and ب differ only by dots when joined to the next letter. At the end of a word they have clearly different shapes.

## Limitations

- `similar` also catches real, unrelated words that differ only by dots. Treat it as a reason to look, not as proof.
- Shapes depend on the font. The letter table is written by hand and covers the common cases, not every Arabic-script letter.
- Mixing in Latin or Cyrillic look-alikes is not checked.
- Domain registries may block some of these letters, so not every imitation can be registered as a web address.

The example names are for illustration only and do not refer to any business.

## Tests

```sh
python -m unittest discover -s tests -v
```
