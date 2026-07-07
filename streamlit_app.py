from time import perf_counter

import requests
import streamlit as st

API_URL = "http://localhost:8000/predict"

st.set_page_config(page_title="Vietnamese Receipt Extraction", layout="wide")
st.title("Vietnamese Receipt Extraction")

api_url = st.text_input("API URL", API_URL)
uploaded_file = st.file_uploader("Upload receipt image", type=["jpg", "jpeg", "png"])

if uploaded_file:
    col_image, col_result = st.columns(2)
    with col_image:
        st.image(uploaded_file.getvalue(), caption=uploaded_file.name, use_container_width=True)

    if st.button("Extract", type="primary"):
        with st.spinner("Processing receipt..."):
            started_at = perf_counter()
            response = requests.post(
                api_url,
                files={"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)},
                timeout=60,
            )
            elapsed_ms = round((perf_counter() - started_at) * 1000)

        with col_result:
            if response.ok:
                payload = response.json()
                st.subheader("Raw OCR Text")
                st.text(payload.get("raw_text", ""))
                st.subheader("Extracted JSON")
                st.json(payload)
                st.metric("Processing time", f"{elapsed_ms} ms")
            else:
                st.error(f"Request failed: {response.status_code}")
                st.json(response.json())
