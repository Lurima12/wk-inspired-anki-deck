"""Dictionary references: KANJIDIC2 (kanji) and JMdict (vocabulary).

Files are downloaded once into .cache/ and reused.  KANJIDIC2 and JMdict are
(c) Electronic Dictionary Research and Development Group (EDRDG), CC BY-SA 4.0.
Fetched 2026-12-19 from edrdg.org.
"""

from __future__ import annotations

import gzip
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache"
KANJIDIC_GZ = CACHE / "kanjidic2.xml.gz"
JMDICT_GZ = CACHE / "JMdict_e.gz"
JMDICT_SLIM = CACHE / "jmdict-readings.json"

KANJIDIC_URL = "http://www.edrdg.org/kanjidic/kanjidic2.xml.gz"
JMDICT_URL = "http://ftp.edrdg.org/pub/Nihongo/JMdict_e.gz"

KANA_RE = re.compile(r"^[\u3040-\u309f\u30a0-\u30ff\u30fc\u30fb]+$")


def is_kana(text: str) -> bool:
    return bool(text) and bool(KANA_RE.match(text))


def kata_to_hira(text: str) -> str:
    out = []
    for ch in text:
        code = ord(ch)
        out.append(chr(code - 0x60) if 0x30A1 <= code <= 0x30F6 else ch)
    return "".join(out)


def cached() -> bool:
    return KANJIDIC_GZ.exists() and JMDICT_GZ.exists()


def _download(url: str, dest: Path) -> Path:
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=300) as resp, open(dest, "wb") as fh:
        fh.write(resp.read())
    return dest


def load_kanjidic() -> dict[str, dict]:
    """literal -> {"on": [hiragana...], "kun": [kana...], "meanings": [...]}."""
    path = _download(KANJIDIC_URL, KANJIDIC_GZ)
    out: dict[str, dict] = {}
    with gzip.open(path, "rb") as fh:
        for _, el in ET.iterparse(fh, events=("end",)):
            if el.tag != "character":
                continue
            lit = el.findtext("literal")
            if not lit:
                el.clear()
                continue
            on, kun, meanings = [], [], []
            for group in el.findall("reading_meaning/rmgroup"):
                for r in group.findall("reading"):
                    rtype, rtext = r.get("r_type"), (r.text or "").strip()
                    if rtype == "ja_on":
                        on.append(kata_to_hira(rtext))
                    elif rtype == "ja_kun":
                        kun.append(rtext.replace(".", ""))
                for m in group.findall("meaning"):
                    if m.get("m_lang") in (None, "en") and m.text:
                        meanings.append(m.text.strip())
            out[lit] = {"on": on, "kun": kun, "meanings": meanings}
            el.clear()
    return out


def load_jmdict() -> dict[str, list[str]]:
    """Surface form -> readings listed by JMdict (cached as slim JSON)."""
    if JMDICT_SLIM.exists():
        return json.loads(JMDICT_SLIM.read_text(encoding="utf-8"))
    path = _download(JMDICT_URL, JMDICT_GZ)
    index: dict[str, set[str]] = {}
    with gzip.open(path, "rb") as fh:
        for _, el in ET.iterparse(fh, events=("end",)):
            if el.tag != "entry":
                continue
            kebs = [k.text.strip() for k in el.findall("k_ele/keb") if k.text]
            rebs = [r.text.strip() for r in el.findall("r_ele/reb") if r.text]
            if kebs and rebs:
                for k in kebs:
                    index.setdefault(k, set()).update(rebs)
            el.clear()
    data = {k: sorted(v) for k, v in index.items()}
    JMDICT_SLIM.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return data


_KANA_ROMAJI = {
    "あ": "a", "い": "i", "う": "u", "え": "e", "お": "o",
    "か": "ka", "き": "ki", "く": "ku", "け": "ke", "こ": "ko",
    "さ": "sa", "し": "shi", "す": "su", "せ": "se", "そ": "so",
    "た": "ta", "ち": "chi", "つ": "tsu", "て": "te", "と": "to",
    "な": "na", "に": "ni", "ぬ": "nu", "ね": "ne", "の": "no",
    "は": "ha", "ひ": "hi", "ふ": "fu", "へ": "he", "ほ": "ho",
    "ま": "ma", "み": "mi", "む": "mu", "め": "me", "も": "mo",
    "や": "ya", "ゆ": "yu", "よ": "yo",
    "ら": "ra", "り": "ri", "る": "ru", "れ": "re", "ろ": "ro",
    "わ": "wa", "ゐ": "wi", "ゑ": "we", "を": "o", "ん": "n",
    "が": "ga", "ぎ": "gi", "ぐ": "gu", "げ": "ge", "ご": "go",
    "ざ": "za", "じ": "ji", "ず": "zu", "ぜ": "ze", "ぞ": "zo",
    "だ": "da", "ぢ": "ji", "づ": "zu", "で": "de", "ど": "do",
    "ば": "ba", "び": "bi", "ぶ": "bu", "べ": "be", "ぼ": "bo",
    "ぱ": "pa", "ぴ": "pi", "ぷ": "pu", "ぺ": "pe", "ぽ": "po",
    "ゔ": "vu",
    "ぁ": "a", "ぃ": "i", "ぅ": "u", "ぇ": "e", "ぉ": "o",
    "ゃ": "ya", "ゅ": "yu", "ょ": "yo", "ゎ": "wa",
    "ゕ": "ka", "ゖ": "ke",
}
_DIGRAPHS = {
    "きゃ": "kya", "きゅ": "kyu", "きょ": "kyo",
    "しゃ": "sha", "しゅ": "shu", "しょ": "sho",
    "ちゃ": "cha", "ちゅ": "chu", "ちょ": "cho",
    "にゃ": "nya", "にゅ": "nyu", "にょ": "nyo",
    "ひゃ": "hya", "ひゅ": "hyu", "ひょ": "hyo",
    "みゃ": "mya", "みゅ": "myu", "みょ": "myo",
    "りゃ": "rya", "りゅ": "ryu", "りょ": "ryo",
    "ぎゃ": "gya", "ぎゅ": "gyu", "ぎょ": "gyo",
    "じゃ": "ja", "じゅ": "ju", "じょ": "jo",
    "ぢゃ": "ja", "ぢゅ": "ju", "ぢょ": "jo",
    "びゃ": "bya", "びゅ": "byu", "びょ": "byo",
    "ぴゃ": "pya", "ぴゅ": "pyu", "ぴょ": "pyo",
    "ふぁ": "fa", "ふぃ": "fi", "ふぇ": "fe", "ふぉ": "fo",
    "うぃ": "wi", "うぇ": "we", "うぉ": "wo",
    "てぃ": "ti", "でぃ": "di", "とぅ": "tu", "どぅ": "du",
    "しぇ": "she", "じぇ": "je", "ちぇ": "che",
}


def _syllable(text: str, index: int) -> tuple[str | None, int]:
    if index + 1 < len(text) and text[index:index + 2] in _DIGRAPHS:
        return _DIGRAPHS[text[index:index + 2]], 2
    if index < len(text) and text[index] in _KANA_ROMAJI:
        return _KANA_ROMAJI[text[index]], 1
    return None, 0


def kana_to_romaji(text: str) -> str:
    """Convert kana to plain Hepburn-style lowercase romaji (no macrons).

    Long vowels follow kana spelling (for example, ou is written out rather than using
    a macron); ー repeats the previous vowel. Used for practice pronunciation answers.
    """
    hira = kata_to_hira(text)
    out: list[str] = []
    last_vowel = ""
    i = 0
    while i < len(hira):
        ch = hira[i]
        if ch in ("っ", "ッ"):
            nxt, _ = _syllable(hira, i + 1)
            if nxt:
                out.append("t" if nxt.startswith("ch") else nxt[0])
            i += 1
            continue
        if ch == "ー":
            if last_vowel:
                out.append(last_vowel)
            i += 1
            continue
        syllable, consumed = _syllable(hira, i)
        if syllable:
            out.append(syllable)
            for c in reversed(syllable):
                if c in "aeiou":
                    last_vowel = c
                    break
            i += consumed
        else:
            i += 1
    return "".join(out)


def format_onkun(ref: dict) -> str:
    parts = []
    if ref.get("on"):
        parts.append("On: " + "、".join(ref["on"]))
    if ref.get("kun"):
        parts.append("Kun: " + "、".join(ref["kun"]))
    return " ・ ".join(parts)
