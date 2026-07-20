# Unicode Urdu → InPage Converter

A small Streamlit tool I built out of pure frustration — to convert modern Unicode Urdu (`.docx` / `.txt`) into InPage's old legacy encoding, so it opens up clean and Nastaleeq-ready instead of turning into a pile of broken symbols.

**Live app:** [word-to-inpage-converter.streamlit.app](https://word-to-inpage-converter.streamlit.app/)

---

## The problem this solves

If you've ever tried moving Urdu text written in Word (Unicode) into InPage, you already know the pain — InPage still runs on its own proprietary legacy character encoding from decades ago, not Unicode. Copy-paste doesn't work. A straight character swap doesn't work either, because:

- Several Arabic letters need to map to their Urdu equivalents (nothing intuitive about it)
- English words sitting inside Urdu lines get visually reversed, since InPage doesn't handle mixed RTL/LTR the way you'd expect
- Curly quotes, dashes, decorative symbols (✿ ★ • ―), invisible Unicode characters — all of it needs cleaning up first, or it either breaks the import or shows up as garbage in Noori Nastaleeq
- Even simple things like spacing after certain Urdu characters (ے, ں) behave differently in InPage's world

I ran into this while converting a large batch of Urdu novels for [Smart Urdu Novel Bank](https://theusmandev.github.io), and doing it by hand — or worse, writing one-off scripts every single time — got old fast. So this exists to do it properly, once, and be reusable for anyone else stuck with the same problem.

## What it actually does

1. **Upload** a `.docx` or `.txt` file (handles multiple encodings automatically — UTF-8, UTF-16, CP1256, ISO-8859-6)
2. **Cleans it up** — fixes known typos, normalizes decorative symbols and typography (your choice: replace, strip, or leave as-is)
3. **Maps every Urdu/Arabic character** to InPage's legacy control-code encoding — including the tricky Arabic-to-Urdu letter substitutions
4. **Fixes English-in-Urdu-line reversal** so English words and numbers embedded in Urdu sentences read correctly once imported into InPage
5. **Hands you back** a ready-to-import `.txt` file, plus a conversion report showing how many characters mapped successfully and flags anything it couldn't recognize

No install needed if you just want to use it — the hosted version is right there. If you'd rather run it yourself:

```bash
git clone https://github.com/theusmandev/Word-to-InPage-Converter.git
cd Word-to-InPage-Converter
pip install -r requirements.txt
streamlit run app.py
```

## Using the output in InPage

1. Download the converted `.txt` file from the app
2. Open InPage → **File → Import...**
3. Select the downloaded file
4. Set the font to **Noori Nastaleeq**

That's it — your text should land properly shaped, right-to-left, with the correct glyphs.

## What's under the hood

- **Streamlit** for the interface — no reason to overbuild a UI for a tool like this
- **python-docx** for reading `.docx` files directly (tables included, not just paragraphs)
- A hand-built character mapping table covering the full range of Urdu/Arabic Unicode code points to InPage's control-code + character-code pairs
- A lightweight RTL-segment parser that walks each line, detects English runs inside Urdu text, and reverses word order only where it needs to
- A "conversion report" at the end so you're not just trusting a black box — you can see exactly what got converted, what got skipped, and why

## A note from me

This started as a personal fix for a very specific, very annoying problem, and went through a few versions before landing here (this is v4.3 under the hood — there were some rough earlier attempts that didn't handle the Arabic dua characters or spacing correctly). If you're doing Urdu digitization work and this saves you the headache it saved me, that's the whole point of putting it up.

If you hit a character InPage doesn't recognize after conversion, the app will flag it in the "Unmapped Characters" report — feel free to open an issue with the character and I'll take a look at extending the mapping table.

---

**Built by [Usman](https://github.com/theusmandev)**
