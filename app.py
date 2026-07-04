import streamlit as st
import io
import re
from collections import Counter

# ══════════════════════════════════════════════════════════════
#  ⚙️  SETTINGS & DICTIONARIES
# ══════════════════════════════════════════════════════════════

TYPO_FIXES = {
    'کلاشٹ': 'کلازٹ',
    'کلاسٹ': 'کلازٹ',
}

SYMBOL_REPLACEMENTS = {
    # Decorative / floral
    '✿': '☆', '❀': '*', '✾': '*', '❁': '*', '✽': '*', '❃': '*', '✸': '*', '✺': '*', '✻': '*', '✼': '*', '❋': '*',
    # Bullets / dots
    '•': '-', '·': '.', '‧': '.', '∙': '.', '●': 'o', '◉': 'o', '○': 'o', '◎': 'o', '◆': '*', '◇': '*', '■': '*', '□': '*', '▪': '-', '▫': '-', '▸': '>', '▹': '>',
    # Stars / hearts
    '★': '*', '☆': '*', '✦': '*', '✧': '*', '✩': '*', '✪': '*', '✫': '*', '✬': '*', '✭': '*', '✮': '*', '❤': '<3', '♥': '<3', '♡': '<3', '❥': '<3', '☀': '*', '✨': '*', '💫': '*', '🌟': '*',
    # Box-drawing / separators
    '═': '=', '─': '-', '━': '-', '│': '|', '┃': '|', '╔': '+', '╗': '+', '╚': '+', '╝': '+', '╠': '+', '╣': '+', '╦': '+', '╩': '+', '╬': '+', '▬': '-', '▭': '-', '▰': '-',
    # Typography
    '…': '...', '–': '-', '—': '-', '―': '-', '\u00AB': '"', '\u00BB': '"', '\u2039': '', '\u203A': '',
    # Misc
    '©': '(c)', '®': '(r)', '™': '(tm)', '°': 'deg', '±': '+/-', '½': '1/2', '¼': '1/4', '¾': '3/4',
    # Invisible characters
    '\u200B': ' ', '\u200C': ' ', '\u200D': '', '\uFEFF': '', '\u00A0': ' ',
}

CTRL = '\u0004'

PRE_REPLACEMENTS = [
    ('\u06CC\u0626', CTRL + '\u00A4' + CTRL + '\u00BF'),
    ('\u0623',       CTRL + '\u0081' + CTRL + '\u00BF'),
    ('\u0624',       CTRL + '\u00A2' + CTRL + '\u00BF'),
    ('\u0622',       CTRL + '\u0081' + CTRL + '\u00B3'),
]

_PRE_REPLACEMENT_CHARS = {'\u06CC', '\u0626', '\u0623', '\u0624', '\u0622'}

UNICODE_TO_INPAGE = {
    '\u06BA': CTRL + '\u00A1', '\u064D': CTRL + '\u00A8', '\u06F1': CTRL + '\u00D1', '\u06F2': CTRL + '\u00D2', '\u06F3': CTRL + '\u00D3',
    '\u06F4': CTRL + '\u00D4', '\u06F5': CTRL + '\u00D5', '\u06F6': CTRL + '\u00D6', '\u06F7': CTRL + '\u00D7', '\u06F8': CTRL + '\u00D8',
    '\u06F9': CTRL + '\u00D9', '\u06F0': CTRL + '\u00D0', '\u0642': CTRL + '\u203A', '\u0648': CTRL + '\u00A2', '\u0639': CTRL + '\u02DC',
    '\u0631': CTRL + '\u017D', '\u062A': CTRL + '\u201E', '\u06D2': CTRL + '\u00A5', '\u0621': CTRL + '\u00A3', '\u06CC': CTRL + '\u00A4',
    '\u06C1': CTRL + '\u00A6', '\u067E': CTRL + '\u0192', '\u060E': CTRL + '\u00F2', '\u0627': CTRL + '\u0081', '\u0633': CTRL + '\u2019',
    '\u062F': CTRL + '\u2039', '\u0641': CTRL + '\u0161', '\u06AF': CTRL + '\u009D', '\u06BE': CTRL + '\u00A7', '\u062C': CTRL + '\u2021',
    '\u06A9': CTRL + '\u0153', '\u0644': CTRL + '\u017E', '\u061B': CTRL + '\u00EA', '\u0632': CTRL + '\u0090', '\u0634': CTRL + '\u201C',
    '\u0686': CTRL + '\u02C6', '\u0637': CTRL + '\u2013', '\u0628': CTRL + '\u201A', '\u0646': CTRL + '\u00A0', '\u0645': CTRL + '\u0178',
    '\u060C': CTRL + '\u00ED', '\u06D4': CTRL + '\u00F3', '\u064B': CTRL + '\u00C7', '\u064A': CTRL + '\u00B8', '\u0610': CTRL + '\u00F8',
    '\u0626': CTRL + '\u00A3', '\u064C': CTRL + '\u00B5', '\u0651': CTRL + '\u00AD', '\u0652': CTRL + '\u00B1', '\uFDFA': CTRL + '\u00F6',
    '\u0611': CTRL + '\u00AE', '\u0691': CTRL + '\u008F', '\u0679': CTRL + '\u2026', '\u0601': CTRL + '\u00F7', '\u0657': CTRL + '\u00BE',
    '\u0670': CTRL + '\u00BD', '\u06C3': CTRL + '\u00B9', '\u064F': CTRL + '\u00AC', '\u2018': CTRL + '\u00FD', '\u2019': CTRL + '\u00FE',
    '\u0614': CTRL + '\u00CF', '\u0653': CTRL + '\u00B3', '\u0635': CTRL + '\u201D', '\u0688': CTRL + '\u0152', '\u0656': CTRL + '\u00B0',
    '\u063A': CTRL + '\u2122', '\u062D': CTRL + '\u2030', '\u0636': CTRL + '\u2022', '\u062E': CTRL + '\u0160', '\u0612': CTRL + '\u00E7',
    '\u0630': CTRL + '\u008D', '\u0698': CTRL + '\u2018', '\u062B': CTRL + '\u2020', '\u0638': CTRL + '\u2014', '\u0613': CTRL + '\u00E6',
    '\u0650': CTRL + '\u00AA', '\u064E': CTRL + '\u00AB', '\u061F': CTRL + '\u00EE', '[': CTRL + '\u00FA', ']': CTRL + '\u00FB',
    '.': CTRL + '\u00FC', '!': CTRL + '\u00DA', ',': CTRL + '\u00F9', '/': CTRL + '\u00F1', ')': CTRL + '\u00E1', '(': CTRL + '\u00E2',
    ':': CTRL + '\u00E9', ' ': CTRL + ' ',
    # Arabic letters mapped to Urdu equivalents
    '\u0647': CTRL + '\u00A6', '\u0643': CTRL + '\u0153', '\u0629': CTRL + '\u00B4', '\u0649': CTRL + '\u00A4', '\u0625': CTRL + '\u0081',
}

_RECOGNIZED_CHARS = set(UNICODE_TO_INPAGE.keys()) | _PRE_REPLACEMENT_CHARS
_URDU_RE   = re.compile(r'[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]')
_LATIN_RE  = re.compile(r'[A-Za-z]')

# ══════════════════════════════════════════════════════════════
#  LOGIC FUNCTIONS
# ══════════════════════════════════════════════════════════════

def apply_typo_fixes(text: str) -> str:
    for wrong, right in TYPO_FIXES.items():
        text = text.replace(wrong, right)
    return text

def apply_symbol_replacements(text: str, action: str) -> tuple[str, Counter]:
    replaced_counts = Counter()
    if action == 'ignore':
        return text, replaced_counts
        
    for sym, replacement in SYMBOL_REPLACEMENTS.items():
        if sym in text:
            count = text.count(sym)
            replaced_counts[sym] += count
            if action == 'replace':
                text = text.replace(sym, replacement)
            elif action == 'remove':
                text = text.replace(sym, '')
    return text, replaced_counts

def fix_english_for_rtl(line: str) -> str:
    if not _LATIN_RE.search(line): return line
    segments = []
    current, current_type = '', None
    for ch in line:
        ch_type = 'urdu' if _URDU_RE.match(ch) else ('english' if _LATIN_RE.match(ch) or ch.isdigit() else current_type or 'other')
        if ch_type != current_type and current:
            segments.append((current_type, current))
            current, current_type = ch, ch_type
        else:
            current += ch
            current_type = ch_type
    if current: segments.append((current_type, current))

    result = []
    for seg_type, seg_text in segments:
        if seg_type == 'english' and _LATIN_RE.search(seg_text):
            stripped, lead_sp, trail_sp = seg_text.strip(), seg_text[:len(seg_text)-len(seg_text.lstrip())], seg_text[len(seg_text.rstrip()):]
            lead_p, trail_p, tmp = '', '', stripped
            while tmp and not tmp[0].isalnum() and tmp[0] != ' ':
                lead_p += tmp[0]; tmp = tmp[1:]
            while tmp and not tmp[-1].isalnum() and tmp[-1] != ' ':
                trail_p = tmp[-1] + trail_p; tmp = tmp[:-1]
            words = tmp.split(' ')
            words.reverse()
            result.append(lead_sp + trail_p + ' '.join(words) + lead_p + trail_sp)
        else:
            result.append(seg_text)
    return ''.join(result)

def convert_line(line: str) -> tuple[str, set]:
    unmapped = set()
    for ch in line:
        if ch not in ('\n', '\t', '\r', CTRL) and ch.strip() and ch not in _RECOGNIZED_CHARS:
            unmapped.add(ch)
    for old, new in PRE_REPLACEMENTS:
        line = line.replace(old, new)
    result = [(UNICODE_TO_INPAGE[ch] if ch in UNICODE_TO_INPAGE else ch) for ch in line]
    return ''.join(result), unmapped

def convert_text(text: str) -> tuple[str, set, int, int]:
    text = re.sub(r'([\u06D2\u06BA])(?=[^\s\x00-\x7F\u060C\u061B\u061F\u06D4])', r'\1 ', text)
    lines = text.split('\n')
    converted_lines, all_unmapped = [], set()
    total_chars, unconverted_chars = 0, 0

    for line in lines:
        line = fix_english_for_rtl(line)
        converted, unmapped = convert_line(line)
        converted_lines.append(converted)
        all_unmapped |= unmapped
        for ch in line:
            if ch not in ('\n', '\r', '\t') and ch.strip():
                total_chars += 1
                if ch in unmapped: unconverted_chars += 1

    return '\n'.join(converted_lines), all_unmapped, total_chars, unconverted_chars

def read_txt(file_bytes: bytes) -> str:
    for enc in ['utf-8-sig', 'utf-8', 'utf-16', 'utf-16-le', 'utf-16-be', 'cp1256', 'iso-8859-6']:
        try:
            return file_bytes.decode(enc)
        except (UnicodeDecodeError, LookupError):
            continue
    raise ValueError("File kisi encoding se nahi parhi ja saki.")

def read_docx(uploaded_file) -> str:
    from docx import Document
    doc = Document(uploaded_file)
    lines = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            cells = ' | '.join(c.text.strip() for c in row.cells if c.text.strip())
            if cells: lines.append(cells)
    return '\n'.join(lines)

# ══════════════════════════════════════════════════════════════
#  STREAMLIT UI
# ══════════════════════════════════════════════════════════════

st.set_page_config(page_title="Urdu to InPage Converter", page_icon="📝", layout="wide")

st.title("📝 Unicode Urdu -> InPage Converter v4.3")
st.markdown("Yeh tool aapki `.docx` ya `.txt` files ko InPage ke qabil (readable) banata hai. Arabic text, English RTL masail, aur typo/space ki ghaltiyan automatically fix ho jayengi.")

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("⚙️ Settings")
    symbol_action = st.radio(
        "Decorative Symbols (✿, •, ★) ka kya karein?",
        ('replace', 'remove', 'ignore'),
        format_func=lambda x: x.capitalize(),
        help="Replace: Symbols ko asaan text se tabdeel karega (maslan ★ ko * banayega). Remove: Symbols delete kar dega. Ignore: As-is chhor dega."
    )
    
    st.info("""
    **InPage Mein Use Karne Ka Tarika:**
    1. File download karein.
    2. InPage open karke **File > Import...** (ya Import Text) par click karein.
    3. Downloaded `.txt` file select karein.
    4. Font **Noori Nastaleeq** set karein.
    """)

with col2:
    uploaded_file = st.file_uploader("Apni Novel/Text file upload karein (.txt, .docx)", type=['txt', 'docx'])

    if uploaded_file is not None:
        file_ext = uploaded_file.name.split('.')[-1].lower()
        
        with st.spinner('File parh raha hoon...'):
            try:
                if file_ext == 'txt':
                    text = read_txt(uploaded_file.getvalue())
                else:
                    text = read_docx(uploaded_file)
                
                # Processing
                text = apply_typo_fixes(text)
                text, replaced_counts = apply_symbol_replacements(text, symbol_action)
                converted, unmapped, total_chars, unconverted_chars = convert_text(text)
                
                converted_chars = total_chars - unconverted_chars
                pct = round(converted_chars / max(total_chars, 1) * 100, 2)
                
                # Output File
                out_filename = uploaded_file.name.rsplit('.', 1)[0] + '_InPage.txt'
                
                st.success("✅ Conversion Mukammal Ho Gayi!")
                
                st.download_button(
                    label="📥 Download InPage Ready File",
                    data=converted.encode('utf-8-sig'),
                    file_name=out_filename,
                    mime="text/plain",
                    use_container_width=True
                )
                
                # Report Section
                st.divider()
                st.subheader("📊 Conversion Report")
                
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Total Characters", f"{total_chars:,}")
                m2.metric("Mapped (Success)", f"{converted_chars:,}", f"{pct}%")
                m3.metric("Unmapped", f"{unconverted_chars:,}")
                m4.metric("Symbols Processed", f"{sum(replaced_counts.values()):,}")
                
                if replaced_counts and symbol_action != 'ignore':
                    with st.expander("Dekhein kon se symbols tabdeel/remove hue"):
                        for sym, cnt in replaced_counts.most_common(10):
                            st.write(f"**{sym}** (U+{ord(sym):04X}) : {cnt} martaba")

                if unmapped:
                    with st.expander("⚠️ Unmapped Characters (InPage mein masla kar sakte hain)"):
                        st.write("Yeh characters InPage format mein theek se map nahi hue:")
                        unmapped_list = sorted(list(unmapped))[:20]
                        for ch in unmapped_list:
                            st.write(f"Char: `{ch}` | Unicode: `U+{ord(ch):04X}`")
                        if len(unmapped) > 20:
                            st.write(f"...aur {len(unmapped)-20} mazeed characters.")
                else:
                    st.success("🎉 Koi unmapped character nahi! File 100% perfect hai.")

            except Exception as e:
                st.error(f"Error aagaya: {e}")