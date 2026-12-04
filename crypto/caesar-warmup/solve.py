"""Brute-force every Caesar shift and print the candidates containing CTF{."""
from pathlib import Path


def shift_text(text: str, k: int) -> str:
    out = []
    for c in text:
        if c.isascii() and c.isalpha():
            base = ord("A") if c.isupper() else ord("a")
            out.append(chr((ord(c) - base - k) % 26 + base))
        else:
            out.append(c)
    return "".join(out)


def main() -> None:
    message = Path(__file__).with_name("message.txt").read_text().splitlines()[-1]
    for k in range(26):
        candidate = shift_text(message, k)
        marker = "  <-- flag format" if candidate.startswith("CTF{") else ""
        print(f"shift {k:2}: {candidate}{marker}")


if __name__ == "__main__":
    main()
