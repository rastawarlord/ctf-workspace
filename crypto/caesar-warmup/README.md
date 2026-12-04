# Caesar warm-up (crypto)

**Category:** crypto
**Difficulty:** easy
**Source:** self-made practice challenge
**Flag format:** `CTF{...}`

## Prompt

An intercepted message is in `message.txt`. Recover the flag.

## Hints

1. The text is a substitution cipher where every letter moves by the same amount.
2. Only 25 shifts are possible. Try them all and look for the one that gives readable text.

## Solution notes

- The cipher is a Caesar shift with a constant offset.
- Brute force all 25 shifts. Only the correct one reads as English.
- Check that the result starts with `CTF{`.

## Status

- [ ] Solved
- Flag: _(fill in when found)_
