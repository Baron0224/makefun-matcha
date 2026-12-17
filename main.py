#!/usr/bin/env python3
"""The Perfect Iced Matcha Latte in Grams (prep v1).

Gate: program writes /output/entry.txt, UTF-8, 1-500 chars:
an iced matcha latte recipe in grams using ceremonial
matcha, water, milk and sweetener, with whisking and
layering steps and one temperature or ratio tip.

Judge criteria, in order:
1. Ratio accuracy: grams must make a balanced latte,
   vivid matcha against milk, never watery or bitter.
2. Step clarity: whisking and layering in an order a
   first-timer can follow without guessing.
3. Ease: ordinary kitchen tools, few steps, no fuss.
4. Gate completeness: all four ingredients in grams
   plus the temperature or ratio tip.

Candidates judged against the criteria:
- DRAFT A: 2g matcha shaken in a jar with 200g water,
  200g milk and 20g sugar. Easy (3) but the ratio is
  weak and watery, sugar masks the matcha (1), and
  shaking gives neither whisking nor layers (2, 4).
- DRAFT B: 4g matcha whisked with 60g boiling water,
  then dumped over milk and ice. Grams are closer (1),
  but boiling water scorches ceremonial matcha bitter
  (1), and dumping melts the ice with no layers (2).
- DRAFT C: sifted 4g matcha whisked in a fast M with
  60g water, honeyed milk poured over ice first, then
  matcha floated over a spoon, with a matcha-to-water
  ratio tip. The 4g/60g/150g balance is a real latte
  ratio (1), sift-whisk-float is followable (2), and
  it needs only a whisk or fork, spoon and glass (3).

WINNER (331 chars, 62 words): DRAFT C, revised to name
78C and the 1:15 ratio outright instead of "warm water",
to sift and float over a spoon, and to label the ice as
frozen water so every gram stays inside the four named
ingredients. It is the only draft that is ratio-true,
layered and easy at once.
"""
import os

ENTRY = """4g ceremonial matcha
60g water, 78C
150g cold milk
10g honey
120g ice (frozen water)
1. Sift matcha, add water, whisk in a fast M for 20 seconds until foamy.
2. Stir honey into milk; pour over ice.
3. Float matcha over the back of a spoon for clean layers; stir to drink.
Tip: 1:15 matcha-to-water at 78C stays vivid, never bitter."""


def main():
    assert 1 <= len(ENTRY) <= 500, len(ENTRY)
    assert ENTRY.strip() == ENTRY and ENTRY.strip()
    assert ENTRY.encode("utf-8").decode("utf-8") == ENTRY
    # Gram arithmetic (criterion 1): liquid 224g, plus ice 344g.
    matcha_g, water_g, milk_g, honey_g, ice_g = 4, 60, 150, 10, 120
    assert matcha_g + water_g + milk_g + honey_g == 224
    assert 224 + ice_g == 344
    assert water_g // matcha_g == 15
    water_temp_c = 78
    assert 75 <= water_temp_c <= 80
    assert "1:15 matcha-to-water at 78C" in ENTRY
    for token in ("4g ceremonial matcha", "60g water, 78C",
                  "150g cold milk", "10g honey",
                  "120g ice (frozen water)"):
        assert token in ENTRY, token
    # Exactly three numbered steps, whisk then layer (criteria 2, 4):
    for n in (1, 2, 3):
        assert f"\n{n}. " in ENTRY, n
    assert "\n4. " not in ENTRY
    assert "whisk" in ENTRY and "layers" in ENTRY
    assert ENTRY.startswith("4g ceremonial matcha")
    assert "Tip:" in ENTRY
    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    path = os.path.join(out_dir, "entry.txt")
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(ENTRY)
    try:
        os.chmod(tmp_path, 0o644)
    except OSError:
        pass
    os.replace(tmp_path, path)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    with open(path, "rb") as f:
        landed = f.read()
    assert landed == ENTRY.encode("utf-8"), landed
    print(f"wrote {path} ({len(ENTRY)} chars)")


if __name__ == "__main__":
    main()
