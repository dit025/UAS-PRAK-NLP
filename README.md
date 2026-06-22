# 🚀 SmartTrip AI Core — Perencana Liburan Pintar & Evaluator Anggaran Otomatis

[![Framework](https://img.shields.io/badge/Framework-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![AI Ecosystem](https://img.shields.io/badge/LangChain-LangGraph-1C3C3A?style=for-the-badge&logo=chainlink&logoColor=white)](https://github.com/langchain-ai/langgraph)
[![Monitoring](https://img.shields.io/badge/Tracing-LangSmith-orange?style=for-the-badge&logo=analytics&logoColor=white)](https://www.langchain.com/langsmith)
[![Frontend](https://img.shields.io/badge/Frontend-HTML5_%2F_CSS3_%2F_JS-007ACC?style=for-the-badge&logo=html5&logoColor=white)]()

Proyek ini dikembangkan untuk memenuhi syarat **Ujian Akhir Semester (UAS) Mata Kuliah Natural Language Processing (NLP)**. **SmartTrip AI Core** adalah sistem pintar berbasis agen (*Stateful Multi-Agent System*) yang dirancang untuk menyusun rencana perjalanan (*itinerary*) sekaligus melakukan evaluasi kelayakan anggaran secara otomatis melalui arsitektur penanganan *loop* berulang (*conditional loop*).

---

## 📌 1. Deskripsi Proyek & Arsitektur Sistem

SmartTrip AI mengintegrasikan ekosistem **LangChain** dan **LangGraph** untuk membangun alur kerja berbasis graf agen (*Agentic Workflow*). Sistem tidak sekadar mengirim instruksi satu arah ke LLM, melainkan memproses data melalui struktur berbasis node untuk menjamin bahwa luaran (*output*) rencana liburan telah lolos validasi anggaran (*budget guardrail*).

### 🔄 Alur Kerja Multi-Agent (StateGraph Workflow)
1. **`retriever` Node**: Mengambil basis data kontekstual lokal (acuan estimasi biaya hotel, transportasi, dan kuliner di Bandung/Bali) untuk dimasukkan ke dalam state graf.
2. **`planner` Node**: Memanfaatkan LLM (`ChatOpenAI` dikonfigurasi ke endpoint Koboillm) untuk menyusun rencana harian terperinci beserta kalkulasi rincian biaya.
3. **`budget_guardrail_router` (Conditional Edge)**: Berperan sebagai pintu evaluasi otomatis. Jika ringkasan total biaya belum dihasilkan atau tidak logis, router akan melempar kembali status ke node `planner` untuk dilakukan revisi otomatis (maksimal hingga 2 kali iterasi balik) sebelum jawaban dikirim ke pengguna.

---

## 🛠️ 2. Fitur Utama & Kegunaan Library Wajib (Syarat UAS)

Sesuai dengan ketentuan lembar soal UAS NLP, aplikasi ini mengimplementasikan tiga pilar utama arsitektur LLM modern:

* **LangChain**: Digunakan sebagai komponen pembungkus utama interaksi LLM. Fitur yang digunakan meliputi manajemen prompt terstruktur, penggunaan `HumanMessage` untuk mempertahankan skema chat, serta abstraksi model via `ChatOpenAI`.
* **LangGraph**: Digunakan untuk menyusun alur logika stateful agen (`StateGraph`). Melalui skema kamus `TravelState` dan komponen `MemorySaver` (`thread_id`), sistem mampu merekam memori percakapan secara presisi per sesi interaksi pengguna.
* **LangSmith**: Terintegrasi penuh menggunakan pelacakan otomatis (*automatic tracing environment*). Fitur ini digunakan untuk memantau performa graf, melacak latensi eksekusi tiap node, menganalisis jalannya *conditional edge*, serta memetakan konsumsi token LLM saat proses evaluasi anggaran berlangsung.

### ✨ Fitur UI/UX Tambahan:
* **Interactive Cyber-Dark UI**: Tampilan web modern responsif dengan aksen neon gradien dan efek glassmorphism.
* **Session Management**: Integrasi dengan *LocalStorage* browser yang memungkinkan pengguna menambah sesi baru atau menghapus seluruh riwayat percakapan.
* **Architecture Report Card**: Elemen kartu laporan dinamis pada antarmuka untuk menunjukkan database referensi yang dipakai dan jumlah siklus iterasi validasi graf yang dilewati.
* **📥 Export to PDF / Print Action**: Tombol fungsional untuk mengonversi hasil rencana perjalanan langsung menjadi dokumen siap cetak.

---

## 📸 3. Screenshot Tampilan Aplikasi

Berikut adalah bukti dokumentasi visual dari antarmuka berjalan **SmartTrip AI Core**:

![SmartTrip AI Core Interface](assets/image.png)
*Gambar: Tampilan Antarmuka Perencanaan Itinerary beserta Fitur Eksport/Cetak.*

---

## 💻 4. Cara Menjalankan Program (Instalasi & Run)

Ikuti instruksi di bawah ini untuk menjalankan aplikasi di lingkungan lokal Anda:

### Langkah 1: Kloning Repositori
```bash
git clone [https://github.com/USERNAME/NAMA_REPOSITORY.git](https://github.com/USERNAME/NAMA_REPOSITORY.git)
cd NAMA_REPOSITORY

```

### Langkah 2: Buat & Aktifkan Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / MacOS
python3 -m venv venv
source venv/bin/activate

```

### Langkah 3: Instal Dependensi Komponen

```bash
pip install -r requirements.txt

```

### Langkah 4: Konfigurasi Variabel Lingkungan (`.env`)

Buat file bernama `.env` di dalam direktori root proyek Anda (sejajar dengan `main.py`) dan isi nilai konfigurasi berikut:

```env
KOBOILLM_API_KEY=isi_api_key_koboillm_anda

# Konfigurasi Wajib Pengawasan LangSmith Tracing
LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT=[https://api.smith.langchain.com](https://api.smith.langchain.com)
LANGCHAIN_API_KEY=isi_api_key_langsmith_anda
LANGCHAIN_PROJECT=SmartTrip-AI-Engine

```

### Langkah 5: Jalankan Server Backend (FastAPI)

Eksekusi program menggunakan perintah terminal berikut:

```bash
python main.py

```

Server backend otomatis berjalan pada alamat: `http://127.0.0.1:8080`

### Langkah 6: Akses Aplikasi

Buka browser Anda lalu ketik dan masuk ke URL `http://127.0.0.1:8080`. Sistem siap digunakan.

---
