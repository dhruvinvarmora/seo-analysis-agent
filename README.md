# SEO Analysis Agent 🚀

An AI-powered SEO analysis agent built using **CrewAI** as part of the **CrowdWisdomTrading Internship Assessment**.  
The project analyzes a given URL, performs research, and generates SEO recommendations.

---

## 📌 Project Overview
This project implements an **SEO Analysis Agent** using CrewAI, integrating research flows and tools to provide actionable SEO insights.  

### Key Features
- Takes a **URL input** and performs SEO research.  
- Uses **CrewAI Flow** with multiple specialized agents.  
- Implements **RAG (Retrieval-Augmented Generation)** for enhanced reporting.  
- Provides structured **SEO recommendations and analysis reports**.  
- Extensible design for future improvements (multi-modal, YouTube integration, etc.).

---

## ⚙️ Technical Requirements
- **Language:** Python 3.10+  
- **Framework:** [CrewAI (latest)](https://docs.crewai.com/)  
- **LLM Provider:** [LiteLLM](https://github.com/BerriAI/litellm) + any supported model  
- **Tools:** BrightData SEO/Geo Agent, Web Scraping, RAG  
- **Optional UI Example:** [ag-ui-crewai-research](https://github.com/Folken2/ag-ui-crewai-research)

---

## 📂 Project Structure
```bash
seo-analysis-agent/
│── agents/                # CrewAI agent definitions
│   ├── research_agent.py   # Handles URL research and scraping
│   ├── seo_agent.py        # Analyzes SEO factors and issues
│   ├── recommend_agent.py  # Generates actionable SEO recommendations
│   └── report_agent.py     # Prepares the final SEO report

│── flows/                 # CrewAI flows with guardrails
│   └── seo_flow.py         # Defines the step-by-step workflow

│── utils/                 # Helper scripts
│   ├── parser.py           # HTML/text parsing functions
│   ├── metrics.py          # SEO scoring and metrics
│   └── logger.py           # Logging and error handling

│── examples/              # Sample input/output reports
│   └── example_output.json # Example SEO analysis result

│── main.py                # Entry point to run the SEO agent
│── requirements.txt       # Dependencies
│── README.md              # Documentation

🔧 Installation
1. Clone Repository
git clone https://github.com/dhruvinvarmora/seo-analysis-agent.git
cd seo-analysis-agent

2. Create Virtual Environment
python -m venv venv
source venv/bin/activate   # On macOS/Linux
venv\Scripts\activate

3. Install Dependencies
pip install -r requirements.txt

▶️ How to Run
Run the main script with a target URL:

python run_analysis.py https://example.com
