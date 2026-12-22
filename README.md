# Charfreq DFKO

The purpose of this project is to analyze the dataset of the following study to determine the relative frequency of keypresses on a typical computer keyboard when transcribing English sentences, including user corrections and errors:

    Dhakal, V., Feit, A., Kristensson, P. O., & Oulasvirta, A. 2018.
    Observations on Typing from 136 Million Keystrokes.
    In Proceedings of the 2018 CHI Conference on Human Factors in Computing Systems (CHI '18).
    https://userinterfaces.aalto.fi/136Mkeystrokes/

The name of this project is derived from the names of the authors of the study: _Dhakal_, _Feit_, _Kristensson_, and _Oulasvirta_.

This project downloads the dataset from https://userinterfaces.aalto.fi/136Mkeystrokes/data/Keystrokes.zip and processes its 168,593 non-metadata files to produce the following five tab-separated, LF-terminated, and UTF-8 encoded files:

- `dfko.tsv`

  A table of all unique (keyname, keycode) pairs and their total number of occurrences (the _count_). Column 1 is the keyname, column 2 is the keycode, and column 3 is the count. All keynames are escaped as described below. Keystrokes whose letter is a literal TAB or LF, which breaks the format of the source files, have the keyname `LITERAL_TAB` or `LITERAL_LF`. Rows are sorted in descending order of count (i.e., highest count first), then in ascending order of keyname (compared by Unicode code point before escaping), then in ascending numeric order of keycode.

- `1-grams.tsv`

  A table of all unique 1-grams and their total number of occurrences (the _count_). Column 1 is the 1-gram and column 2 is the count. Each row is included only if its keyname corresponds to a Unicode code point (a 1-gram). All 1-grams are escaped as described below. Rows are sorted in descending order of count (i.e., highest count first), then in ascending order of 1-gram (compared by Unicode code point before escaping).

- `1-grams-uc.tsv`

  `1-grams.tsv`, but for all unique 1-grams with the letters `a` to `z` converted to uppercase.

- `1-grams-with-c-and-p.tsv`

  `1-grams.tsv`, but with three columns appended to each row, representing cumulative count, percentage count, and cumulative percentage count.

- `1-grams-uc-with-c-and-p.tsv`

  `1-grams-uc.tsv`, but with three columns appended to each row, representing cumulative count, percentage count, and cumulative percentage count.

The files are in `output/`. To rebuild them, clone [Charfreq Tools](https://github.com/csmclaren/charfreq-tools) at tag `v0.1.0` beside this repository, then run `make`.

## Escaped strings

Escaped strings are strings in which specific Unicode code points are replaced with _escape sequences_ - alternate representations used to ensure safe and unambiguous encoding - as follows:

- Code points with values 0 through 31 (inclusive) or 127 are replaced with `\x##`, where `##` is the value represented as two uppercase hexadecimal digits.
- `\` is replaced with `\\`.

## Author and copyright

This project was written and copyrighted in 2025-2026 by Chris McLaren ([@csmclaren](https://github.com/csmclaren)).

## License

Unless otherwise noted, all files in this project are licensed under the [MIT License](https://choosealicense.com/licenses/mit/). See the [LICENSE](LICENSE.txt) file for details.

The files in `output/` are derived from the dataset of the study above and are not covered by the MIT License. The authors of the study license the dataset under these terms: "You are free to use this data for non-commercial use in your own research or projects with attribution to the authors."
