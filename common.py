import json
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
TRACKS = {"H1": "Hướng 1 · ItemCF", "H2": "Hướng 2 · KG", "H3": "Hướng 3 · GNN"}
SECTIONS = ("Khám phá", "Kết quả", "Phương pháp")


@st.cache_data(show_spinner=False)
def sheet(name):
    return pd.read_csv(DATA / name, encoding="utf-8-sig", keep_default_na=False)


@st.cache_data(show_spinner=False)
def config(name):
    return json.loads((DATA/name).read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def product_names():
    df = sheet("h1/names_vi.csv")
    return dict(zip(df.asin.astype(str), df.title_vi))


def proto_sources(track):
    return sheet("h2/Direction2_KG_Predictions.csv" if track == "H2" else "h3/Direction3_GNN_Predictions.csv")


def download(label, records, name):
    body = pd.DataFrame(records).to_csv(index=False).encode("utf-8-sig")
    st.download_button(label, body, file_name=name, mime="text/csv", on_click="ignore")
