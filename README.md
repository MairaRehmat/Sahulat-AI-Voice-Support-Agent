# Sahulat AI — Voice-Enabled Support and Review Agent

A Streamlit frontend and FastAPI backend for multilingual Sahulat customer support.

## Important: preserve your existing data
Copy these project files into your existing `Sahulat_AI` folder. Keep your existing `data/` folder and `venv/`. Do not replace your CSV files or policy document.

Expected data files:
- `data/bookings.csv`
- `data/customers.csv`
- `data/providers.csv`
- `data/provider_availability.csv`
- `data/reviews.csv`
- `data/services.csv`
- `data/sahulat_policies_faq.md`

## Setup (Windows CMD)
Activate/use your existing virtual environment:
```bat
venv\Scripts\python.exe -m pip install fastapi uvicorn python-multipart groq python-dotenv streamlit pandas requests gTTS
```

Create or edit `.env` in the project root:
```env
GROQ_API_KEY=PASTE_YOUR_GROQ_API_KEY_HERE
GROQ_MODEL=llama-3.3-70b-versatile
SAHULAT_API_URL=http://127.0.0.1:8000
```
Do not share or upload your real API key.

## Run
Open two CMD terminals in the `Sahulat_AI` folder.

Terminal 1 — backend:
```bat
venv\Scripts\python.exe -m uvicorn backend:app --reload
```

Terminal 2 — frontend:
```bat
venv\Scripts\python.exe -m streamlit run frontend.py
```

Open the Streamlit URL shown in the terminal (usually http://localhost:8501).
API health check: http://127.0.0.1:8000/health

## Included features
- English, Urdu and Roman Urdu response generation using Groq when an API key is configured.
- Policy retrieval from the supplied `sahulat_policies_faq.md` file.
- Booking lookup from `bookings.csv`, enriched with customer/provider/service records.
- Provider average rating calculated by joining `reviews.csv` to `bookings.csv` on `booking_id`.
- Review sentiment/category heuristic.
- SQLite conversation history and support ticket storage.
- Voice recording in Streamlit, Groq Whisper transcription, editable transcript confirmation, and optional gTTS playback.
- Tool execution trace in the chat UI.

## Limitations / testing
This is a starter implementation. Verify all workflows with the supplied synthetic data before submission. The keyword-based routing and basic review sentiment logic are not a substitute for a trained classifier. The app should not be described as fully tested until you run the tests manually. Groq and voice features require a valid API key and internet access.
