import os


def count_fields(line):
    # Fast path: no quote can hide a comma, so count commas in C.
    if b'"' not in line:
        return line.count(b",") + 1
    # Split at the quotes. Pieces alternate outside/inside the flag,
    # except a doubled quote inside quotes: that is an empty piece
    # between two quotes while the flag is on, and both quotes are
    # consumed as one literal quote, leaving the flag on. Skipping
    # that empty piece (and its closing quote) reproduces the
    # character scanner exactly, including unclosed quotes.
    pieces = line.split(b'"')
    fields = 1
    in_quotes = False
    i = 0
    last = len(pieces) - 1
    while i <= last:
        if not in_quotes:
            fields += pieces[i].count(b",")
        if i == last:
            break
        if in_quotes and i + 1 < last and pieces[i + 1] == b"":
            i += 2  # doubled quote: literal, flag stays on
            continue
        in_quotes = not in_quotes
        i += 1
    return fields


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    for entry in os.listdir(input_dir):
        if entry.endswith(".in"):
            name = entry
            break
    if name is None:
        return
    with open(os.path.join(input_dir, name), "rb") as f:
        data = f.read()

    # Lines end at LF only. Every line, the last included, ends with
    # one LF, so drop exactly one trailing LF before splitting; an
    # empty last line (file ending in two LFs) survives as b"".
    # Working on bytes is safe: comma, quote and LF are ASCII and
    # never occur inside a multi-byte UTF-8 sequence, and no other
    # character (CR-free controls, BOM, NUL, look-alikes) matters.
    if data.endswith(b"\n"):
        lines = data[:-1].split(b"\n")
    elif data:
        lines = data.split(b"\n")
    else:
        lines = []

    out = [str(count_fields(line)) for line in lines]

    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, name[:-3] + ".out"), "wb") as f:
        if out:
            f.write(("\n".join(out) + "\n").encode("ascii"))


if __name__ == "__main__":
    main()
