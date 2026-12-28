"""Antarmuka Streamlit untuk proyek UAP deteksi phishing URL."""
import csv
import ipaddress
import math
import re
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

import streamlit as st

ROOT = Path(__file__).absolute().parent
RESULTS = ROOT / "results"
PRIMARY = "CNN 1D"
MODELS = (PRIMARY, "LSTM", "GRU")
EXAMPLES = {
    "Google": "https://www.google.com/",
    "Wikipedia": "https://en.wikipedia.org/wiki/Machine_learning",
    "GitHub": "https://github.com/tensorflow/tensorflow",
}
st.set_page_config(page_title="Cek Link Phishing | Deteksi Phishing URL",
                   layout="wide", initial_sidebar_state="collapsed")
state = st.session_state
state.setdefault("page", "Cek link")


# Semua gaya ada di sini agar cukup mengganti satu file.
st.html("""
<style>
:root {
  --ink: #182629;
  --muted: #58676b;
  --accent: #106a60;
  --line: #e0e5e4;
  --paper: #ffffff;
}
[data-testid=stAppViewContainer], .stApp {
  background: var(--paper); color: var(--ink); color-scheme: light;
}
header[data-testid=stHeader], #MainMenu, [data-testid=stToolbar], footer {display:none}
.stApp .stMainBlockContainer {max-width:none; padding:0 0 32px}
.stApp .stMainBlockContainer>[data-testid=stVerticalBlock] {gap:0}
.stApp [data-testid=stHtml], .stApp button, .stApp input {
  font-family: "Segoe UI", Arial, sans-serif; 
}
.stApp [data-testid=stHtml] {color:var(--ink); line-height:1.6}
.stApp button p {font-size:14px; font-weight:600; margin:0!important}
.stApp button:focus-visible, .stApp summary:focus-visible {
  outline:2px solid var(--accent); outline-offset:4px
}
.stApp button[kind*=primary] {
  background:var(--accent); color:white; border:1px solid var(--accent);
  border-radius:6px; min-height:46px; padding:0 20px; box-shadow:none
}
.stApp button[kind*=primary]:hover {background:#084d45; border-color:#084d45}
.stApp button[kind=secondary] {
  min-height:44px; background:white; color:var(--accent); border:1px solid #b5c6c3;
  border-radius:6px; padding:0 14px
}
.stApp button[kind=secondary]:hover {background:#f4f9f8; border-color:var(--accent)}
.stApp .st-key-top {
  padding:0 max(5vw,(100% - 960px)/2); min-height:68px;
  background:#ffffff; box-shadow:inset 0 -1px var(--line); gap:0
}
.site-name {font-size:17px; font-weight:650; letter-spacing:-.35px; color:var(--ink); white-space:nowrap}
.stApp .st-key-menu {gap:28px; flex-wrap:nowrap}
.stApp .st-key-menu button {
  border:0; border-radius:0; background:transparent; padding:0;
  height:68px; color:var(--muted); white-space:nowrap
}
.stApp .st-key-menu button:hover, .stApp .st-key-menu .st-key-current button {
  color:var(--accent); box-shadow:inset 0 -2px var(--accent)
}
.stApp .st-key-panel, .stApp .st-key-page, .stApp .st-key-faq, .foot {
  width:min(90%,960px); margin-left:auto; margin-right:auto; min-width:0
}
.stApp .st-key-panel {padding:40px 0 0; gap:12px}
.stApp .st-key-panel [data-testid=stForm] {border:0; padding:0; gap:8px}
.stApp .st-key-search {gap:10px}
.stApp .st-key-search button {height:50px; min-width:120px}
.stApp .st-key-search button p {font-size:15px}
.stApp .st-key-search [data-testid=stTextInputRootElement] {
  min-height:50px; background:#ffffff; color:var(--ink);
  border:1px solid #b9c4c3; border-radius:6px;
}
.stApp .st-key-search [data-testid=stTextInputRootElement]:focus-within {
  border-color:var(--accent); box-shadow:0 0 0 2px #106a6022
}
.stApp .st-key-search input {
  color:var(--ink); background:#ffffff; -webkit-text-fill-color:var(--ink);
  font-size:16px; height:48px; caret-color:var(--accent)
}
.stApp .st-key-search input::placeholder {color:#6b7779; -webkit-text-fill-color:#6b7779; opacity:1}
.stApp .st-key-examples {gap:16px; margin-top:1px}
.stApp .st-key-examples button {
  padding:0; min-height:28px; background:none; color:var(--accent); border:0
}
.stApp .st-key-examples button p {font-weight:550;text-decoration:underline;text-underline-offset:3px}
.stApp .st-key-examples button:hover {color:#084d45}
.fieldtitle {font-size:14px; font-weight:600; color:var(--ink); margin-top:10px}
.smalltext,.note {font-size:14px; color:var(--muted);line-height:1.55}
.note {margin-top:2px; max-width:740px}
.stApp .st-key-faq {padding-top:24px;margin-top:35px;border-top:1px solid var(--line);gap:9px}
.stApp .st-key-page {padding-top:40px;gap:18px}
.intro {margin-bottom:10px}
.intro h1 {font-family:inherit; color:var(--ink); margin:0; padding:0;
  font-size:clamp(27px,3.2vw,36px); letter-spacing:-1.15px; font-weight:650; line-height:1.2
}
.intro p {font-size:16px; line-height:1.6; color:var(--muted); margin:12px 0 0; max-width:690px}
.stApp [data-testid=stHtml] h2 {
  font-family:inherit; font-size:20px; letter-spacing:-.4px; color:var(--ink);
  font-weight:650; padding:0; margin:0 0 8px
}
.sheet {margin:0}
.sheet details {border-bottom:1px solid var(--line)}
.sheet summary {
  cursor:pointer; list-style:none; display:flex; gap:12px; align-items:center;justify-content:space-between;
  font-size:15px;font-weight:600; padding:14px 0;color:var(--ink)
}
.sheet summary::-webkit-details-marker {display:none}
.sheet summary:after {
  content:'+';color:var(--accent);font-size:21px;font-weight:400;line-height:1
}
.sheet details[open] summary:after {content:'−'}
.sheet p,.bodycopy {font-size:15px;line-height:1.7;color:var(--muted);max-width:740px;margin:0 0 16px}
.sheet p a,.bodycopy a {color:var(--accent);text-decoration:underline;text-underline-offset:2px}
.foot {
  display:flex; justify-content:space-between; flex-wrap:wrap;gap:8px;
  color:#657375;padding-top:18px;margin-top:34px;font-size:12px;border-top:1px solid var(--line)
}
.alertbox {padding:12px 16px;background:#fff8eb;color:#795019;border-radius:4px;border-left:3px solid #c58b37}
.result {padding:16px 20px;background:#f4faf6;border-left:3px solid #20814b}
.result.warn {background:#fff6f5;border-left-color:#ae302d}
.result h2 {font-size:24px!important;line-height:1.3;margin:0 0 8px!important;color:#16643c!important}
.result.warn h2 {color:#9b2827!important}
.result p {margin:0;max-width:690px}
.host {font-size:14px;color:var(--muted);margin-bottom:10px}
.checked-url {font-size:14px;color:#334144;overflow-wrap:anywhere;direction:ltr;unicode-bidi:isolate}
.scoreline {
  display:flex;align-items:baseline;justify-content:space-between;
  gap:12px;margin-top:12px;border-bottom:1px solid var(--line);padding:0 0 9px
}
.scoreline strong {font-size:22px;font-weight:600;letter-spacing:-.5px;font-variant-numeric:tabular-nums}
.metrics {display:flex;flex-wrap:wrap;gap:24px;border-block:1px solid var(--line);padding:17px 0}
.metrics div {flex:1 1 130px}
.metrics strong {display:block;font-size:25px;letter-spacing:-.7px;font-weight:600}
.report {width:100%;overflow:auto;border:1px solid var(--line);border-radius:5px;background:#fff}
.report table {width:100%;font-size:14px;border-collapse:collapse;white-space:nowrap;font-variant-numeric:tabular-nums}
.report table :is(th,td) {text-align:right;border:0;border-bottom:1px solid var(--line);padding:12px 14px;color:var(--ink)}
.report table :is(th,td):first-child {text-align:left;font-weight:600}
.report th {background:#f2f5f4!important;font-weight:600}
.report tr:last-child td {border-bottom:0}
.report tr.best {background:#edf7f3}
.stApp [data-testid=stExpander] details {background:white;border:1px solid var(--line);color:var(--ink)}
.stApp [data-testid=stExpander] summary {background:#ffffff;color:var(--ink)}
.stApp [data-testid=stSpinner] {color:var(--muted)}
@media(max-width:680px) {
  .stApp .st-key-top {min-height:0;flex-direction:column;align-items:flex-start;padding-top:15px;gap:2px}
  .site-name {font-size:16px}
  .stApp .st-key-menu {gap:clamp(14px,6vw,26px)}
  .stApp .st-key-menu button {height:45px}
  .stApp .st-key-menu button p {font-size:13px}
  .stApp .st-key-panel,.stApp .st-key-page {padding-top:26px}
  .intro h1 {font-size:27px;letter-spacing:-.75px}
  .intro p {font-size:15px;margin-top:9px}
  .stApp .st-key-search {flex-direction:column;gap:8px;align-items:stretch}
  .stApp .st-key-search>div,.stApp .st-key-search button,.stApp .st-key-search .stButton {width:100%!important;flex:auto}
  .stApp .st-key-search button {height:46px}
  .stApp .st-key-examples {gap:3px 13px}
  .stApp .st-key-faq {padding-top:20px;margin-top:24px}
  .stApp [data-testid=stHtml] h2 {font-size:18px}
  .result {padding:12px 15px}
  .result h2 {font-size:21px!important}
  .report table {font-size:13px}
  .report table :is(td,th) {padding:10px 11px}
}

.model-summary {border-top:2px solid var(--accent);border-bottom:1px solid var(--line);padding:19px 0}
.model-summary .model-name {font-size:24px;font-weight:650;letter-spacing:-.5px;margin:1px 0 10px}
.model-summary .metrics {border:0;padding:5px 0 0;gap:16px}
.model-summary .metrics div {flex:1 1 90px;font-size:14px;color:var(--muted)}
.model-summary .metrics strong {color:var(--ink)}
.model-summary .metrics div:first-child strong {color:var(--accent)}
.model-summary .smalltext {margin:8px 0 0}
.eval-chart {padding:0 0 14px;margin-bottom:2px;border-bottom:1px solid var(--line)}
.eval-legend {display:flex;gap:18px;flex-wrap:wrap;margin:0 0 16px;font-size:13px;color:var(--muted)}
.eval-legend span {display:inline-flex;align-items:center;gap:6px}
.eval-legend i {display:inline-block;width:13px;height:9px;border-radius:1px}
.eval-row {display:grid;grid-template-columns:77px minmax(0,1fr);gap:12px;align-items:center;margin:0 0 15px}
.eval-name {font-size:14px;font-weight:600}
.eval-pair {display:grid;gap:6px;min-width:0}
.eval-line {display:grid;grid-template-columns:minmax(0,1fr) 60px;gap:10px;align-items:center}
.eval-track {height:12px;background:#eef1f0;border-radius:2px}
.eval-fill {height:100%;border-radius:2px}
.eval-accuracy {background:#106a60}
.eval-f1 {background:#819096}
.eval-value {text-align:right;font-size:13px;font-variant-numeric:tabular-nums}
.eval-axis {display:grid;grid-template-columns:77px minmax(0,1fr);gap:12px;font-size:11px;color:var(--muted)}
.eval-ticks {display:flex;justify-content:space-between;margin-right:70px}
@media(max-width:480px) {
  .model-summary .metrics {gap:10px}
  .model-summary .metrics strong {font-size:21px}
  .model-summary .metrics div {font-size:12px}
  .eval-row,.eval-axis {grid-template-columns:60px minmax(0,1fr);gap:8px}
  .eval-line {grid-template-columns:minmax(0,1fr) 56px;gap:5px}
  .eval-ticks {margin-right:61px}
  .eval-name,.eval-value {font-size:12px}
}
</style>
""")


def change_page(page):
    state.page = page
    clear_check()


def clear_check(value=""):
    state.address = value
    state.pop("check", None)
    state.pop("comparison", None)


def pct(number):
    return f"{number:.2f}%".replace(".", ",")


def validate_link(raw):
    """Validasi bentuk input. Jangan pernah mengambil atau mengikuti URL."""
    url = raw.strip()
    if not url:
        raise ValueError("Tempel link yang mau kamu cek dulu.")
    if len(url) > 8192:
        raise ValueError("Link terlalu panjang. Batas kolom ini 8.192 karakter.")
    if not url.lower().startswith(("http://", "https://")):
        raise ValueError("Salin alamat lengkapnya, termasuk https:// atau http:// di awal.")
    if any(c.isspace() or ord(c) < 32 or c in '<>\\' for c in url):
        raise ValueError("Ada spasi atau karakter yang tidak sesuai. Salin linknya saja.")
    try:
        parts = urlsplit(url)
        host = parts.hostname
        _ = parts.port
        if not host:
            raise ValueError
        ascii_host = host.rstrip(".").encode("idna").decode("ascii")
        try:
            ipaddress.ip_address(ascii_host)
        except ValueError:
            if ("." not in ascii_host or len(ascii_host) > 253
                    or all(x.isdigit() for x in ascii_host.split("."))
                    or any(not re.fullmatch(r"[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?", x)
                           for x in ascii_host.split("."))):
                raise ValueError
    except (ValueError, UnicodeError):
        raise ValueError("Alamat situsnya belum lengkap. Contohnya https://www.google.com.")
    if parts.username is not None:
        raise ValueError("Link berisi informasi akun di bagian alamat. Jangan kirim link pribadi.")
    return url, ascii_host


def run_model(url, name):
    from predictor import predict_url
    result = predict_url(url, name)
    score = float(result["phishing_score"])
    if not math.isfinite(score) or not 0 <= score <= 100 or result["prediction"] not in ("Legitimate", "Phishing"):
        raise ValueError("Hasil model tidak valid")
    return score, result["prediction"] == "Phishing"


def analyze():
    raw = state.address
    try:
        url, host = validate_link(raw)
    except ValueError as exc:
        return str(exc)
    try:
        # Impor saat pengguna menekan tombol supaya halaman awal cepat terbuka.
        from predictor import normalize_url, MAX_LEN
        normalized = normalize_url(url)
        score, flagged = run_model(url, PRIMARY)
    except Exception:
        return "Pemeriksaan gagal. Coba sekali lagi. Kalau masih gagal, hubungi pengelola."
    state.check = dict(url=url, host=host, score=score, flagged=flagged,
                       truncated=len(normalized) > MAX_LEN, limit=MAX_LEN)
    return ""


def questions(items):
    # Semua pertanyaan dan jawaban adalah teks statis milik aplikasi.
    body = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items)
    st.html(f'<div class="sheet">{body}</div>')


def show_form():
    st.html('<div class="fieldtitle">Alamat link</div>')
    with st.form("checker", border=False):
        with st.container(key="search", horizontal=True, wrap=False, vertical_alignment="center"):
            st.text_input("Alamat link", key="address", label_visibility="collapsed",
                          placeholder="https://...",
                          autocomplete="off")
            submit = st.form_submit_button("Cek link", type="primary")
    if submit:
        with st.spinner("Sedang memeriksa link…"):
            message = analyze()
        if not message:
            st.rerun()
        st.html(f'<div class="alertbox" role="alert">{escape(message)}</div>')
    with st.container(horizontal=True, vertical_alignment="center", key="examples"):
        st.html('<span class="smalltext">Coba contoh:</span>', width="content")
        for label, url in EXAMPLES.items():
            st.button(label, type="tertiary", on_click=clear_check, args=(url,))
    st.html('<div class="note">Kami hanya membaca teks URL. Hindari link yang berisi data pribadi, termasuk link reset kata sandi.</div>')


def comparison_table(values):
    rows = ""
    for name, (score, flag) in values.items():
        label = "Terindikasi" if flag else "Tidak terindikasi"
        rows += f"<tr><td>{name}</td><td>{pct(score)}</td><td>{label}</td></tr>"
    st.html('<div class="report"><table><thead><tr><th>Model</th><th>Skor</th><th>Phishing</th></tr>'
            f'</thead><tbody>{rows}</tbody></table></div>')
    st.html('<div class="smalltext">Hasil utama tetap mengikuti CNN 1D. Setiap model '
            'menandai link saat skornya mencapai 50%.</div>')


def show_result():
    check = state.check
    if check["flagged"]:
        title = "Link ini terindikasi phishing"
        tip = ("Jangan buka dulu. Kalau pesannya mengatasnamakan bank atau layanan tertentu, "
               "cek lewat aplikasi resminya. Jangan berikan PIN, kata sandi, atau kode OTP.")
    else:
        title = "Tidak terindikasi phishing"
        tip = ("Tetap cek alamat situsnya sebelum masuk atau mengisi data pribadi. "
               "Kalau ragu, hubungi pengirim lewat nomor yang sudah kamu kenal.")
    preview = check["url"]
    if len(preview) > 220:
        preview = preview[:220] + "…"
    st.html(f'<div class="host">Link yang diperiksa<br><bdi class="checked-url">{escape(preview)}</bdi></div>')
    if check["truncated"]:
        st.html(f'<div class="alertbox">Link ini panjang. Hasil hanya mencakup {check["limit"]} karakter pertama.</div>')
    st.html(f"""
        <section class="result {'warn' if check['flagged'] else ''}" aria-live="polite">
          <h2>{title}</h2><p>{tip}</p>
        </section>""")
    st.html(f"""
        <div class="scoreline"><span>Skor indikasi phishing</span><strong>{pct(check["score"])}</strong></div>
        <div class="smalltext">Skor ini menunjukkan hasil model dalam membaca pola URL. Isi situs tidak diperiksa.
        Skor rendah tidak menjamin link aman.</div>""")
    with st.container(horizontal=True, vertical_alignment="center"):
        st.button("Cek link lain", type="primary", on_click=clear_check)
        compare = st.button("Bandingkan 3 model")
    if compare and "comparison" not in state:
        try:
            with st.spinner("Membandingkan prediksi…"):
                values = {PRIMARY: (check["score"], check["flagged"])}
                for name in MODELS[1:]:
                    values[name] = run_model(check["url"], name)
                state.comparison = values
        except Exception:
            st.html('<div class="alertbox">Perbandingan belum tersedia. Periksa file LSTM dan GRU.</div>')
    if "comparison" in state:
        comparison_table(state.comparison)


def scanner():
    with st.container(key="panel"):
        if "check" in state:
            st.html('<div class="intro"><h1>Hasil pemeriksaan</h1></div>')
            show_result()
        else:
            st.html("""<div class="intro"><h1>Cek link sebelum kamu buka.</h1>
              <p>Periksa indikasi phishing pada link dari chat, email, atau sumber lain tanpa membuka situs tujuannya.</p>
            </div>""")
            show_form()
    with st.container(key="faq"):
        st.html("<h2>Baru pertama kali cek link?</h2>")
        st.html('<p class="bodycopy">Di HP, tekan dan tahan link, lalu pilih “Salin link”. Di laptop, klik kanan link '
                'dan pilih “Salin alamat link”. Tempel di kolom di atas untuk memeriksanya.</p>')
        questions([
            ("Apa itu phishing?",
             "Phishing adalah penipuan yang memancing kamu memberikan data pribadi, seperti kata sandi, PIN, atau kode OTP."),
            ("Kalau hasilnya tidak terindikasi, boleh langsung dibuka?",
             "Hasil pemeriksaan belum menjamin situs aman. Sistem membaca teks URL, sehingga isi website dan tujuan setelah pengalihan tidak ikut diperiksa. Jika ragu, buka aplikasi resmi layanan tersebut."),
        ])
        with st.container(horizontal=True):
            st.button("Pelajari cara mengenali phishing", type="tertiary", on_click=change_page, args=("Edukasi",))


def education():
    st.html("""<div class="intro"><h1>Kenali cara kerja phishing</h1>
    <p>Pesan penipuan sering bikin kamu merasa harus buru-buru. Ambil waktu sebentar untuk mengecek ceritanya.</p></div>""")
    st.html("""<div class="alertbox"><b>Contoh pesan</b><br>“Paketmu tertahan. Perbarui alamat sekarang lewat link ini agar paket tidak dikembalikan.”</div>
    <br><h2>Apa yang perlu kamu cek?</h2>
    <p class="bodycopy">Kamu sedang menunggu paket? Buka aplikasi tempat kamu belanja dan lihat status pesanan.
    Kalau masih ragu, cari kontak kurir dari situs resminya. Hindari nomor yang hanya tercantum di pesan tadi.</p>""")
    questions([
        ("Nama pengirimnya familiar. Apa masih perlu dicek?",
         "Iya. Nama dan logo bisa ditiru. Kalau ada permintaan mendadak, hubungi orang atau layanan itu lewat kontak yang sudah kamu kenal."),
        ("Sudah terlanjur klik. Harus gimana?",
         "Tutup halaman dan jangan isi data. Kalau ada unduhan mencurigakan, jangan buka filenya. "
         "Perbarui perangkat lunak keamanan dan jalankan pemindaian."),
        ("Aku sempat memasukkan kata sandi atau kode OTP",
         "Segera buka aplikasi resmi layanan terkait. Ganti kata sandi, keluarkan perangkat lain dari akun, "
         "dan aktifkan verifikasi dua langkah. Kalau menyangkut rekening atau transaksi, segera hubungi bank lewat kanal resminya."),
    ])
    st.html('<p class="bodycopy">Bacaan lebih lanjut dari FTC tentang '
            '<a href="https://consumer.ftc.gov/articles/how-recognize-avoid-phishing-scams" target="_blank" rel="noopener noreferrer">mengenali phishing</a> dan '
            '<a href="https://consumer.ftc.gov/articles/how-recover-your-hacked-email-or-social-media-account" target="_blank" rel="noopener noreferrer">memulihkan akun</a>.</p>')



def external_overview(records):
    """Ringkasan dan grafik dari hasil evaluasi Colab, bukan prediksi live."""
    scores = {}
    for name in MODELS:
        record = records[name, "External"]
        accuracy = float(record["Accuracy"])
        f1 = float(record["F1-Score"])
        if not all(math.isfinite(v) and 0 <= v <= 1 for v in (accuracy, f1)):
            raise ValueError("Nilai evaluasi tidak valid")
        scores[name] = (100 * accuracy, 100 * f1)

    row = records[PRIMARY, "External"]
    auc = f'{float(row["ROC-AUC"]):.4f}' if row.get("ROC-AUC") else "—"
    acc, f1 = scores[PRIMARY]
    st.html(f"""
      <section class="model-summary" aria-label="Ringkasan model utama">
        <div class="smalltext">Model utama · Uji eksternal</div>
        <div class="model-name">{PRIMARY}</div>
        <div class="metrics">
          <div><strong>{pct(acc)}</strong>Akurasi</div>
          <div><strong>{pct(f1)}</strong>F1-Score</div>
          <div><strong>{auc}</strong>ROC-AUC</div>
        </div>
        <p class="smalltext">CNN 1D dipilih karena F1 validasinya paling tinggi (97,47%).
        Pada uji eksternal, dibanding LSTM dan GRU, model ini juga menghasilkan F1 tertinggi dan peringatan keliru paling sedikit.</p>
      </section>
    """)
    bars = []
    for name in sorted(MODELS, key=lambda n: scores[n][1], reverse=True):
        series = []
        for value, css_class, label in zip(scores[name], ("eval-accuracy", "eval-f1"), ("Akurasi", "F1-Score")):
            series.append(f"""
              <div class="eval-line" role="img" aria-label="{name}, {label}: {pct(value)}">
                <div class="eval-track"><div class="eval-fill {css_class}" style="width:{value:.6f}%"></div></div>
                <span class="eval-value">{pct(value)}</span>
              </div>
            """)
        bars.append(f'<div class="eval-row"><div class="eval-name">{name}</div><div class="eval-pair">{"".join(series)}</div></div>')
    st.html(f"""
      <section class="eval-chart">
        <h2>Perbandingan performa model</h2>
        <div class="smalltext">Uji eksternal · 10.000 URL · Diurutkan berdasarkan F1-Score</div>
        <div class="eval-legend"><span><i class="eval-accuracy"></i>Akurasi</span><span><i class="eval-f1"></i>F1-Score</span></div>
        {"".join(bars)}
        <div class="eval-axis"><div></div><div class="eval-ticks"><span>0%</span><span>50%</span><span>100%</span></div></div>
      </section>
    """)


def evaluation():
    with (RESULTS / "combined_test_results.csv").open(encoding="utf-8-sig", newline="") as f:
        records = {(r["Model"], r["Testing"]): r for r in csv.DictReader(f)}
    external_overview(records)
    # Urutan dan pilihan model mengikuti keputusan validasi di Colab.
    row = records[PRIMARY, "External"]
    fp, fn = int(float(row["FP"])), int(float(row["FN"]))
    st.html(f"""<h2>Seberapa sering prediksinya tepat?</h2>
    <p class="bodycopy">Dari 10.000 link uji PhreshPhish, CNN 1D salah menandai {fp} link biasa
    dan melewatkan {fn} link phishing. Sampel ini memuat 5.000 link per kelas dengan domain terpisah dari data latih dan validasi.</p>""")
    for split, name in [("External", "Uji eksternal · PhreshPhish"), ("Internal", "Uji internal · PhiUSIIL")]:
        body = ""
        for model in MODELS:
            r = records[model, split]
            cells = "".join(f"<td>{pct(100*float(r[k]))}</td>" for k in ("Accuracy","Precision","Recall","F1-Score"))
            auc = f'{float(r["ROC-AUC"]):.4f}' if r.get("ROC-AUC") else "—"
            body += f"""<tr class="{'best' if model==PRIMARY else ''}"><td>{model}</td>{cells}<td>{auc}</td></tr>"""
        st.html(f"""<b>{name}</b><div style="height:8px"></div><div class="report">
          <table><thead><tr><th>Model</th><th>Akurasi</th><th>Presisi</th><th>Recall</th><th>F1</th><th>ROC-AUC</th></tr></thead>
          <tbody>{body}</tbody></table></div>""")
    questions([
        ("Gimana cara baca angkanya?", "Akurasi menghitung semua prediksi yang tepat. Presisi mengukur berapa banyak "
         "peringatan yang benar. Recall mengukur berapa banyak link phishing yang terdeteksi. F1 merangkum presisi dan recall. ROC-AUC menilai kemampuan model membedakan kedua kelas pada berbagai ambang. "
         "Baris berwarna menandai model utama yang dipilih saat validasi."),
        ("Kenapa hasil kedua pengujian berbeda?", "Data uji internal berisi 35.024 link PhiUSIIL. "
         "Di data itu, link biasa cenderung pendek dan tidak memiliki path tambahan. Sampel dari data uji PhreshPhish "
         "punya pola berbeda. Data latih juga memuat contoh PhreshPhish dari bagian pelatihannya. Kedua hasil ini "
         "belum mewakili semua link di internet."),
    ])
    with st.expander("Kenapa data latihnya ditambah?"):
        st.html("""<p class="bodycopy">Di dataset awal, semua link biasa hanya berisi alamat utama. Model sempat salah
        menandai artikel Wikipedia sebagai phishing. Setelah menambah contoh dari PhreshPhish, kami menguji
        ulang kedua versi CNN 1D pada 10.000 link yang sama.</p>
        <div class="report"><table><tr><th>Versi CNN 1D</th><th>Akurasi</th><th>Salah tandai</th><th>Phishing lolos</th></tr>
        <tr><td>Sebelum</td><td>50,43%</td><td>4.595</td><td>362</td></tr>
        <tr class="best"><td>Sesudah</td><td>89,35%</td><td>696</td><td>369</td></tr></table></div>
        <br><p class="bodycopy">Peringatan keliru berkurang 3.899, sementara link phishing yang lolos bertambah 7.</p>""")
    for caption, filename in [
        ("Dampak penambahan data", "data_enrichment_comparison.png"),
        ("Confusion Matrix · Uji eksternal", "final_external_confusion_matrix.png"),
        ("ROC Curve · Uji eksternal", "final_external_roc_curve.png"),
    ]:
        path = RESULTS / filename
        if path.is_file():
            with st.expander(caption):
                st.image(str(path), width="stretch")


def about():
    st.html("""<div class="intro"><h1>Tentang sistem deteksi phishing</h1>
    <p>Proyek ini memakai deep learning untuk mengenali pola phishing dari susunan karakter pada URL.</p></div>
    <br><div class="metrics"><div><strong>213.701</strong>Link untuk melatih model</div>
    <div><strong>41.520</strong>Link validasi</div><div><strong>35.024</strong>Link uji internal</div></div>""")
    st.html("""<h2>Kenapa pakai CNN 1D?</h2>
    <p class="bodycopy">Tiga model belajar dari gabungan data PhiUSIIL dan PhreshPhish.
    CNN 1D memperoleh F1 validasi tertinggi (97,47%), sehingga dipilih sebagai model utama.
    Kamu bisa membandingkan hasilnya dengan LSTM dan GRU setelah pengecekan.</p>
    <p class="bodycopy">Sebelum dianalisis, garis miring tunggal di akhir alamat utama dihapus jika tidak ada kueri
    atau fragmen. Tiap karakter diubah menjadi angka. Model membaca sampai 200 karakter, lalu memberi skor.
    Mulai 50%, hasilnya ditandai terindikasi phishing.</p>
    <div class="alertbox"><b>Batas pemeriksaan</b><br>Model bisa salah menandai link yang berisi parameter pencarian.
    Saat diuji, ketiga model keliru menandai link hasil pencarian Google sebagai phishing.
    Skor model tidak menunjukkan peluang pasti sebuah situs berbahaya.</div>""")
    try:
        evaluation()
    except (OSError, ValueError, KeyError, csv.Error):
        st.html('<div class="alertbox">Data evaluasi belum bisa dibaca. Periksa results/combined_test_results.csv.</div>')
    st.html('<p class="bodycopy">Sumber data &nbsp; '
            '<a href="https://archive.ics.uci.edu/dataset/967/phiusil-phishing-url-dataset">PhiUSIIL di UCI</a> · '
            '<a href="https://huggingface.co/datasets/phreshphish/phreshphish">PhreshPhish di Hugging Face</a></p>')


# Navigasi dan tampilan utama
with st.container(horizontal=True, key="top", horizontal_alignment="distribute", vertical_alignment="center"):
    st.html('<div class="site-name">Deteksi Phishing URL</div>', width="content")
    with st.container(horizontal=True, key="menu", width="content"):
        for i, name in enumerate(["Cek link", "Edukasi", "Tentang sistem"]):
            st.button(name, key="current" if name == state.page else f"nav{i}",
                      type="tertiary", on_click=change_page, args=(name,))

if state.page == "Cek link":
    scanner()
else:
    with st.container(key="page"):
        if state.page == "Edukasi":
            education()
        else:
            about()
        st.button("Kembali ke cek link", on_click=change_page, args=("Cek link",), type="primary")

st.html('<div class="foot"><span>Proyek UAP Machine Learning · Universitas Muhammadiyah Malang</span></div>')
