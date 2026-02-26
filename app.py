import streamlit as st
import re
import numpy as np
import pdfplumber
import docx
from textblob import TextBlob
import plotly.graph_objects as go
from fpdf import FPDF
import heapq

# ---------- AUTH ----------
from auth import *

init_db()


# ---------------- CSS LOAD ----------------

def load_css():

    with open("styles/style.css") as f:

        st.markdown(

        f"<style>{f.read()}</style>",

        unsafe_allow_html=True

        )


# ---------------- PAGE CONFIG ----------------

st.set_page_config(

page_title="PaperIQ",

layout="wide"

)

load_css()


# ---------------- LOGIN SYSTEM ----------------

if "logged_in" not in st.session_state:

    st.session_state.logged_in=False


if not st.session_state.logged_in:

    st.markdown("## 🔐 Welcome to PaperIQ")

    choice = st.selectbox(

    "Choose Option",

    ["Login","Register"]

    )


    username = st.text_input("👤 Username")

    password = st.text_input(

    "🔑 Password",

    type="password"

    )


    if choice=="Register":

        if st.button("Register"):

            if register_user(username,password):

                st.success("Registered Successfully")

            else:

                st.error("Username Exists")


    if choice=="Login":

        if st.button("Login"):

            if login_user(username,password):

                st.session_state.logged_in=True

                st.session_state.username=username

                st.success("Login Success")

                st.rerun()

            else:

                st.error("Invalid Credentials")

    st.stop()



# ---------------- TEXT EXTRACTION ----------------

def extract_text_from_pdf(file):

    text=""

    with pdfplumber.open(file) as pdf:

        for page in pdf.pages:

            t = page.extract_text()

            if t:

                text+=t+"\n"

    return text


def extract_text_from_docx(file):

    doc=docx.Document(file)

    return "\n".join(

    [para.text for para in doc.paragraphs]

    )


def clean_text(text):

    return re.sub(r"\n+","\n",text).strip()



# ---------------- SECTION EXTRACTION ----------------

def extract_sections(text):

    lines=text.split("\n")

    sections={}

    current="Preamble"

    content=[]

    headers=[

    "ABSTRACT","INTRODUCTION","LITERATURE REVIEW",

    "RELATED WORK","BACKGROUND","METHODOLOGY",

    "EXPERIMENTAL SETUP","RESULTS",

    "DISCUSSION","FUTURE WORK",

    "LIMITATIONS","CONCLUSION","REFERENCES"

    ]


    for line in lines:

        line=line.strip()

        if not line:

            continue


        is_header=False

        if re.match(r"^\d+(\.\d+)*\s+[A-Za-z]",line):

            is_header=True


        elif line.upper() in headers:

            is_header=True


        if is_header:

            if content:

                sections[current]=" ".join(content)

            current=line

            content=[]

        else:

            content.append(line)


    if content:

        sections[current]=" ".join(content)


    return sections



# ---------------- SUMMARIZER ----------------

def summarize_text(text,n=3):

    blob=TextBlob(text)

    sentences=blob.sentences


    if len(sentences)<=n:

        return text


    freq={}

    for word in blob.words:

        w=word.lower()

        if w.isalpha():

            freq[w]=freq.get(w,0)+1


    maxf=max(freq.values()) if freq else 1


    for w in freq:

        freq[w]/=maxf


    scores={}

    for sent in sentences:

        for w in sent.words:

            w=w.lower()

            if w in freq:

                scores[sent]=scores.get(sent,0)+freq[w]


    best=heapq.nlargest(

    n,

    scores,

    key=scores.get

    )


    return " ".join([str(s) for s in best])



# ---------------- READABILITY ----------------

def calculate_readability(text):

    sent=text.count(".")+text.count("?")

    words=len(text.split())

    syll=int(words*1.5)

    if sent==0 or words==0:

        return 0

    score=206.8-1.015*(words/sent)-84.6*(syll/words)

    return max(0,min(100,score))



# ---------------- ANALYSIS ENGINE ----------------

def analyze_full_document(text):

    blob=TextBlob(text)

    sentences=blob.sentences

    words=blob.words

    if len(sentences)==0:

        return None


    wc=len(words)

    sc=len(sentences)


    avg_sent=np.mean(

    [len(s.words) for s in sentences]

    )

    avg_word=np.mean(

    [len(w) for w in words]

    )


    sentiment=blob.sentiment.polarity


    language=min(

    100,

    avg_sent*1.5+avg_word*5+50+sentiment*20

    )


    transitions=["however","therefore","thus"]

    trans=sum(text.lower().count(t) for t in transitions)

    coherence=min(100,40+trans*5+sc*0.1)


    reasoning_keywords=["because","evidence","due to"]

    rc=sum(text.lower().count(k) for k in reasoning_keywords)

    reasoning=min(100,30+rc*6)


    complex_words=[w for w in words if len(w)>6]

    lexical=min(

    100,

    (len(complex_words)/wc)*300

    ) if wc else 0


    readability=calculate_readability(text)


    final=(

    language*.3+

    coherence*.2+

    reasoning*.2+

    lexical*.15+

    readability*.15

    )


    sections_data=extract_sections(text)

    summaries={

    k:summarize_text(v)

    for k,v in sections_data.items()

    }


    issues=[

    s.raw for s in sentences

    if len(s.words)>30

    ]


    stats={

    "word_count":wc,

    "sentence_count":sc,

    "avg_sentence_len":round(avg_sent,2),

    "avg_word_len":round(avg_word,2)

    }


    return{

    "scores":{

    "Language":round(language,2),

    "Coherence":round(coherence,2),

    "Reasoning":round(reasoning,2),

    "Sophistication":round(lexical,2),

    "Readability":round(readability,2),

    "Composite":round(final,2)

    },

    "sections":summaries,

    "issues":issues,

    "stats":stats,

    "sentiment":round(sentiment,2),

    "blob":blob

    }



# ---------------- PDF REPORT ----------------

def create_pdf_report(filename,data):

    pdf=FPDF()

    pdf.add_page()

    pdf.set_font("Arial",'B',14)

    pdf.cell(

    200,

    10,

    f"PaperIQ Report : {filename}",

    ln=1,

    align="C"

    )


    pdf.ln(5)

    pdf.set_font("Arial",size=12)


    for k,v in data["scores"].items():

        pdf.cell(

        200,

        8,

        f"{k} : {v}",

        ln=1

        )


    pdf.ln(5)

    pdf.cell(

    200,

    8,

    "Section Summaries",

    ln=1

    )


    for title,summary in data["sections"].items():

        t=title.encode(

        "latin-1","replace"

        ).decode("latin-1")

        s=summary.encode(

        "latin-1","replace"

        ).decode("latin-1")

        pdf.multi_cell(

        0,

        8,

        f"[{t}]\n{s}\n"

        )


    return pdf.output(

    dest="S"

    ).encode("latin-1")



# ---------------- UI ----------------

st.title("📄 PaperIQ")

st.caption(

"Elevate Academic Writing with AI Insights"

)



uploaded_file=st.file_uploader(

"Upload Research Paper",

type=["pdf","docx","txt"]

)



if uploaded_file and st.button("Analyze Document"):

    with st.spinner("Analyzing..."):

        if uploaded_file.name.endswith(".pdf"):

            text=extract_text_from_pdf(uploaded_file)

        elif uploaded_file.name.endswith(".docx"):

            text=extract_text_from_docx(uploaded_file)

        else:

            text=uploaded_file.getvalue().decode("utf-8")


        cleaned=clean_text(text)

        results=analyze_full_document(cleaned)


        if results:

            st.session_state.results=results

            st.session_state.filename=uploaded_file.name


            save_history(

            st.session_state.username,

            uploaded_file.name,

            results["scores"]["Composite"]

            )


if "results" in st.session_state:

    res=st.session_state.results

    scores=res["scores"]


    st.subheader("📊 Analysis")


    c1,c2,c3,c4=st.columns(4)

    c1.metric("Composite",scores["Composite"])

    c2.metric("Language",scores["Language"])

    c3.metric("Coherence",scores["Coherence"])

    c4.metric("Reasoning",scores["Reasoning"])


    pdf=create_pdf_report(

    st.session_state.filename,

    res

    )


    st.download_button(

    "Download Report",

    pdf,

    "PaperIQ_Report.pdf"

    )


# -------- HISTORY --------

st.sidebar.markdown("---")

if st.sidebar.button("View My History"):

    history=get_history(

    st.session_state.username

    )

    st.subheader("My Activity History")

    for f,s in history:

        st.write(f"{f} — Score : {s}")