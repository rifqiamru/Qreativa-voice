# Qreativa Voice — TTS Bahasa Indonesia + Clone Voice

[![Buka di Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/rifqiamru/Qreativa-voice/blob/main/QreativaVoice_Colab.ipynb)

Aplikasi web lokal untuk mengubah teks bahasa Indonesia menjadi suara (.wav), termasuk clone voice dari rekaman 3–10 detik.

Mesin: **OmniVoice** (k2-fsa), model TTS zero-shot open-source dengan 600+ bahasa. Bahasa Indonesia termasuk yang didukung, dan pada benchmark paper-nya kemiripan suaranya lebih tinggi dari ElevenLabs.

## Fitur
- **Google TTS**: pakai voice Google Cloud Text-to-Speech dengan API key Anda sendiri. Voice, kecepatan, dan nada bisa disimpan sebagai **karakter** (misalnya `koda`), lalu tinggal dipilih tiap kali membuat suara. Teks panjang otomatis dipecah per kalimat lalu disambung jadi satu WAV. Normalisasi teks dan lafal Islami juga berlaku di sini.
- **Suara Bawaan**: pilih jenis kelamin, usia, dan nada, tanpa rekaman. Nama karakter tampil dalam bahasa Indonesia (Perempuan, Dewasa muda, Sedang, dst.) dengan nama aslinya (female, young adult, moderate pitch) dalam huruf kecil di sebelahnya.
- **Clone Voice**: upload atau rekam suara referensi. Transkripnya bisa diisi otomatis lewat Whisper.
- **Suara Tersimpan**: simpan hasil clone (misal `rifqi_promo`) supaya bisa dipakai berulang tanpa upload ulang.
- **Normalisasi teks Indonesia**: `Rp 750.000/org` dibaca "tujuh ratus lima puluh ribu rupiah per orang". Ini juga berlaku untuk jam, tanggal, persen, nomor HP, `anak2`, `yg/utk/dll`, dan sejenisnya.
- **Lafal Arab untuk konten Islami** (aktif bawaan, bisa dimatikan di Pengaturan): istilah Islami ditulis ulang sesuai tajwid sebelum dibacakan. Contohnya Allah → *Alloh*, Rasulullah → *Rosululloh*, SWT → *subhanahu wata'ala*, SAW/ﷺ → *shollallohu 'alaihi wasallam*, insya Allah, masya Allah, subhanallah, Allahu akbar, astaghfirullah, bismillahirrahmanirrahim, inna lillahi, r.a., dan a.s. Lam tetap dibaca tipis setelah kasrah, misalnya *alhamdulillah* dan *bismillah*.
- Output **WAV 24 kHz, 16-bit, mono** di folder `hasil/`. Lokasi folder bisa diubah lewat env var `QREATIVA_HASIL` dan `QREATIVA_SUARA`.

## Cara jalan

### Opsi A — Google Colab (paling mudah, GPU gratis)
1. Klik tombol **Open in Colab** di atas, atau buka langsung: https://colab.research.google.com/github/rifqiamru/Qreativa-voice/blob/main/QreativaVoice_Colab.ipynb
2. **Runtime → Change runtime type → T4 GPU**
3. **Runtime → Run all**. Saat diminta, izinkan akses Google Drive.
4. Klik link `gradio.live` yang muncul.

File WAV dan preset suara disimpan di Google Drive, folder `My Drive/Qreativa Voice`, jadi preset clone voice tidak hilang antarsesi. Model (±3 GB) di-download ke disk Colab setiap sesi, biasanya hanya ±1 menit. Kalau tidak mau pakai Drive, ubah `SIMPAN_DI_DRIVE = False` di sel nomor 2.

### Opsi B — Laptop/PC Windows
1. Install Python 3.10–3.12 dari python.org (centang *Add to PATH*)
2. Double-click `install_windows.bat` (sekali saja)
3. Double-click `run_windows.bat`. Browser akan terbuka ke http://127.0.0.1:7860

Saat pertama kali generate, aplikasi akan download model (±2–3 GB).

| Hardware | Perkiraan kecepatan |
|---|---|
| GPU NVIDIA ≥6 GB VRAM | jauh lebih cepat dari real-time |
| Mac M1/M2/M3 | cukup cepat |
| CPU saja | bisa, tapi lambat (puluhan detik per kalimat) |

## Google TTS (API key)
1. Di https://console.cloud.google.com buat atau pilih project, lalu enable **Cloud Text-to-Speech API**. Google mensyaratkan billing aktif, tetapi ada kuota gratis per bulan. Cek angkanya di halaman harga Google Cloud TTS.
2. Buat API key di **APIs & Services → Credentials → Create credentials → API key**. Sebaiknya batasi key itu hanya untuk Cloud Text-to-Speech API.
3. Di Colab, simpan key sebagai secret `GOOGLE_TTS_API_KEY` (ikon kunci di panel kiri) dan aktifkan *Notebook access*. Di PC, set env var `GOOGLE_TTS_API_KEY`, atau tempel key langsung di tab Google TTS (tidak disimpan).
4. Di tab **Google TTS**, klik **Muat daftar voice**, pilih voice yang biasa Anda pakai, atur kecepatan dan nada, lalu simpan sebagai karakter `koda`.

Jangan membagikan API key di chat, screenshot, atau commit ke GitHub.

## Tips supaya logat Indonesianya natural
1. **Logat ikut referensi.** Untuk logat Indonesia yang paling natural, clone dari rekaman orang Indonesia yang berbicara bahasa Indonesia. Kalau referensinya bahasa Inggris, hasilnya akan terdengar seperti bule berbahasa Indonesia.
2. Referensi idealnya **5–10 detik**, satu orang, tanpa musik atau gema, dengan intonasi yang mirip dengan output yang diinginkan (ceria untuk iklan, tenang untuk narasi).
3. Isi transkrip referensi secara manual kalau sempat, karena lebih akurat daripada transkrip otomatis.
4. Buat beberapa preset, misalnya `promo_ceria`, `narasi_tenang`, dan `cs_ramah`, lalu simpan di Suara Tersimpan.
5. Pakai kualitas 32, atau 48 untuk hasil final. Pakai 16 untuk draft cepat.

## Lisensi dan etika
- Kode OmniVoice: Apache 2.0. Untuk pemakaian komersial (iklan klien, dsb.), cek ulang lisensi **bobot model** di halaman Hugging Face `k2-fsa/OmniVoice`, karena beberapa sumber menyebutnya non-komersial.
- Clone hanya suara sendiri atau suara orang yang sudah memberi izin. Meniru suara orang lain tanpa izin bisa bermasalah secara hukum (UU ITE dan UU PDP).

## Struktur
```
app.py              aplikasi (Gradio)
teks_id.py          normalisasi teks Indonesia (bisa dipakai terpisah)
google_tts.py       Google Cloud TTS (REST + API key) dan preset karakter
QreativaVoice_Colab.ipynb versi Google Colab
hasil/              output .wav
suara_tersimpan/    preset suara clone (.pt) dan karakter Google (karakter_google.json)
```
