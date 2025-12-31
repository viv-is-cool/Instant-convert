import streamlit as st
import subprocess
import tempfile
import os

# Simple, compact Streamlit app for browser-friendly audio conversion
st.set_page_config(page_icon="🎧", page_title="Instant Convert 🎶", layout="centered")



page_bg_img = "https://images.unsplash.com/photo-1533109721025-d1ae7ee7c1e1?q=80&w=3270&auto=format&fit=crop"

def set_background(page_bg_img):
    pag_img = f"""
    <style>
        .stApp {{
            background-image: url("{page_bg_img}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
    </style>
    """
    st.markdown(pag_img, unsafe_allow_html=True)

set_background(page_bg_img)


st.title("🎧 Instant Convert 🎶")
st.divider()

cols = st.columns([1, 1])

with cols[0]:
    st.subheader("Input Options")
    with st.expander("Input Options"):
        upload_file_type = st.selectbox("Input type", ["mp3", "wav", "ogg", "m4a", "aac"], index=0)
    

with cols[1]:
    st.subheader("Output Options")
    with st.expander("Output Options"):
        output_file_type = st.selectbox("Output type", ["mp3", "wav", "ogg", "m4a", "aac"], index=0)
        FN = st.text_input("Output file name (without extension)", value="Converted_Audio--IC")
    # Bitrate/quality selector (ignored for WAV/lossless)
        if output_file_type == "wav":
            bitrate = None
            st.caption("WAV is lossless; bitrate is not applied.")
        else:
            bitrate = st.select_slider("Bitrate (kbps)", ["64k", "96k", "128k", "160k", "192k", "256k", "320k"], value="320k")

uploaded_file = st.file_uploader("", type=[upload_file_type])

st.divider()

cols = st.columns([1, 1])

with cols[0]:
    convert = st.button("Convert your file!")

if convert:
        if uploaded_file is None:
            st.warning("Please upload a file before converting.")
        elif upload_file_type == output_file_type:
            st.warning("Choose different input and output types.")
        else:
        # minimal ffmpeg CLI conversion using temp files
            in_tmp = tempfile.NamedTemporaryFile(delete=False, suffix=f".{upload_file_type}")
        try:
            in_tmp.write(uploaded_file.getbuffer())
            in_tmp.flush()
            in_tmp.close()

            out_tmp = tempfile.NamedTemporaryFile(delete=False, suffix=f".{output_file_type}")
            out_tmp.close()

            # Build ffmpeg command; apply bitrate for lossy formats
            cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", in_tmp.name]
            if bitrate and output_file_type != "wav":
                cmd += ["-b:a", bitrate]
            cmd.append(out_tmp.name)
            with st.spinner("Converting..."):
                try:
                    subprocess.run(cmd, check=True, capture_output=True, text=True)
                except subprocess.CalledProcessError as e:
                    st.error("Conversion failed:\n" + (e.stderr or str(e)))
                else:
                    with open(out_tmp.name, "rb") as fh:
                        data = fh.read()
                        with cols[1]:
                            st.download_button("Download Converted Audio", data, file_name=f"{FN}.{output_file_type}", mime=f"audio/{output_file_type}")
                    st.success("Conversion finished!")
        finally:
            try:
                os.remove(in_tmp.name)
            except Exception:
                pass
            try:
                os.remove(out_tmp.name)
            except Exception:
                pass