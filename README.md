# Asisten QA Domain Hukum Indonesia - UAS Advanced NLP

- **Nama:** YUDI SAEFUL RIZAL
- **NIM:** 251012000151
- **Program Studi:** Teknik Informatika S-2, Universitas Pamulang
- **Domain:** Hukum Indonesia

## Struktur File
- `UAS_nlp.ipynb`: Notebook eksperimen lengkap (Seq2Seq RNN/GRU/LSTM + Attention, Transformer Flan-T5, LLM Zero-Shot, QLoRA Qwen2.5-1.5B, Deployment Ollama, dan Evaluasi).
- `data.csv`: Dataset 1.124 pasang tanya-jawab domain Hukum Indonesia (dibersihkan dari `Azzindani/Indonesian_Legal_QA`).
- `Modelfile`: Konfigurasi model Ollama (`asisten-hukum`) dari GGUF `Q4_K_M`.
- `app.py`: Aplikasi web tanya-jawab yang terhubung ke API lokal Ollama.
- `summary_results.csv` & `manual_eval_30_samples.csv`: Rekap metrik otomatis dan 30 sampel evaluasi manual.

## Menjalankan Aplikasi
1. Unduh file bobot model terkuantisasi `model-q4_k_m.gguf` (941 MB) melalui GitHub Releases:
   - **Link Model GGUF:** https://github.com/yudisaefulrizal/asisten-qa-hukum-uas-nlp/releases/tag/v1.0
   - Letakkan file `model-q4_k_m.gguf` di folder yang sama dengan `Modelfile`.
2. Pastikan Ollama terpasang, buat model dari `Modelfile`, dan uji via CLI (opsional):
   ```bash
   ollama serve
   ollama create asisten-hukum -f Modelfile
   ollama run asisten-hukum "Apa yang dimaksud buyback saham?"
   ```
3. Install dependensi dan jalankan aplikasi web:
   ```bash
   pip install -r requirements.txt
   python3 app.py
   ```
4. Buka `http://localhost:8000` di browser.
