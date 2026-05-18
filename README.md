# ⚖️ NaijaLex – Nigerian Legal Assistant

A production-ready AI chatbot that helps Nigerians navigate the 1999 Constitution, statutes, regulations, case law, and any legal bottleneck under Nigerian law.

---

## Features

- 🤖 Powered by **Claude claude-sonnet-4-20250514** with web search enabled
- 📜 Covers Nigerian Constitution, CAMA 2020, Land Use Act, Labour Act, NDPA 2023, and more
- 🔍 Live web search for recent court decisions and legislative updates
- 🇳🇬 12 quick-topic shortcuts (Constitutional Rights, Land Law, Business, etc.)
- 💬 Full conversation history within session
- 🎨 Professional green-and-gold Nigerian-themed UI

---

## Local Setup

### 1. Clone / download the project

```bash
cd naija_lex
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Add your Anthropic API key

Create the file `.streamlit/secrets.toml` (already in `.gitignore`):

```toml
ANTHROPIC_API_KEY = "sk-ant-YOUR_KEY_HERE"
```

Get your key at https://console.anthropic.com

### 4. Run locally

```bash
streamlit run app.py
```

Open http://localhost:8501 in your browser.

---

## Deploy to Streamlit Cloud (Free)

1. Push this folder to a **GitHub repository** (the `.gitignore` keeps secrets safe)
2. Go to https://share.streamlit.io and sign in
3. Click **New app** → connect your GitHub repo → set `app.py` as the main file
4. Open **Advanced settings → Secrets** and paste:
   ```
   ANTHROPIC_API_KEY = "sk-ant-YOUR_KEY_HERE"
   ```
5. Click **Deploy** — your app will be live in ~60 seconds!

---

## Deploy to Other Platforms

### Railway / Render / Fly.io
Set the environment variable `ANTHROPIC_API_KEY` in the platform dashboard.
The app reads it via `st.secrets` which also checks `os.environ`.

### Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

---

## Project Structure

```
naija_lex/
├── app.py                   # Main Streamlit application
├── requirements.txt         # Python dependencies
├── .gitignore               # Keeps secrets.toml out of git
├── .streamlit/
│   ├── config.toml          # Theme & server settings
│   └── secrets.toml         # 🔒 LOCAL ONLY — never commit
└── README.md
```

---

## Legal Disclaimer

NaijaLex provides **general legal information**, not formal legal advice. For specific disputes or matters with legal consequences, always consult a qualified Nigerian lawyer.

---

*Built with ❤️ for Nigeria | Powered by Anthropic Claude*
