import streamlit as st
from PyPDF2 import PdfReader
import google.generativeai as genai
import os
from dotenv import load_dotenv


load_dotenv()


st.set_page_config(page_title="AI Campus Concierge", page_icon="🎓", layout="wide")


if "context" not in st.session_state:
    st.session_state["context"] = ""
if "messages" not in st.session_state:
    st.session_state["messages"] = [{"role": "assistant", "content": "Hello! I am Sahayak. Ask me about exams, circulars, or rules."}]


with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/4712/4712009.png", width=50)
    st.title("Campus ERP")
    
    user_role = st.radio("Login As:", ["🎓 Student", "🛡️ Admin (ERP)"])
    st.divider()
    
    with st.expander("🔐 System Settings"):
        default_key = os.getenv("GOOGLE_API_KEY") if os.getenv("GOOGLE_API_KEY") else ""
        api_key = st.text_input("Gemini API Key", value=default_key, type="password")
        if api_key:
            st.success("System Online")


if user_role == "🛡️ Admin (ERP)":
    st.title("🛡️ Admin Dashboard")
    st.markdown("### Upload Official Circulars")
    
    uploaded_files = st.file_uploader("Upload PDF Notices", accept_multiple_files=True, type=['pdf'])
    
 
    if uploaded_files:
        raw_text = ""
        try:
            for pdf in uploaded_files:
                pdf.seek(0) 
                pdf_reader = PdfReader(pdf)
                for page in pdf_reader.pages:
                    text = page.extract_text()
                    if text:
                        raw_text += text
            

            if raw_text:
                st.session_state["context"] = raw_text
                st.success(f"✅ Auto-Synced! Read {len(raw_text)} characters.")
            else:
                st.warning("⚠️ File read, but no text found. Is this a scanned image?")
                
        except Exception as e:
            st.error(f"Error reading PDF: {e}")

    st.divider()
    if st.session_state["context"]:
        st.success("🟢 AI Knowledge Base: Active & Ready")
    else:
        st.warning("🔴 AI Knowledge Base: Empty")


elif user_role == "🎓 Student":
    st.title("🤖 Sahayak (Student Support)")
    
    for msg in st.session_state.messages:
        st.chat_message(msg["role"]).write(msg["content"])


    def get_response(question, context, key):
        try:
            genai.configure(api_key=key)
            

            available_models = []
            for m in genai.list_models():
                if 'generateContent' in m.supported_generation_methods:
                    available_models.append(m.name)
            

            preferred_models = ["models/gemini-1.5-flash", "models/gemini-pro", "models/gemini-1.0-pro"]
            selected_model = None
            for p in preferred_models:
                if p in available_models:
                    selected_model = p
                    break
            
            if not selected_model:
    
                for m in available_models:
                    if "gemini" in m:
                        selected_model = m
                        break
            
            model = genai.GenerativeModel(selected_model)
            prompt = f"""
            Act as 'Sahayak', a university assistant.
            CONTEXT: {context}
            QUESTION: {question}
            """
            response = model.generate_content(prompt)
            return response.text

        except Exception as e:
            return f"⚠️ Error: {str(e)}"

    if prompt := st.chat_input("Type your question..."):
        if not st.session_state["context"]:
            st.error("⚠️ No notices uploaded by Admin yet.")
        elif not api_key:
            st.error("⚠️ Check API Key.")
        else:
            st.session_state.messages.append({"role": "user", "content": prompt})
            st.chat_message("user").write(prompt)
            
            with st.spinner("Thinking..."):
                answer = get_response(prompt, st.session_state["context"], api_key)
                st.session_state.messages.append({"role": "assistant", "content": answer})
                st.chat_message("assistant").write(answer)