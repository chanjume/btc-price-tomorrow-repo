"""Bitcoin Price Tomorrow: one number, one reason.

Method: 50% retrace of the 5 Dec 2026 intraday crash range.
Verified Binance BTC/USDT reference (16:13 UTC 5 Dec 2026):
open $51,415.50, intraday low $40,832.87, last ~$42,063 (-18.19%).
Target = low + 0.5 * (open - low) = midpoint of the crash range.
Stdlib only. Writes /output/entry.txt atomically, chmod 0644.
"""

import os
import tempfile

OPEN_PRICE = 51415.50      # BTC/USDT open, 5 Dec 2026 (Binance)
LOW_PRICE = 40832.87       # BTC/USDT intraday low, 5 Dec 2026 (Binance)
MAX_CHARS = 280


def target_price() -> int:
    """Midpoint of the crash range: the 50% retrace level."""
    return round(LOW_PRICE + 0.5 * (OPEN_PRICE - LOW_PRICE))


def build_entry() -> str:
    price = target_price()
    entry = (
        f"${price:,} by 00:00 UTC 7 Dec \u2014 the 50% retrace of "
        "today's crash range from open to intraday low, where forced "
        "selling exhausts and short-covering lifts BTC back to the "
        "range midpoint."
    )
    return entry


def validate(entry: str) -> None:
    if not (1 <= len(entry) <= MAX_CHARS):
        raise ValueError(f"entry length {len(entry)} outside 1-{MAX_CHARS}")
    if not entry.strip():
        raise ValueError("entry is blank")
    if entry.count("$") != 1:
        raise ValueError("entry must carry exactly one price number")


def write_atomic(path: str, text: str) -> None:
    out_dir = os.path.dirname(path)
    os.makedirs(out_dir, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=out_dir, prefix=".entry-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    os.chmod(path, 0o644)


def main() -> None:
    entry = build_entry()
    validate(entry)
    write_atomic("/output/entry.txt", entry)


if __name__ == "__main__":
    main()
