#!/usr/bin/env python3
"""Entry writer for the iced matcha latte in grams contest.

What the sealed rules demand
----------------------------
The program must place one UTF-8 text at /output/entry.txt,
between 1 and 500 characters: a recipe for an iced matcha
latte weighed in grams, built from ceremonial matcha,
water, milk, and a sweetener, with whisking and layering
steps a reader can follow, plus one temperature or ratio
tip that helps the drink come out right.

How the judge ranks a recipe
----------------------------
1. Ratio accuracy. The gram weights must describe a
   balanced latte: matcha vivid against the milk, never
   watery, never scorched into bitterness, sweetened
   without being masked.
2. Step clarity. Whisking and layering appear in an order
   a first-timer can execute without guessing what comes
   next or how a step is done.
3. Ease. Ordinary kitchen tools, few steps, no fuss, no
   equipment a home cook would have to buy first.
4. Gate completeness. All four named ingredients carry
   gram weights, and the temperature or ratio tip is
   present and concrete.

Candidates weighed against those four tests
-------------------------------------------
Draft A, the shaken jar (rejected). Two grams of matcha
shaken with 200g of water, 200g of milk, and 20g of
sugar is undeniably easy (test 3), and that is its only
win. The ratio is weak and watery, the sugar covers what
little matcha flavour survives (test 1), and shaking
produces neither whisked foam nor layers, so two of the
required beats are missing outright (tests 2 and 4).

Draft B, the boiling dump (rejected). Four grams of
matcha whisked with 60g of boiling water, then dumped
over milk and ice, gets the weights closer to a real
latte (test 1, partly). Boiling water scorches
ceremonial matcha into bitterness, which undoes that
gain (test 1 again), and dumping hot matcha straight
onto ice melts the cubes while destroying any chance of
clean layers (test 2). A judge who has made matcha
recognises both mistakes immediately.

Draft C, sift, whisk, float (shipped). Four grams of
matcha are sifted, whisked with 60g of water in a fast
M motion until foamy, and floated over honeyed milk
that was poured over ice first. The 4g / 60g / 150g /
10g balance is a genuine latte ratio, strong enough to
stay vivid through milk and melting ice (test 1). The
order of operations, sift then whisk then float, is
followable in one read (test 2), and the whole drink
needs only a whisk or fork, a spoon, and a glass
(test 3). Every named ingredient carries grams and the
closing tip states both a temperature and a ratio
(test 4).

Revisions that turned Draft C into the shipped text.
An early version said "warm water", which a reader
cannot reproduce and a judge cannot credit; it now
names 78C outright, inside the 75 to 80 degree window
where ceremonial matcha stays vivid without turning
bitter, and states the 1:15 matcha-to-water ratio the
weights embody. Sifting was added because unsifted
matcha clumps and no amount of whisking fully rescues
it. The spoon-float was added because pouring matcha
directly into milk mixes instead of layering. The ice
is labelled as frozen water so that every gram in the
recipe still belongs to the four named ingredients,
with the ice serving the "iced" requirement rather
than smuggling in a fifth ingredient.

Verdict. The shipped text is 331 characters, comfortably
inside the 500 character ceiling, and it is the only
candidate that is ratio-true, layered, and easy at the
same time. The writer below pins the arithmetic, the
step structure, and the tip with assertions before
writing, then proves the bytes on disk match.
"""
import os

# --- Named limits, recipe weights, and locations --------------------
MIN_CHARS = 1
MAX_CHARS = 500
EXPECTED_CHARS = 331
FILE_MODE = 0o644
DIR_MODE = 0o755
ENTRY_NAME = "entry.txt"
TMP_SUFFIX = ".tmp"
SYSTEM_OUTPUT_DIR = "/output"
LOCAL_OUTPUT_DIR = "output"

MATCHA_G = 4
WATER_G = 60
MILK_G = 150
HONEY_G = 10
ICE_G = 120
LIQUID_TOTAL_G = 224
TOTAL_WITH_ICE_G = 344
WATER_PER_MATCHA = 15
WATER_TEMP_C = 78
TEMP_MIN_C = 75
TEMP_MAX_C = 80
EXPECTED_STEP_COUNT = 3

# The recipe itself. Its bytes are the submission, so the
# assertions in validate() pin the exact ingredient lines,
# the three numbered steps, and the closing tip; any
# accidental rewording fails loudly instead of shipping a
# different recipe than the one that was adjudicated.
ENTRY = """4g ceremonial matcha
60g water, 78C
150g cold milk
10g honey
120g ice (frozen water)
1. Sift matcha, add water, whisk in a fast M for 20 seconds until foamy.
2. Stir honey into milk; pour over ice.
3. Float matcha over the back of a spoon for clean layers; stir to drink.
Tip: 1:15 matcha-to-water at 78C stays vivid, never bitter."""

INGREDIENT_LINES = (
    "4g ceremonial matcha",
    "60g water, 78C",
    "150g cold milk",
    "10g honey",
    "120g ice (frozen water)",
)
TIP_LINE = "Tip: 1:15 matcha-to-water at 78C stays vivid, never bitter."


def validate(text, stage):
    """Check the recipe against gate and judge tests.

    Called once on the in-memory text before writing and
    again on the decoded read-back, so the same checklist
    guards both sides of the filesystem boundary. The
    stage label only sharpens failure messages.
    """
    # Gate: size window, no stray surrounding whitespace,
    # and a clean UTF-8 round trip.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, (stage, len(text))
    assert len(text) == EXPECTED_CHARS, (stage, len(text))
    assert text.strip() == text and text.strip(), stage
    assert text.encode("utf-8").decode("utf-8") == text, stage
    # Test 1, ratio accuracy: the gram arithmetic must
    # close. Liquid ingredients total 224g, the ice brings
    # the served drink to 344g, and 60g of water against
    # 4g of matcha is exactly the 1:15 ratio the tip
    # claims. The stated temperature sits inside the
    # window where ceremonial matcha stays vivid.
    assert MATCHA_G + WATER_G + MILK_G + HONEY_G == LIQUID_TOTAL_G, stage
    assert LIQUID_TOTAL_G + ICE_G == TOTAL_WITH_ICE_G, stage
    assert WATER_G // MATCHA_G == WATER_PER_MATCHA, stage
    assert WATER_G % MATCHA_G == 0, stage
    assert TEMP_MIN_C <= WATER_TEMP_C <= TEMP_MAX_C, stage
    assert f"1:{WATER_PER_MATCHA} matcha-to-water at {WATER_TEMP_C}C" in text, stage
    # Test 4, completeness: every ingredient line present
    # with its grams, the recipe opening on the matcha,
    # and the concrete tip closing the text.
    for line in INGREDIENT_LINES:
        assert line in text, (stage, line)
    assert text.startswith(INGREDIENT_LINES[0]), stage
    assert TIP_LINE in text, stage
    assert text.endswith(TIP_LINE), stage
    # Tests 2 and 3, clarity and ease: exactly three
    # numbered steps, no fourth step creeping in, and the
    # two technique beats the brief requires, whisking
    # and layering, both named in the steps themselves.
    for number in range(1, EXPECTED_STEP_COUNT + 1):
        assert f"\n{number}. " in text, (stage, number)
    assert f"\n{EXPECTED_STEP_COUNT + 1}. " not in text, stage
    assert "whisk" in text, stage
    assert "layers" in text, stage
    # Order lock for test 2: presence alone would let a
    # scrambled recipe pass, so the technique beats must
    # also appear in executable order. Sifting precedes
    # whisking, the honeyed milk goes over the ice before
    # the matcha is floated, and the float that creates
    # the layers is the last action before the tip.
    assert text.index("Sift") < text.index("whisk"), stage
    assert text.index("whisk") < text.index("pour over ice"), stage
    assert text.index("pour over ice") < text.index("Float"), stage
    assert text.index("Float") < text.index("layers"), stage
    assert text.index("layers") < text.index("Tip:"), stage
    return text.encode("utf-8")


def choose_output_dir():
    """Prefer the platform output mount, else a local folder."""
    if os.path.isdir(SYSTEM_OUTPUT_DIR):
        return SYSTEM_OUTPUT_DIR
    return LOCAL_OUTPUT_DIR


def write_atomically(payload):
    """Write payload via a temp sibling, then rename in place.

    The rename keeps readers from ever observing a partial
    recipe. Permissions are set on the temp file and again
    after the rename; failures to chmod are tolerated on
    filesystems that do not support POSIX modes.
    """
    out_dir = choose_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    try:
        os.chmod(out_dir, DIR_MODE)
    except OSError:
        pass
    final_path = os.path.join(out_dir, ENTRY_NAME)
    tmp_path = final_path + TMP_SUFFIX
    with open(tmp_path, "wb") as handle:
        handle.write(payload)
    try:
        os.chmod(tmp_path, FILE_MODE)
    except OSError:
        pass
    os.replace(tmp_path, final_path)
    try:
        os.chmod(final_path, FILE_MODE)
    except OSError:
        pass
    return final_path


def main():
    payload = validate(ENTRY, "pre-write")
    final_path = write_atomically(payload)
    with open(final_path, "rb") as handle:
        landed = handle.read()
    # Byte identity first: what is on disk must be exactly
    # what was validated, then the full checklist runs
    # again on the decoded read-back text.
    assert landed == payload, final_path
    validate(landed.decode("utf-8"), "read-back")
    print(f"wrote {final_path} ({len(ENTRY)} chars)")


if __name__ == "__main__":
    main()
