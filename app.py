import streamlit as st
import os
import tempfile
from srs_generator import SRSGenerator
import json
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="SRS Generator",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .upload-section {
        background-color: #f0f2f6;
        padding: 2rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .result-section {
        background-color: #ffffff;
        padding: 2rem;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        margin: 1rem 0;
    }
    .stButton > button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        border-radius: 5px;
        font-size: 1.1rem;
    }
    .stButton > button:hover {
        background-color: #1565c0;
    }
    .api-key-input {
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 5px;
        padding: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown('<h1 class="main-header">📋 SRS Generator</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Convert video meetings into comprehensive Software Requirements Specifications</p>', unsafe_allow_html=True)
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Selection
        api_type = st.selectbox(
            "AI Service",
            ["OpenAI", "Gemini"],
            index=0,
            help="Choose which AI service to use for SRS generation"
        )
        
        # API Key input based on selection
        if api_type == "OpenAI":
            api_key = st.text_input(
                "OpenAI API Key",
                type="password",
                help="Enter your OpenAI API key for SRS generation",
                placeholder="sk-..."
            )
        else:  # Gemini
            api_key = st.text_input(
                "Gemini API Key",
                type="password",
                help="Enter your Gemini API key for SRS generation",
                placeholder="AIza..."
            )
        
        # Project name
        project_name = st.text_input(
            "Project Name",
            value="My Project",
            help="Name of the project for the SRS document"
        )
        
        # Whisper model selection
        whisper_model = st.selectbox(
            "Whisper Model",
            ["base", "small", "medium", "large"],
            index=0,
            help="Larger models are more accurate but slower"
        )
        
        st.markdown("---")
        st.markdown("### 📚 How it works:")
        st.markdown("1. **Upload** your video file")
        st.markdown("2. **Extract** audio from video")
        st.markdown("3. **Transcribe** using Whisper (multilingual)")
        st.markdown(f"4. **Generate** SRS using {api_type}")
        st.markdown("5. **Download** your SRS document")
        
        st.markdown("---")
        st.markdown("### 🔑 Setup:")
        if api_type == "OpenAI":
            st.markdown("• Get your API key from [OpenAI](https://platform.openai.com/api-keys)")
            st.markdown("• Uses GPT-4 for high-quality SRS generation")
        else:
            st.markdown("• Get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey)")
            st.markdown("• Uses Gemini 2.0 Flash for SRS generation")
        st.markdown("• Whisper handles multilingual transcription")
        
        st.markdown("---")
        st.markdown("### 💡 Tips:")
        st.markdown("• Clear audio = better transcription")
        st.markdown("• Longer videos = more detailed SRS")
        st.markdown("• Technical discussions work best")
        
    # Main content area
    st.markdown('<div class="upload-section">', unsafe_allow_html=True)
    st.header("📁 Upload Video File")
    
    # File uploader
    uploaded_file = st.file_uploader(
        "Choose a video file",
        type=['mp4', 'avi', 'mov', 'mkv', 'wmv', 'flv', 'webm'],
        help="Supported formats: MP4, AVI, MOV, MKV, WMV, FLV, WEBM"
    )
    
    if uploaded_file is not None:
        # Display file info
        file_size = uploaded_file.size / (1024 * 1024)  # Convert to MB
        st.info(f"📁 File: {uploaded_file.name} ({file_size:.2f} MB)")
        
        # Process button
        if st.button("🚀 Generate SRS Document", type="primary"):
            if not api_key:
                st.error(f"❌ Please enter your {api_type} API key in the sidebar")
            else:
                # Initialize session state
                if 'processing_status' not in st.session_state:
                    st.session_state.processing_status = ""
                if 'transcript' not in st.session_state:
                    st.session_state.transcript = None
                if 'srs_document' not in st.session_state:
                    st.session_state.srs_document = None
                
                # Process the file
                process_file(uploaded_file, api_type.lower(), api_key, project_name, whisper_model)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Display processing status
    if 'processing_status' in st.session_state and st.session_state.processing_status:
        st.info(f"Status: {st.session_state.processing_status}")
    
    # Display results if available
    if 'srs_document' in st.session_state and st.session_state.srs_document:
        st.markdown('<div class="result-section">', unsafe_allow_html=True)
        st.header("📋 Generated SRS Document")
        
        # Success message
        st.success("✅ SRS Generated")
        
        # Download button
        srs_content = st.session_state.srs_document
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"SRS_{project_name}_{timestamp}.md"
        
        st.download_button(
            label="📥 Download SRS",
            data=srs_content,
            file_name=filename,
            mime="text/markdown"
        )
        
        st.markdown('</div>', unsafe_allow_html=True)

def process_file(uploaded_file, api_type, api_key, project_name, whisper_model):
    """Process the uploaded file and generate SRS"""
    
    try:
        # Initialize progress
        st.session_state.processing_status = "🔄 Initializing..."
        
        # Save uploaded file to temporary location
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            temp_file_path = tmp_file.name
        
        # Initialize SRS Generator
        st.session_state.processing_status = "🔄 Loading models..."
        generator = SRSGenerator(api_type=api_type, api_key=api_key, whisper_model_size=whisper_model)
        
        # Process the file
        st.session_state.processing_status = "🔄 Processing video/audio..."
        result = generator.process_video_to_srs(temp_file_path, project_name)
        
        # Store results in session state
        st.session_state.transcript = result["transcript"]
        st.session_state.srs_document = result["srs_document"]
        st.session_state.processing_status = "✅ Complete!"
        
        # Clean up temporary file
        try:
            os.unlink(temp_file_path)
        except:
            pass
        
        # Display results
        display_results(result)
        
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        st.session_state.processing_status = "❌ Failed"

def display_results(result):
    """Display the processing results"""
    
    st.markdown('<div class="result-section">', unsafe_allow_html=True)
    st.header("📋 Results")
    
    # Create tabs for different views
    tab1, tab2, tab3 = st.tabs(["📄 SRS Document", "🎤 Transcript", "📊 Details"])
    
    with tab1:
        st.subheader("Generated SRS Document")
        st.markdown(result["srs_document"])
    
    with tab2:
        st.subheader("Transcription")
        st.text_area(
            "Transcript Text",
            value=result["transcript"]["text"],
            height=300,
            disabled=True
        )
        
        # Language info
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Detected Language", result["transcript"]["language"])
        with col2:
            st.metric("Language Probability", f"{result['transcript'].get('language_probability', 0):.2%}")
    
    with tab3:
        st.subheader("Processing Details")
        st.json({
            "Project Name": result["project_name"],
            "Video Path": result["video_path"],
            "API Used": result.get("api_used", "Unknown"),
            "Transcript Language": result["transcript"]["language"],
            "Transcript Length": len(result["transcript"]["text"]),
            "Number of Segments": len(result["transcript"]["segments"]),
            "SRS Document Length": len(result["srs_document"])
        })
    
    st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()

