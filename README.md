# SimpliMed
### Privacy-First Medical AI — Powered by MedGemma

> Translate complex medical reports into plain English — without your data ever leaving your device.

**Live Demo:** https://simplimed-sigma.vercel.app

---

## What is SimpliMed?

SimpliMed is a web application that helps patients understand their medical reports. Many people receive medical reports full of complex terminology they don't understand. SimpliMed uses Google's **MedGemma 4B** AI model to translate medical jargon into simple, clear language anyone can understand.

Built for the **MedGemma Competition** by:
- Ismail Umar Ajingi
- Kitsanatorn Tachoravord
- Jirapat Ruengsri
- Pochvasin Parinyaprach

Advisor: Dr Jonathan Hoyin Chan

---

## Features

- 📄 **Plain English Explanation** — Translates your entire medical report to 6th grade reading level
- 🩺 **Questions for My Doctor** — Auto-generates smart questions to ask at your next appointment
- 💬 **Chat with Your Report** — Ask follow-up questions about your specific results
- 🔒 **Privacy First** — Your file never leaves your browser. Only extracted text is sent to MedGemma
- 🧹 **One-Click Data Clear** — Delete all local data instantly

---

## Privacy Architecture

```
Your Browser                          Google Colab
─────────────────                     ─────────────────
File Upload (local)                   MedGemma 4B
    ↓                                      ↑
OCR/Text Extraction  → Anonymized →  Flask API
(Tesseract.js)          Text Only    (ngrok tunnel)
    ↓
Results Displayed
```

**Your original file never leaves your device.**
Only anonymized extracted text is sent to MedGemma for analysis.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18 + TypeScript + Vite |
| AI Model | MedGemma 4B (google/medgemma-4b-it) |
| OCR | Tesseract.js (in-browser) |
| PDF Reading | pdfjs-dist |
| Backend | Python + Flask + HuggingFace Transformers |
| Deployment | Vercel (frontend) + Google Colab (backend) |
| Tunnel | ngrok |

---

## Running Locally

### 1. Frontend Setup

```bash
git clone https://github.com/AJINGS12/simplimed.git
cd simplimed
npm install
cp .env.example .env
# Add your backend URL to .env
npm run dev
```

Open http://localhost:5173

### 2. Backend Setup (Google Colab)

1. Go to https://colab.research.google.com
2. Create a new notebook
3. Set runtime to **T4 GPU**
4. Run this in the first cell:

```python
!pip install transformers accelerate bitsandbytes flask flask-cors pyngrok pillow torch -q
```

5. In the second cell, paste the backend code from `backend/SimpliMed_MedGemma_Backend.py`
6. Fill in your tokens:
   - HuggingFace token: https://huggingface.co/settings/tokens
   - ngrok token: https://dashboard.ngrok.com/get-started/your-authtoken
7. Run the cell and copy the ngrok URL
8. Paste the URL in your `.env` file as `VITE_API_BASE_URL=https://your-url.ngrok-free.app`

### 3. Get MedGemma Access

Request access at: https://huggingface.co/google/medgemma-4b-it

---

## Environment Variables

Create a `.env` file in the frontend folder:

```
VITE_API_BASE_URL=https://your-ngrok-url.ngrok-free.app
```

---

## Project Structure

```
simplimed/
├── src/
│   ├── App.tsx              # Main UI and all components
│   ├── utils/
│   │   ├── api.ts           # MedGemma API calls
│   │   └── ocr.ts           # In-browser OCR and text extraction
│   ├── main.tsx             # React entry point
│   └── index.css            # Global styles
├── backend/
│   └── SimpliMed_MedGemma_Backend.py  # Paste into Google Colab
├── .env.example
└── README.md
```

---

## Supported File Types

| Format | Method |
|--------|--------|
| `.txt` | Direct text read |
| `.pdf` | Text extraction + OCR fallback |
| `.jpg / .png` | Tesseract.js OCR |

---

## Disclaimer

SimpliMed is a wellness and education tool, not a medical device. It does not diagnose, treat, prevent, or cure diseases. It only translates existing clinical findings into plain language. Always discuss your results with your doctor.

---

## License

MIT License — open source for public benefit.