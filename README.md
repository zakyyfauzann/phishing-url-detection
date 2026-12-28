# Deteksi Phishing URL

Proyek Ujian Akhir Praktikum (UAP) Machine Learning — Universitas Muhammadiyah Malang.

Aplikasi ini membantu pengguna memeriksa indikasi phishing dari alamat URL sebelum membuka suatu situs. Sistem menggunakan tiga model deep learning: CNN 1D, LSTM, dan GRU. CNN 1D digunakan sebagai model utama, sedangkan LSTM dan GRU tersedia sebagai pembanding.

Aplikasi menganalisis teks URL tanpa mengunjungi situs tujuan. Hasilnya merupakan indikasi berdasarkan pola yang dipelajari model, bukan jaminan bahwa sebuah situs aman atau berbahaya.

## Live Demo

Aplikasi dapat diakses secara online melalui Streamlit Community Cloud.

[Deteksi Phishing URL](https://phishing-uap-zakyy.streamlit.app)

## Tujuan

- Membangun sistem klasifikasi URL legitimate dan phishing berbasis character-level deep learning.
- Membandingkan performa CNN 1D, LSTM, dan GRU.
- Mengevaluasi generalisasi melalui pengujian internal dan eksternal.
- Mengukur dampak data enrichment terhadap kesalahan klasifikasi.
- Menyediakan antarmuka pemeriksaan URL yang mudah dipahami pengguna awam.

## Fitur aplikasi

| Fitur | Kegunaan |
|---|---|
| Cek link | Memasukkan URL, melihat klasifikasi dan skor indikasi phishing. |
| Bandingkan 3 model | Melihat prediksi CNN 1D, LSTM, dan GRU pada URL yang sama. |
| Edukasi | Memahami phishing dan langkah yang dapat dilakukan ketika menerima link mencurigakan. |
| Tentang sistem | Melihat pendekatan model, ringkasan dataset, metrik, grafik evaluasi, confusion matrix, dan ROC curve. |

## Dataset

Data berasal dari dua sumber publik:

- [PhiUSIIL Phishing URL Dataset — UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/967/phiusil-phishing-url-dataset)
- [PhreshPhish — Hugging Face](https://huggingface.co/datasets/phreshphish/phreshphish)

PhiUSIIL digunakan sebagai dataset awal. Data tambahan dari PhreshPhish (revisi v1.0.1) digunakan untuk memperluas variasi pola URL pada training dan validation. Sampel eksternal diambil dari test split resmi PhreshPhish dan disaring agar domainnya tidak tumpang tindih dengan data gabungan.

### Pembagian data akhir

| Pembagian | Jumlah URL | Fungsi |
|---|---:|---|
| Training | 213.701 | Mempelajari bobot model. |
| Validation | 41.520 | Mengevaluasi model selama training dan memilih konfigurasi. |
| Internal testing | 35.024 | Mengukur performa terhadap data uji PhiUSIIL. |
| **Total dataset gabungan** | **290.245** | Total training, validation, dan internal testing. |
| External testing | 10.000 | Mengukur performa pada sampel PhreshPhish yang terpisah. |

External testing terdiri atas 5.000 URL legitimate dan 5.000 URL phishing. Pemisahan domain digunakan untuk mengurangi risiko kebocoran data antarsplit. Jumlah 10.000 sampel eksternal tidak termasuk dalam total dataset gabungan.

Label yang digunakan pada sistem: `0 = Legitimate` dan `1 = Phishing`. PhiUSIIL awalnya menggunakan 1 untuk legitimate dan 0 untuk phishing. Label PhreshPhish (`benign` dan `phish`) disesuaikan dengan format PhiUSIIL terlebih dahulu, lalu target model diubah menggunakan `1 - label` pada proses encoding. Aturan yang sama diterapkan pada data pengujian.

## Alur pengembangan model

Diagram berikut merangkum proses eksperimen di Google Colab hingga model dapat digunakan dalam aplikasi.

```mermaid
flowchart TD
    A["PhiUSIIL - 235.795 URL"] --> B["Cleaning - 235.370 URL"]
    B --> C["GroupShuffleSplit dan character-level encoding"]
    C --> D["Baseline dan tuning - 6 model"]
    D --> E["Evaluasi internal, manual testing, analisis bias URL"]
    E --> F["Normalisasi URL dan cleaning ulang - 234.908 URL"]
    F --> G["Training normalized - 3 model"]
    G --> H["Evaluasi internal dan manual testing"]
    H --> I["Data enrichment"]
    P["PhreshPhish: train split - 60.000 sampel"] --> R["Filter URL dan domain - 55.337 URL"]
    R --> I
    I --> J["Data gabungan dan split berbasis domain - 290.245"]
    J --> K["Encoding: vocabulary dari training, panjang 200"]
    K --> L["Training combined - 3 model"]
    L --> M["Validation F1: pilih CNN 1D sebagai model utama"]
    T["PhreshPhish: test split resmi"] --> U["Filter domain terpisah dan sampel 10.000 URL"]
    U --> N["Evaluasi internal dan eksternal akhir"]
    M --> N
    G --> V["Perbandingan normalized dan combined pada external test yang sama"]
    N --> V
    V --> O["Ekspor model, tokenizer, konfigurasi dan hasil"]
    O --> S["Integrasi dan deployment Streamlit"]
```

Pembentukan vocabulary menggunakan data training. URL validation dan testing ditransformasikan menggunakan vocabulary dan aturan preprocessing yang sama, tanpa mempelajari ulang vocabulary dari data uji.

### Preprocessing

1. **Cleaning:** memeriksa data URL dan label, serta membersihkan data yang tidak valid atau berulang.
2. **Normalisasi:** menghapus spasi di awal dan akhir input. Garis miring tunggal pada akhir alamat utama dihapus apabila tidak terdapat query atau fragment. Bagian path selain garis miring tunggal, query, dan fragment tetap dipertahankan.
3. **Character-level encoding:** setiap karakter dipetakan menjadi indeks integer berdasarkan vocabulary tokenizer. Karakter yang tidak dikenal dipetakan ke token `[UNK]`.
4. **Padding dan truncation:** model menerima urutan 200 indeks karakter. URL pendek diisi nol pada bagian akhir, sedangkan URL panjang dibatasi sampai 200 karakter pertama.
5. **Klasifikasi:** keluaran model berupa skor antara 0 dan 1. Pada threshold 0,5, skor yang mencapai atau melampaui threshold diklasifikasikan sebagai phishing.

| Konfigurasi akhir | Nilai |
|---|---:|
| Vocabulary size | 158 |
| Maximum sequence length | 200 |
| Threshold | 0,5 |
| Jumlah kelas | 2 |

Contoh normalisasi: `https://www.google.com/` menjadi `https://www.google.com`. URL yang mengandung path atau query tidak disederhanakan menjadi domain saja.

## Model deep learning

| Model | Cara kerja secara umum |
|---|---|
| CNN 1D | Filter konvolusi mengenali pola lokal pada deretan karakter URL. |
| LSTM | Jaringan recurrent yang menggunakan memori dan mekanisme gate untuk mempelajari hubungan sekuensial. |
| GRU | Jaringan recurrent yang menggunakan mekanisme gate lebih sederhana untuk mempelajari informasi sekuensial. |

Ketiga arsitektur menerima representasi karakter yang sama. Karena cara mempelajari pola dan bobot model berbeda, skor prediksi pada URL tertentu tidak harus sama.

### Ringkasan eksperimen akhir

Sebanyak 12 model dilatih: tiga baseline, tiga tuned, tiga normalized, dan tiga combined. Pada setiap training, model terbaik disimpan berdasarkan validation loss; pilihan konfigurasi antarmodel menggunakan validation F1-Score.

Ketiga model menerima input 200 karakter dengan embedding 64 dimensi. CNN 1D menggunakan 64 filter, kernel berukuran 5, dan GlobalMaxPooling1D. LSTM dan GRU menggunakan 64 unit dengan masking pada token padding. Lapisan klasifikasi memakai Dense 32 unit (ReLU), Dropout 0,3, dan Dense 1 unit (sigmoid). Training menggunakan Adam, binary crossentropy, maksimal 10 epoch, batch size 256, serta early stopping dengan patience 3.

Ringkasan berikut menunjukkan konfigurasi akhir ketiga model yang diekspor.

| Model | Learning rate | Best epoch | Validation accuracy | Validation F1 | Parameter |
|---|---:|---:|---:|---:|---:|
| **CNN 1D** | 0,0005 | 9 | 97,89% | **97,47%** | 32.769 |
| GRU | 0,0010 | 10 | 97,63% | 97,16% | 37.185 |
| LSTM | 0,0005 | 10 | 97,31% | 96,77% | 45.249 |

CNN 1D dipilih berdasarkan F1-Score validation tertinggi, bukan karena menghasilkan skor phishing paling rendah atau paling tinggi pada satu contoh URL.

## Alur sistem aplikasi

Diagram ini menjelaskan apa yang terjadi ketika pengguna menempelkan URL dan menekan tombol Cek link.

```mermaid
flowchart TD
    A["Pengguna memasukkan URL"] --> B["Validasi format URL"]
    B --> C{"Format valid?"}
    C -->|Tidak| D["Tampilkan pesan perbaikan input"]
    D --> A
    C -->|Ya| E["Normalisasi URL"]
    E --> F["Character-level encoding dengan tokenizer.json"]
    F --> G["Padding atau truncation - 200 karakter"]
    G --> H["Ambil CNN 1D dari cache atau muat model"]
    H --> I["Inference: keluaran skor 0 sampai 1"]
    I --> J{"Skor >= 0,5?"}
    J -->|Ya| K["Terindikasi phishing"]
    J -->|Tidak| L["Tidak terindikasi phishing"]
    K --> M["Tampilkan skor, hasil, dan saran"]
    L --> M
    M --> N{"Bandingkan 3 model?"}
    N -->|Ya| O["Jalankan LSTM dan GRU pada URL yang sama"]
    O --> P["Tampilkan tabel perbandingan CNN 1D, LSTM, GRU"]
    N -->|Tidak| Q["Selesai atau cek URL lain"]
    P --> Q
```

- `app.py` mengatur antarmuka, validasi input, navigasi, dan penyajian hasil.
- `predictor.py` memuat konfigurasi, melakukan preprocessing, dan menjalankan inference.
- `model_config.json` menyimpan lokasi artefak, panjang maksimum urutan, threshold, dan konfigurasi model.
- Model yang sudah dimuat disimpan menggunakan `lru_cache`, sehingga tidak perlu dimuat dari disk setiap kali pengguna memeriksa URL selama proses aplikasi masih berjalan.
- Mode perbandingan tidak mengubah hasil utama: klasifikasi utama tetap mengikuti CNN 1D.

## Evaluasi model

### Internal testing — 35.024 URL

| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC | FP | FN |
|---|---:|---:|---:|---:|---:|---:|---:|
| CNN 1D | 98,82% | 99,88% | 97,29% | 98,57% | **0,9986** | 17 | 397 |
| LSTM | 98,88% | 99,91% | 97,41% | 98,64% | 0,9984 | 13 | 380 |
| GRU | **99,22%** | **99,92%** | **98,22%** | **99,06%** | 0,9985 | **11** | **261** |

### External testing — 10.000 URL

| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC | FP | FN |
|---|---:|---:|---:|---:|---:|---:|---:|
| CNN 1D | **89,35%** | **86,93%** | 92,62% | **89,69%** | **0,9597** | **696** | 369 |
| LSTM | 83,47% | 81,56% | 86,50% | 83,96% | 0,9238 | 978 | 675 |
| GRU | 87,07% | 83,27% | **92,78%** | 87,77% | 0,9408 | 932 | **361** |

GRU memiliki akurasi internal tertinggi dan recall eksternal sedikit lebih tinggi. Namun, CNN 1D menunjukkan F1-Score, akurasi, dan ROC-AUC eksternal tertinggi dengan false positive paling sedikit. Karena itu, CNN 1D memberikan keseimbangan yang baik untuk aplikasi ini.

### Cara membaca metrik

- **Accuracy:** proporsi seluruh prediksi yang benar.
- **Precision:** proporsi URL yang benar-benar phishing dari seluruh URL yang diprediksi phishing.
- **Recall:** proporsi URL phishing yang berhasil dideteksi.
- **F1-Score:** rata-rata harmonik precision dan recall.
- **ROC-AUC:** kemampuan model membedakan kedua kelas pada berbagai threshold.
- **False Positive (FP):** URL legitimate yang salah ditandai sebagai phishing.
- **False Negative (FN):** URL phishing yang gagal ditandai.

### Confusion matrix

![Confusion matrix ketiga model pada external testing](results/final_external_confusion_matrix.png)

### ROC curve

![Perbandingan ROC curve pada external testing](results/final_external_roc_curve.png)

## Dampak data enrichment

Pada eksperimen awal, seluruh 134.850 URL legitimate PhiUSIIL setelah cleaning tidak memiliki path tambahan, sedangkan sebagian URL phishing memiliki path atau garis miring root. Manual testing menunjukkan bahwa penambahan garis miring pada alamat legitimate dapat mengubah prediksi menjadi phishing. Normalisasi mengurangi masalah format alamat utama, tetapi URL legitimate dengan path seperti artikel Wikipedia masih dapat salah diklasifikasikan. Normalisasi memperbaiki konsistensi URL dengan dan tanpa garis miring root, tetapi akurasi internal CNN 1D sedikit turun dari 99,83% menjadi 99,75%. Karena variasi URL legitimate dengan path masih kurang, data tambahan dari PhreshPhish digunakan untuk memperkaya variasi URL. Dari 60.000 sampel awal, 55.337 URL dipertahankan setelah cleaning dan penyaringan overlap; sebanyak 47.193 masuk training dan 8.144 masuk validation.

| Model | Accuracy sebelum | Accuracy sesudah | F1 sebelum | F1 sesudah | FP sebelum | FP sesudah |
|---|---:|---:|---:|---:|---:|---:|
| CNN 1D | 50,43% | 89,35% | 65,17% | 89,69% | 4.595 | 696 |
| LSTM | 51,07% | 83,47% | 65,10% | 83,96% | 4.457 | 978 |
| GRU | 51,10% | 87,07% | 65,27% | 87,77% | 4.486 | 932 |

Pada CNN 1D, akurasi meningkat 38,92 poin persentase dan false positive berkurang sebanyak 3.899. Recall sedikit menurun dari 92,76% menjadi 92,62%, sehingga false negative bertambah dari 362 menjadi 369. Artinya peningkatan keseimbangan performa disertai trade-off, bukan perbaikan mutlak seluruh metrik.

![Perbandingan model sebelum dan sesudah data enrichment](results/data_enrichment_comparison.png)

Sesuai urutan notebook, diagnosis bias menggunakan EDA dan manual testing dilakukan sebelum enrichment. Model combined telah selesai dilatih dan dipilih berdasarkan validation sebelum sampel external test resmi disiapkan. Pemeriksaan dataset gabungan menunjukkan nol duplikasi URL dan nol overlap domain antarsplit. Kedua versi (normalized dan combined) kemudian dievaluasi pada 10.000 URL eksternal yang sama, dengan pemeriksaan overlap domain bernilai nol. Sampel uji ini seimbang antar kelas dan bukan representasi pasti distribusi URL di internet; pengujian independen tambahan tetap bermanfaat.

## Struktur project

```text
phishing-url-detection/
├── app.py
├── predictor.py
├── model_config.json
├── requirements.txt
├── README.md
├── .gitignore
├── models/
│   ├── cnn_combined.keras
│   ├── lstm_combined.keras
│   └── gru_combined.keras
├── preprocessing/
│   └── tokenizer.json
└── results/
    ├── experiment_comparison.csv
    ├── normalization_comparison.csv
    ├── combined_validation.csv
    ├── combined_test_results.csv
    ├── data_enrichment_comparison.csv
    ├── data_enrichment_comparison.png
    ├── final_external_confusion_matrix.png
    ├── final_external_roc_curve.png
    ├── final_manual_predictions.csv
    └── final_experiment_summary.csv
```

## Teknologi dan environment

- Python 3.12 untuk menjalankan aplikasi lokal.
- TensorFlow dan Keras untuk model deep learning.
- NumPy untuk representasi input model.
- Pandas untuk pengolahan dan analisis data eksperimen.
- Streamlit untuk antarmuka aplikasi.
- Google Colab untuk pengembangan dan training model.

Versi dependensi aplikasi dicatat dalam `requirements.txt`. Eksperimen training dilakukan di Google Colab dan notebook disimpan terpisah. Artefak model yang sudah diekspor memungkinkan pengguna menjalankan dashboard tanpa mengulangi training.

## Cara menjalankan aplikasi

### Windows (Command Prompt)

Pastikan Python 3.12 dan Git telah terpasang.

```cmd
git clone https://github.com/zakyyfauzann/phishing-url-detection.git
cd phishing-url-detection
python --version
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Jika project sudah di-clone dan environment sudah dibuat, cukup aktifkan environment yang ada dan jalankan perintah Streamlit terakhir.

Buka [http://localhost:8501](http://localhost:8501) pada browser. Untuk menghentikan server, tekan Ctrl+C di terminal.

### Pengujian backend tanpa dashboard

```cmd
python predictor.py
```

Perintah tersebut menjalankan pengujian sederhana terhadap satu URL menggunakan ketiga model. Pengujian tidak membuka website tujuan.

## Keterbatasan dan pengembangan selanjutnya

- Model membaca karakter URL, bukan isi halaman, reputasi domain, sertifikat, redirect, atau perilaku situs.
- Skor indikasi bukan probabilitas keamanan yang telah dikalibrasi. Skor rendah tidak menjamin URL aman.
- URL dengan pola yang berbeda dari data latih dapat salah diklasifikasikan. Contohnya, URL pencarian Google tertentu masih menghasilkan false positive pada ketiga model.
- Model hanya membaca 200 karakter pertama URL. Informasi setelah batas tersebut tidak diperiksa.
- Performa internal yang tinggi tidak dapat dianggap sebagai akurasi yang berlaku untuk semua URL di internet.
- Pengembangan berikutnya dapat mencakup evaluasi pada dataset independen tambahan, kalibrasi skor dan threshold menggunakan data validasi, serta pengembangan antarmuka web khusus untuk portofolio.

## Keselamatan penggunaan

Gunakan aplikasi sebagai alat bantu pemeriksaan, bukan sebagai satu-satunya dasar keputusan keamanan. Untuk menguji URL phishing dari dataset, salin teks URL ke kolom pemeriksaan tanpa mengunjungi situs tersebut. Hindari memasukkan link pribadi yang memuat token, kata sandi, atau informasi akun.
