"""Google Cloud Text-to-Speech lewat REST API + API key.

API key dibaca dari env var GOOGLE_TTS_API_KEY (di Colab: dari Colab Secrets),
atau diisi langsung di aplikasi. Key tidak pernah disimpan ke file atau dicetak.
"""
import base64
import io
import json
import os
import re
from pathlib import Path

import numpy as np
import requests
import soundfile as sf

API = "https://texttospeech.googleapis.com/v1"
SR = 24000                       # sama dengan output OmniVoice
BATAS_BYTE = 4500                # batas Google 5000 byte per request, sisakan ruang


class GoogleTTSError(Exception):
    pass


def api_key(key_manual: str = "") -> str:
    key = (key_manual or "").strip() or os.environ.get("GOOGLE_TTS_API_KEY", "").strip()
    if not key:
        raise GoogleTTSError("API key Google belum diisi. Isi di kolom API key, atau simpan sebagai "
                             "secret GOOGLE_TTS_API_KEY di Colab.")
    return key


def _cek(resp: requests.Response):
    if resp.ok:
        return resp.json()
    try:
        pesan = resp.json().get("error", {}).get("message", "")
    except ValueError:
        pesan = resp.text[:300]
    petunjuk = ""
    if resp.status_code in (401, 403):
        petunjuk = (" Pastikan API key benar, Cloud Text-to-Speech API sudah di-enable, "
                    "dan billing aktif di project Google Cloud-nya.")
    raise GoogleTTSError(f"Google TTS menolak ({resp.status_code}): {pesan}{petunjuk}")


def daftar_voice(key: str, bahasa: str = "id-ID") -> list[dict]:
    """[{name, gender}] semua voice untuk bahasa itu, diurutkan per nama."""
    r = requests.get(f"{API}/voices", params={"languageCode": bahasa, "key": key}, timeout=30)
    voices = _cek(r).get("voices", [])
    return sorted(({"name": v["name"], "gender": v.get("ssmlGender", "")} for v in voices),
                  key=lambda v: v["name"])


def _bahasa_dari_voice(voice: str) -> str:
    m = re.match(r"([a-z]{2,3}-[A-Z]{2})-", voice)
    return m.group(1) if m else "id-ID"


def _potong(teks: str) -> list[str]:
    """Pecah teks per kalimat supaya tiap potongan < batas byte Google."""
    kalimat = re.split(r"(?<=[.!?])\s+|\n+", teks.strip())
    potongan, buf = [], ""
    for k in filter(None, (k.strip() for k in kalimat)):
        calon = f"{buf} {k}".strip()
        if len(calon.encode()) <= BATAS_BYTE:
            buf = calon
            continue
        if buf:
            potongan.append(buf)
        while len(k.encode()) > BATAS_BYTE:          # kalimat super panjang: potong per kata
            kata, sisa = k.split(" "), ""
            while kata and len(f"{sisa} {kata[0]}".encode()) <= BATAS_BYTE:
                sisa = f"{sisa} {kata.pop(0)}".strip()
            potongan.append(sisa)
            k = " ".join(kata)
        buf = k
    if buf:
        potongan.append(buf)
    return potongan


def sintesis(teks: str, voice: str, key: str, kecepatan: float = 1.0, nada: float = 0.0) -> np.ndarray:
    """Teks -> audio float32 mono 24 kHz. Teks panjang dipecah lalu disambung."""
    if not voice:
        raise GoogleTTSError("Pilih voice Google dulu.")
    hasil = []
    for bagian in _potong(teks):
        audio_cfg = {"audioEncoding": "LINEAR16", "sampleRateHertz": SR,
                     "speakingRate": float(kecepatan)}
        if nada and "Chirp" not in voice:            # voice Chirp tidak mendukung pitch
            audio_cfg["pitch"] = float(nada)
        body = {"input": {"text": bagian},
                "voice": {"languageCode": _bahasa_dari_voice(voice), "name": voice},
                "audioConfig": audio_cfg}
        r = requests.post(f"{API}/text:synthesize", params={"key": key}, json=body, timeout=120)
        wav = base64.b64decode(_cek(r)["audioContent"])
        audio, sr = sf.read(io.BytesIO(wav), dtype="float32")
        if audio.ndim > 1:
            audio = audio.mean(axis=1)
        hasil += [audio, np.zeros(int(sr * 0.25), dtype=np.float32)]   # jeda 0,25 dtk
    return np.concatenate(hasil[:-1]) if hasil else np.zeros(0, dtype=np.float32)


# ------------------------------------------------------- karakter (preset) ---
def _file_karakter(folder: Path) -> Path:
    return Path(folder) / "karakter_google.json"


def muat_karakter(folder: Path) -> dict:
    f = _file_karakter(folder)
    if not f.exists():
        return {}
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except ValueError:
        return {}


def simpan_karakter(folder: Path, nama: str, voice: str, kecepatan: float, nada: float):
    data = muat_karakter(folder)
    data[nama] = {"voice": voice, "kecepatan": float(kecepatan), "nada": float(nada)}
    _file_karakter(folder).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def hapus_karakter(folder: Path, nama: str):
    data = muat_karakter(folder)
    if data.pop(nama, None) is not None:
        _file_karakter(folder).write_text(json.dumps(data, indent=2, ensure_ascii=False),
                                          encoding="utf-8")
