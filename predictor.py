import json
import numpy as np

from pathlib import Path
from urllib.parse import urlsplit
from functools import lru_cache
from tensorflow.keras.models import load_model


# Lokasi file project
BASE_DIR = Path(__file__).resolve().parent


# Memuat konfigurasi
with open(BASE_DIR / "model_config.json", encoding="utf-8") as file:
    config = json.load(file)


# Memuat tokenizer
with open(BASE_DIR / config["tokenizer"], encoding="utf-8") as file:
    tokenizer = json.load(file)


# Konfigurasi preprocessing
VOCABULARY = tokenizer["vocabulary"]
MAX_LEN = config["max_len"]
THRESHOLD = config["threshold"]

CHAR_TO_ID = {
    char: idx
    for idx, char in enumerate(VOCABULARY)
}


# Validasi dan normalisasi URL
def normalize_url(url):

    url = url.strip()

    if not url or any(char.isspace() for char in url):
        raise ValueError("Format URL tidak valid.")

    parts = urlsplit(url)

    if parts.scheme not in ["http", "https"] or not parts.hostname:
        raise ValueError("Masukkan URL dengan http:// atau https://.")

    if (
        parts.path == "/"
        and not parts.query
        and not parts.fragment
        and url.endswith("/")
    ):
        url = url[:-1]

    return url


# Character-level encoding
def encode_url(url):

    url = normalize_url(url)

    encoded = [
        CHAR_TO_ID.get(char, CHAR_TO_ID["[UNK]"])
        for char in url[:MAX_LEN]
    ]

    sequence = np.zeros((1, MAX_LEN), dtype=np.int32)

    sequence[0, :len(encoded)] = encoded

    return sequence


# Memuat model dan menyimpannya dalam cache
@lru_cache(maxsize=3)
def get_model(model_name):

    model_path = BASE_DIR / config["models"][model_name]

    return load_model(model_path, compile=False)


# Fungsi utama prediksi
def predict_url(url, model_name="CNN 1D"):

    sequence = encode_url(url)

    model = get_model(model_name)

    probability = float(
        model(sequence, training=False).numpy().ravel()[0]
    )

    prediction = (
        "Phishing"
        if probability >= THRESHOLD
        else "Legitimate"
    )

    return {
        "model": model_name,
        "prediction": prediction,
        "phishing_score": probability * 100
    }


# Pengujian backend
if __name__ == "__main__":

    test_url = "https://en.wikipedia.org/wiki/Machine_learning"

    print("URL:", test_url)

    for model_name in ["CNN 1D", "LSTM", "GRU"]:

        result = predict_url(test_url, model_name)

        print(
            f"{model_name}: {result['prediction']} | "
            f"Phishing Score: {result['phishing_score']:.2f}%"
        )