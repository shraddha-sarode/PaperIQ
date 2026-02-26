# PaperIQ
 PaperIQ – AI Academic Writing Analyzer 
PaperIQ is an AI-powered academic writing evaluation tool developed during Infosys 
Springboard Virtual Internship 6.0. 
It analyzes research documents and provides: 
• Language Quality Score 
• Coherence Score 
• Reasoning Strength 
• Lexical Sophistication 
• Readability Index 
• Smart Section Summaries 
• PDF Downloadable Report --- 
 Installation 
1. Clone or download the project folder. 
2. Create virtual environment: 
python -m venv venv 
3. Activate environment: 
Windows: venv\Scripts\activate 
Mac/Linux: source venv/bin/activate 
4. Install dependencies: 
pip install -r requirements.txt 
5. Download NLP corpora: 
python -m textblob.download_corpora --- 
 Run Application 
streamlit run app.py --- 
## 
 Supported File Types 
• PDF 
• DOCX 
• TXT --- 
## 🛠 Technologies Used 
• Python 
• Streamlit 
• TextBlob 
• NumPy 
• Plotly 
• pdfplumber 
• python-docx 
• FPDF
