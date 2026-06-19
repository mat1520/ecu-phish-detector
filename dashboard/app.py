import streamlit as st
from ecu_phish.model import predict

st.set_page_config(page_title="Ecuador Phish Detector", page_icon="🛡️")
st.title("🛡️ Ecuador Phish Detector")
st.markdown("Detecta URLs de phishing que suplantan bancos, gobierno y servicios ecuatorianos.")

url = st.text_input("URL a analizar", placeholder="https://...")

if url:
    result = predict(url)
    if result["phishing"]:
        st.error(f"🚨 **PHISHING** — {result['confidence']:.1%} de confianza")
    else:
        st.success(f"✅ **LEGÍTIMA** — {result['confidence']:.1%} de confianza")

    st.progress(result["confidence"])
    st.json(result["probabilities"])
