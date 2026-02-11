import streamlit as st
import time
import pandas as pd
import os
from textblob import TextBlob
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
import matplotlib.pyplot as plt
from openai import OpenAI
from pypdf import PdfReader
import cv2
import av
import numpy as np
from streamlit_webrtc import webrtc_streamer, VideoProcessorBase

# ---------------- OPENAI ----------------
client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

st.set_page_config(page_title="InterviewAI Ultimate", layout="wide")
st.title("🚀 InterviewAI Ultimate - AI Interview Coach")

# ================= BODY LANGUAGE PROCESSOR =================
class BodyLanguageProcessor(VideoProcessorBase):
    def __init__(self):
        self.face_frames = 0
        self.eye_frames = 0
        self.total_frames = 0

        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye.xml'
        )

    def recv(self, frame):
        img = frame.to_ndarray(format="bgr24")
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        self.total_frames += 1

        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)

        if len(faces) > 0:
            self.face_frames += 1

        for (x, y, w, h) in faces:
            cv2.rectangle(img, (x, y), (x+w, y+h), (0,255,0), 2)
            roi_gray = gray[y:y+h, x:x+w]
            eyes = self.eye_cascade.detectMultiScale(roi_gray)
            if len(eyes) >= 2:
                self.eye_frames += 1

        return av.VideoFrame.from_ndarray(img, format="bgr24")

# ================= RESUME UPLOAD =================
st.subheader("📄 Upload Resume")
uploaded_resume = st.file_uploader("Upload Resume (PDF)", type=["pdf"])

resume_text = ""

if uploaded_resume:
    reader = PdfReader(uploaded_resume)
    for page in reader.pages:
        resume_text += page.extract_text()
    st.success("Resume uploaded successfully!")

# ================= WEBCAM SECTION =================
st.subheader("🎥 Live Body Language Analysis")

webrtc_ctx = webrtc_streamer(
    key="body-language",
    video_processor_factory=BodyLanguageProcessor,
    media_stream_constraints={"video": True, "audio": False},
)

face_score = 0
eye_score = 0
body_confidence = 0

if webrtc_ctx.video_processor:
    processor = webrtc_ctx.video_processor

    if processor.total_frames > 0:
        face_score = (processor.face_frames / processor.total_frames) * 100
        eye_score = (processor.eye_frames / processor.total_frames) * 100
        body_confidence = face_score * 0.6 + eye_score * 0.4

        st.metric("Body Confidence Score", round(body_confidence, 2))
        st.progress(int(body_confidence))

# ================= VOICE TRANSCRIPTION =================
st.subheader("🎙 Upload Audio Answer")

audio_file = st.file_uploader("Upload Audio (WAV/MP3)", type=["wav", "mp3"])
transcribed_text = ""

if audio_file:
    with st.spinner("Transcribing audio..."):
        transcript = client.audio.transcriptions.create(
            model="gpt-4o-mini-transcribe",
            file=audio_file
        )
        transcribed_text = transcript.text
        st.success("Transcription complete!")
        st.write(transcribed_text)

# ================= ANALYSIS =================
st.subheader("📊 Analyze Interview")

if st.button("Analyze Interview Performance"):

    if transcribed_text == "":
        st.warning("Please upload and transcribe audio first.")
        st.stop()

    sentiment = TextBlob(transcribed_text).sentiment.polarity
    word_count = len(transcribed_text.split())

    confidence_score = (
        40 +
        (sentiment * 30) +
        (word_count * 0.3) +
        (body_confidence * 0.3)
    )

    confidence_score = max(0, min(100, confidence_score))

    st.subheader("📈 Overall Performance")
    st.metric("Confidence Score", round(confidence_score, 2))
    st.progress(int(confidence_score))

    # ================= AI FEEDBACK =================
    with st.spinner("Generating AI feedback..."):

        prompt = f"""
        You are a professional HR interviewer.

        Resume:
        {resume_text}

        Candidate Answer:
        {transcribed_text}

        Body Language Score: {body_confidence}

        Provide:
        1. Overall evaluation
        2. Strengths
        3. Weaknesses
        4. Suggestions for improvement
        5. Score out of 10
        """

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a professional HR interviewer."},
                {"role": "user", "content": prompt}
            ]
        )

        feedback = response.choices[0].message.content

    st.subheader("🤖 AI Feedback")
    st.write(feedback)

    # ================= SAVE HISTORY =================
    data = {"Confidence Score": confidence_score}
    file = "history.csv"

    if os.path.exists(file):
        df = pd.read_csv(file)
        df = pd.concat([df, pd.DataFrame([data])], ignore_index=True)
    else:
        df = pd.DataFrame([data])

    df.to_csv(file, index=False)

    # ================= GRAPH =================
    st.subheader("📊 Performance Trend")
    fig, ax = plt.subplots()
    ax.plot(df["Confidence Score"])
    ax.set_xlabel("Attempt")
    ax.set_ylabel("Confidence Score")
    st.pyplot(fig)

    # ================= PDF REPORT =================
    pdf_path = "Interview_Report.pdf"
    doc = SimpleDocTemplate(pdf_path, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph("<b>Interview Performance Report</b>", styles["Title"]))
    elements.append(Spacer(1, 0.5 * inch))
    elements.append(Paragraph(f"Confidence Score: {round(confidence_score,2)}", styles["Normal"]))
    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph("AI Feedback:", styles["Heading2"]))
    elements.append(Spacer(1, 0.2 * inch))
    elements.append(Paragraph(feedback, styles["Normal"]))

    doc.build(elements)

    with open(pdf_path, "rb") as f:
        st.download_button("📥 Download Report", f, file_name="Interview_Report.pdf")