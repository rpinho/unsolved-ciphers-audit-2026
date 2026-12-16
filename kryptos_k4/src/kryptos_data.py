"""Exact verified Kryptos sculpture texts (K1, K2, K3, K4) and positive-control solvers."""

from __future__ import annotations

STD_ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
KRYPTOS_ALPHA = "KRYPTOSABCDEFGHIJLMNQUVWXZ"

# K1: 63 characters (CIA sculpture, upper-left panel)
K1_CT = "EMUFPHZLRFAXYUSDJKZLDKRNSHGNFIVJYQTQUXQBQVYUVLLTREVJYQTMKYRDMFD"
K1_KEY = "PALIMPSEST"
K1_PT_EXPECTED = "BETWEENSUBTLESHADINGANDTHEABSENCEOFLIGHTLIESTHENUANCEOFIQLUSION"

# K2: 369 characters (CIA sculpture, lower-left panel, exact carved letters)
# Note: Sanborn omitted one 'S' near the end, causing the carved text to decrypt
# to "...IDBYROWS" instead of "...XLAYERTWO". We verify the exact carved sculpture text.
K2_CT = (
    "VFPJUDEEHZWETZYVGWHKKQETGFQJNCE"
    "GGWHKK?DQMCPFQZDQMMIAGPFXHQRLG"
    "TIMVMZJANQLVKQEDAGDVFRPJUNGEUNA"
    "QZGZLECGYUXUEENJTBJLBQCRTBJDFHRR"
    "YIZETKZEMVDUFKSJHKFWHKUWQLSZFTI"
    "HHDDDUVH?DWKBFUFPWNTDFIYCUQZERE"
    "EVLDKFEZMOQQJLTTUGSYQPFEUNLAVIDX"
    "FLGGTEZ?FKZBSFDQVGOGIPUFXHHDRKF"
    "FHQNTGPUAECNUVPDJMQCLQUMUNEDFQ"
    "ELZZVRRGKFFVOEEXBDMVPNFQXEZLGRE"
    "DNQFMPNZGLFLPMRJQYALMGNUVPDXVKP"
    "DQUMEBEDMHDAFMJGZNUPLGEWJLLAETG"
)
# Strip the 3 carved '?' marks (indices where Sanborn placed '?' punctuation on the sculpture)
K2_CT_LETTERS = K2_CT.replace("?", "")
K2_KEY = "ABSCISSA"
K2_PT_EXPECTED = (
    "ITWASTOTALLYINVISIBLEHOWSTHATPOSSIBLE"
    "THEYUSEDTHEEARTHSMAGNETICFIELD"
    "XTHEINFORMATIONWASGATHEREDANDTRANSMITTEDUNDERGRUUNDTOANUNKNOWNLOCATION"
    "XDOESLANGLEYKNOWABOUTTHIS"
    "THEYSHOULDITSBURIEDOUTTHERESOMEWHERE"
    "XWHOKNOWSTHEEXACTLOCATION"
    "ONLYWWTHISWASHISLASTMESSAGE"
    "XTHIRTYEIGHTDEGREESFIFTYSEVENMINUTESSIXPOINTFIVESECONDSNORTH"
    "SEVENTYSEVENDEGREESEIGHTMINUTESFORTYFOURSECONDSWEST"
    "IDBYROWS"
)

# K3: 336 characters (CIA sculpture, upper-right panel)
K3_CT = (
    "ENDYAHROHNLSRHEOCPTEOIBIDYSHNAIA"
    "CHTNREYULDSLLSLLNOHSNOSMRWXMNE"
    "TPRNGATIHNRARPESLNNELEBLPIIACAE"
    "WMTWNDITEENRAHCTENEUDRETNHAEOE"
    "TFOLSEDTIWENHAEIOYTEYQHEENCTAYCR"
    "EIFTBRSPAMHHEWENATAMATEGYEERLB"
    "TEEFOASFIOTUETUAEOTOARMAEERTNRTI"
    "BSEDDNIAAHTTMSTEWPIEROAGRIEWFEB"
    "AECTDDHILCEIHSITEGOEAOSDDRYDLORIT"
    "RKLMLEHAGTDHARDPNEOHMGFMFEUHE"
    "ECDMRIPFEIMEHNLSSTTRTVDOHW"
)
K3_PT_EXPECTED = (
    "SLOWLYDESPARATLYSLOWLYTHEREMAINSOFPASSAGEDEBRISTHATENCUMBERED"
    "THELOWERPARTOFTHEDOORWAYWASREMOVEDWITHTREMBLINGHANDSIMADEATINY"
    "BREACHINTHEUPPERLEFTHANDCORNERANDTHENWIDENINGTHEHOLEALITTLEI"
    "INSERTEDTHECANDLEANDPEEREDINTHEHOTAIRESCAPINGFROMTHECHAMBER"
    "CAUSEDTHEFLAMETOFLICKERBUTPRESENTLYDETAILSOFTHEROOMWITHIN"
    "EMERGEDFROMTHEMISTXCANYOUSEEANYTHINGQ"
)

# K4: 97 characters (CIA sculpture, lower-right panel, exact verified ciphertext)
K4_CT = "OBKRUOXOGHULBSOLIFBBWFLRVQQPRNGKSSOTWTQSJQSSEKZZWATJKLUDIAWINFBNYPVTTMZFPKWGDKZXTJCDIGKUHUAUEKCAR"

# Official Jim Sanborn cribs (0-indexed inclusive-exclusive slices)
K4_CRIBS: list[tuple[int, str]] = [
    (21, "EAST"),       # indices 21..24
    (25, "NORTHEAST"),  # indices 25..33
    (63, "BERLIN"),     # indices 63..68
    (69, "CLOCK"),      # indices 69..73
]


def k4_crib_map() -> dict[int, str]:
    """Return {index: plaintext_char} for all 24 official K4 crib positions."""
    mapping: dict[int, str] = {}
    for start, word in K4_CRIBS:
        for offset, ch in enumerate(word):
            mapping[start + offset] = ch
    return mapping


def vigenere_decrypt(ct: str, key: str, alphabet: str = KRYPTOS_ALPHA) -> str:
    """Quagmire III / Kryptos Vigenere decryption (or standard if alphabet=STD_ALPHA)."""
    idx = {ch: i for i, ch in enumerate(alphabet)}
    n = len(alphabet)
    out = []
    ki = 0
    for ch in ct:
        if ch not in idx:
            out.append(ch)
            continue
        k = idx[key[ki % len(key)]]
        c = idx[ch]
        out.append(alphabet[(c - k) % n])
        ki += 1
    return "".join(out)


def vigenere_encrypt(pt: str, key: str, alphabet: str = KRYPTOS_ALPHA) -> str:
    idx = {ch: i for i, ch in enumerate(alphabet)}
    n = len(alphabet)
    out = []
    ki = 0
    for ch in pt:
        if ch not in idx:
            out.append(ch)
            continue
        k = idx[key[ki % len(key)]]
        p = idx[ch]
        out.append(alphabet[(p + k) % n])
        ki += 1
    return "".join(out)


def _rot_cw(s: str, rows: int, cols: int) -> str:
    grid = [s[r * cols : (r + 1) * cols] for r in range(rows)]
    return "".join(grid[r][c] for c in range(cols) for r in range(rows - 1, -1, -1))


def k3_decrypt(ct: str) -> str:
    """Decrypt K3 (336 chars) via double 90-deg clockwise rotational transposition.

    Decryption:
      1. Write 336-char ciphertext into 42 rows x 8 cols (row-major) and rotate 90 deg CW.
      2. Write result into 14 rows x 24 cols (row-major) and rotate 90 deg CW -> plaintext.
    """
    assert len(ct) == 336
    inter = _rot_cw(ct, 42, 8)
    return _rot_cw(inter, 14, 24)


def verify_positive_controls() -> dict:
    k1_pt = vigenere_decrypt(K1_CT, K1_KEY, KRYPTOS_ALPHA)
    k2_pt = vigenere_decrypt(K2_CT_LETTERS, K2_KEY, KRYPTOS_ALPHA)
    k3_pt = k3_decrypt(K3_CT)
    return {
        "k1_len": len(K1_CT),
        "k1_exact_match": k1_pt == K1_PT_EXPECTED,
        "k1_pt": k1_pt,
        "k2_len": len(K2_CT_LETTERS),
        "k2_exact_match": k2_pt == K2_PT_EXPECTED,
        "k2_pt": k2_pt,
        "k3_len": len(K3_CT),
        "k3_exact_match": k3_pt == K3_PT_EXPECTED,
        "k3_pt": k3_pt,
        "k4_len": len(K4_CT),
        "k4_crib_count": len(k4_crib_map()),
    }


if __name__ == "__main__":
    res = verify_positive_controls()
    for k in ("k1_exact_match", "k2_exact_match", "k3_exact_match", "k4_len", "k4_crib_count"):
        print(f"{k}: {res[k]}")
    if not res["k1_exact_match"]:
        print("K1 got:", res["k1_pt"])
    if not res["k2_exact_match"]:
        print("K2 got:", res["k2_pt"])
    if not res["k3_exact_match"]:
        print("K3 got:", res["k3_pt"])
    cm = k4_crib_map()
    fixed = [(i, K4_CT[i], p) for i, p in sorted(cm.items()) if K4_CT[i] == p]
    print("K4 crib fixed points (C[i]==P[i]):", fixed)
    for start, word in K4_CRIBS:
        seg = K4_CT[start : start + len(word)]
        print(f"  [{start:2d}..{start+len(word)-1:2d}] PT={word:9s} CT={seg:9s}")
