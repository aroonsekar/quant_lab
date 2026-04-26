# Quant Lab: Algorithmic Trading Research Lab

Quant Lab is a professional-grade Streamlit application for backtesting, screening, and optimizing algorithmic trading strategies. It features an AI-powered strategy builder and advanced validation tools like Walk-Forward Analysis.

## Features
- **AI Strategy Builder:** Use natural language to describe and generate trading strategies.
- **Backtesting:** High-performance backtesting using `vectorbt`.
- **Optimization:** Grid search optimization for technical indicators.
- **Walk-Forward Analysis:** Professional-grade validation to prevent overfitting.
- **Strategy Library:** Curated examples of successful and cautionary trading tales.

## Prerequisites
- Python 3.8+
- [Groq API Key](https://console.groq.com/keys) (for AI features)

## Installation

1. **Clone the repository:**
   ```powershell
   git clone https://github.com/aroonsekar/quant_lab.git
   cd quant_lab
   ```

2. **Create a virtual environment:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

## Configuration

Quant Lab requires a Groq API key to power its AI features.

1. Create a `.env` file in the root directory:
   ```powershell
   New-Item .env
   ```

2. Add your Groq API key to the `.env` file:
   ```env
   GROQ_API_KEY="your_groq_api_key_here"
   ```

## Usage

Run the Streamlit application:
```powershell
streamlit run app.py
```

The app will be available in your browser at `http://localhost:8501`.

## Security Note
The `.env` file is excluded from version control via `.gitignore`. Never commit your API keys to GitHub.
