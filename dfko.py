import io
import sys
from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from typing import TextIO

import util

INPUT_ENCODING = "iso-8859-1"
MAX_SAMPLE_LENGTH = 256
OUTPUT_ENCODING = "utf-8"
PROGRESS_INTERVAL = 1000


def iter_keystroke_file(file: TextIO) -> Iterator[list[str]]:
    COLUMN_COUNT_LITERAL_LF = 8
    COLUMN_COUNT_LITERAL_TAB = 10
    COLUMN_COUNT_NORMAL = 9
    EXPECTED_HEADER_LINE = (
        "PARTICIPANT_ID\tTEST_SECTION_ID\tSENTENCE\tUSER_INPUT\tKEYSTROKE_ID\t"
        "PRESS_TIME\tRELEASE_TIME\tLETTER\tKEYCODE"
    )
    line_index = 0
    try:
        header_line = file.readline()
        line_index += 1
        if header_line.rstrip("\n") != EXPECTED_HEADER_LINE:
            raise ValueError(f"unexpected header line: '{header_line}'")
        for line in file:
            line_index += 1
            line = line.rstrip("\n")
            fields = line.split("\t")
            length = len(fields)
            if length == COLUMN_COUNT_NORMAL:
                # Normal line.
                pass
            elif length == COLUMN_COUNT_LITERAL_LF:
                # Line contains literal LF character.
                # Merge the following line and remove the artificial column.
                line_index += 1
                next_line = file.readline()
                if not next_line:
                    raise ValueError(f"unexpected format: {fields}")
                next_line = next_line.rstrip("\n")
                next_fields = next_line.split("\t")
                fields += next_fields
                length = len(fields)
                if length != 10 or fields[7] != "" or fields[8] != "":
                    raise ValueError(f"unexpected format: {fields}")
                fields.pop(7)
                fields[7] = "LITERAL_LF"
            elif length == COLUMN_COUNT_LITERAL_TAB:
                # Line contains a literal TAB character.
                # Remove the artificial column.
                if fields[7] != "" or fields[8] != "":
                    raise ValueError(f"unexpected format: {fields}")
                fields.pop(7)
                fields[7] = "LITERAL_TAB"
            else:
                # Abnormal line.
                raise ValueError(f"unexpected format: {fields}")
            yield fields
    except Exception as e:
        e.add_note(f"line: {line_index}")
        raise


def process_keystroke_file(
    file: TextIO, counter: Counter[tuple[str, str]], ngrams: util.Ngrams
) -> None:
    for key in [(1, False), (1, True)]:
        ngrams.setdefault(key, Counter())
    for fields in iter_keystroke_file(file):
        keyname = fields[-2]
        keycode = fields[-1]
        counter[(keyname, keycode)] += 1
        if len(keyname) == 1:
            ch = keyname
            ch_uc = ch.upper() if "a" <= ch <= "z" else ch
            ngrams[(1, False)][ch] += 1
            ngrams[(1, True)][ch_uc] += 1


@util.handle_broken_pipe_error
def main() -> None:
    script_name, *args = sys.argv
    script_base = Path(script_name).name

    if len(args) < 2:
        print(
            f"usage: {script_base} <path_src> <dpath_dest> [<pattern> ...]",
            file=sys.stderr,
        )
        sys.exit(2)

    path_src = Path(args[0]).expanduser().resolve()
    dpath_dest = Path(args[1]).expanduser().resolve()
    patterns = args[2:]

    if not dpath_dest.is_dir():
        print(f"{script_base}: '{dpath_dest}' is not a directory", file=sys.stderr)
        sys.exit(1)

    counter: Counter[tuple[str, str]] = Counter()
    name = None
    ngrams: util.Ngrams = {}
    printed_progress = False
    total_file_count = 0

    try:
        for name, file in util.iter_files(path_src, patterns):
            total_file_count += 1
            if total_file_count % PROGRESS_INTERVAL == 0:
                print(".", end="", file=sys.stderr, flush=True)
                printed_progress = True
            with io.TextIOWrapper(file, encoding=INPUT_ENCODING, newline="\n") as file:
                process_keystroke_file(file, counter, ngrams)
    except Exception as e:
        print(f"{script_base}: path_src: '{path_src}', name: {name}", file=sys.stderr)
        print(", ".join([*getattr(e, "__notes__", []), str(e)]), file=sys.stderr)
        raise SystemExit(1) from e

    if printed_progress:
        print(file=sys.stderr, flush=True)

    print(f"files: {total_file_count}")
    print()

    dfko = sorted(counter.items(), key=lambda item: (-item[1], item[0][0], int(item[0][1])))

    with open(dpath_dest / "dfko.tsv", "w", encoding=OUTPUT_ENCODING) as file:
        file.writelines(
            f"{util.escape_string(keyname)}\t{keycode}\t{count}\n"
            for (keyname, keycode), count in dfko
        )

    util.export_ngrams(ngrams, MAX_SAMPLE_LENGTH, dpath_dest, OUTPUT_ENCODING)


if __name__ == "__main__":
    main()
