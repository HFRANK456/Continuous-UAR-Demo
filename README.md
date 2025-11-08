# Continuous UAR Demo

An integrated **Python + Ollama Agent** workflow for continuous **User Access Review (UAR)** monitoring and automated summarization.

## 🚀 Features
- Connects to user access records or logs.  
- Summarizes UAR reports automatically using local or API-based models.  
- Supports **Ollama** for on-device AI inference.  
- Modular architecture: `uar_agent.py`, `summarize_uar.py`, and `create_db.py`.  

## 🧩 Project Structure
continuous-uar-demo/
│
├── create_db.py # Initializes SQLite DB for UAR data
├── summarize_uar.py # Summarizes reports and outputs markdown summaries
├── uar_agent.py # Agent logic (connects to Ollama or OpenAI)
├── uar_demo.db # Example database
├── .venv/ # Virtual environment (ignored in Git)
└── README.md


## ⚙️ Setup
```bash
# Clone the repo
git clone https://github.com/HFRANK456/Continuous-UAR-Demo.git
cd Continuous-UAR-Demo

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run demo
python3 summarize_uar.py
- Ensure Ollama is installed and serving locally (ollama serve).
- Add your own data or integrate external UAR sources via uar_agent.py.
