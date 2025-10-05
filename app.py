import streamlit as st
import tempfile
import os
import time
import threading
import soundfile as sf
from datetime import datetime
from transcriber import get_transcriber
from file_handler import get_file_handler
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("voice_writer.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Set page configuration
st.set_page_config(
    page_title="Voice Writer",
    page_icon="🎤",
    layout="wide"
)

# Initialize session state variables
if 'transcription' not in st.session_state:
    st.session_state.transcription = ""
if 'saved_files' not in st.session_state:
    st.session_state.saved_files = []
if 'is_recording' not in st.session_state:
    st.session_state.is_recording = False
if 'temp_audio_file' not in st.session_state:
    st.session_state.temp_audio_file = None
if 'recording_thread' not in st.session_state:
    st.session_state.recording_thread = None
if 'stop_recording' not in st.session_state:
    st.session_state.stop_recording = threading.Event()

# Function to load the Whisper model
@st.cache_resource
def load_whisper_model():
    transcriber = get_transcriber("openai/whisper-small")
    success = transcriber.load_model()
    if not success:
        st.error("Failed to load the Whisper model")
        return None
    return transcriber

# Function to transcribe audio
def transcribe_audio(audio_file):
    try:
        # Load the model
        transcriber = load_whisper_model()
        if transcriber is None:
            logger.error("Failed to load Whisper model")
            return ""
        
        # Transcribe the audio
        logger.info(f"Transcribing audio file: {audio_file}")
        transcription = transcriber.transcribe(audio_file)
        logger.info("Transcription completed successfully")
        return transcription
    except Exception as e:
        logger.error(f"Error during transcription: {e}")
        st.error(f"Error during transcription: {e}")
        return ""

# Function to handle continuous recording and transcription
def continuous_recording():
    try:
        import pyaudio
        import wave
        import numpy as np
        from pydub import AudioSegment
        
        logger.info("Starting continuous recording")
        
        # Audio parameters
        FORMAT = pyaudio.paInt16
        CHANNELS = 1
        RATE = 16000
        CHUNK = 1024 * 4  # Buffer size
        SILENCE_THRESHOLD = 500  # Silence threshold
        SILENCE_DURATION = 1.5  # Seconds of silence to trigger processing
        
        # Initialize PyAudio
        audio = pyaudio.PyAudio()
        
        # Open stream
        stream = audio.open(
            format=FORMAT,
            channels=CHANNELS,
            rate=RATE,
            input=True,
            frames_per_buffer=CHUNK
        )
        
        frames = []
        silent_chunks = 0
        required_silent_chunks = int(SILENCE_DURATION * RATE / CHUNK)
        
        # Create a temporary file for the audio
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        st.session_state.temp_audio_file = temp_file.name
        temp_file.close()
        
        logger.info(f"Temporary audio file created: {st.session_state.temp_audio_file}")
        
        # Record until stopped
        while not st.session_state.stop_recording.is_set():
            data = stream.read(CHUNK, exception_on_overflow=False)
            frames.append(data)
            
            # Check for silence to trigger processing
            audio_data = np.frombuffer(data, dtype=np.int16)
            if np.abs(audio_data).mean() < SILENCE_THRESHOLD:
                silent_chunks += 1
            else:
                silent_chunks = 0
            
            # If we have enough silence, process the audio
            if silent_chunks >= required_silent_chunks and len(frames) > required_silent_chunks:
                # Save the audio to the temporary file
                with wave.open(st.session_state.temp_audio_file, 'wb') as wf:
                    wf.setnchannels(CHANNELS)
                    wf.setsampwidth(audio.get_sample_size(FORMAT))
                    wf.setframerate(RATE)
                    wf.writeframes(b''.join(frames[:-required_silent_chunks]))
                
                # Transcribe the audio
                transcription = transcribe_audio(st.session_state.temp_audio_file)
                if transcription:
                    # Update the transcription in the session state
                    if st.session_state.transcription:
                        st.session_state.transcription += " " + transcription
                    else:
                        st.session_state.transcription = transcription
                
                # Reset frames but keep the silence
                frames = frames[-required_silent_chunks:]
                silent_chunks = 0
        
        # Close and clean up
        stream.stop_stream()
        stream.close()
        audio.terminate()
        
        logger.info("Continuous recording stopped")
        
        # Save the final audio segment if there's anything left
        if frames:
            with wave.open(st.session_state.temp_audio_file, 'wb') as wf:
                wf.setnchannels(CHANNELS)
                wf.setsampwidth(audio.get_sample_size(FORMAT))
                wf.setframerate(RATE)
                wf.writeframes(b''.join(frames))
            
            # Transcribe the final segment
            transcription = transcribe_audio(st.session_state.temp_audio_file)
            if transcription:
                if st.session_state.transcription:
                    st.session_state.transcription += " " + transcription
                else:
                    st.session_state.transcription = transcription
    
    except Exception as e:
        logger.error(f"Error in continuous recording: {e}")
        st.error(f"Error in continuous recording: {e}")
    finally:
        # Clean up the temporary file
        if st.session_state.temp_audio_file and os.path.exists(st.session_state.temp_audio_file):
            try:
                os.unlink(st.session_state.temp_audio_file)
                st.session_state.temp_audio_file = None
            except Exception as e:
                logger.error(f"Error deleting temporary file: {e}")
        
        st.session_state.is_recording = False

# Function to start continuous recording
def start_continuous_recording():
    if st.session_state.is_recording:
        return
    
    st.session_state.stop_recording.clear()
    st.session_state.is_recording = True
    
    # Start recording in a separate thread
    st.session_state.recording_thread = threading.Thread(target=continuous_recording)
    st.session_state.recording_thread.daemon = True
    st.session_state.recording_thread.start()

# Function to stop continuous recording
def stop_continuous_recording():
    if not st.session_state.is_recording:
        return
    
    st.session_state.stop_recording.set()
    if st.session_state.recording_thread:
        st.session_state.recording_thread.join(timeout=2.0)
        st.session_state.recording_thread = None
    
    st.session_state.is_recording = False

# Get file handler for saving and loading transcriptions
@st.cache_resource
def get_file_manager():
    return get_file_handler("transcriptions")

# UI Layout
st.title("🎤 Voice Writer")
st.subheader("Convert your speech to text using AI")

# Sidebar for settings and saved files
with st.sidebar:
    st.header("Settings")
    st.write("Using Whisper-small model for speech recognition")
    
    st.header("Saved Transcriptions")
    file_handler = get_file_manager()
    saved_files = file_handler.list_transcriptions()
    
    if not saved_files:
        st.write("No saved transcriptions yet")
    else:
        for file_path in saved_files:
            filename = os.path.basename(file_path)
            if st.button(f"📄 {filename}"):
                text, message = file_handler.load_transcription(file_path)
                if text is not None:
                    st.session_state.transcription = text
                    st.success(f"Loaded: {filename}")
                else:
                    st.error(message)

# Main content area
col1, col2 = st.columns([1, 1])

with col1:
    st.header("Record or Upload Audio")
    
    # Audio upload option
    uploaded_file = st.file_uploader("Upload an audio file", type=["wav", "mp3", "m4a"])
    
    # Real-time recording section
    st.subheader("Real-time Speech Recognition")
    st.write("Click 'Start Recording' to begin real-time transcription while speaking.")
    
    col_rec1, col_rec2 = st.columns(2)
    
    with col_rec1:
        if st.button("Start Recording", key="start_rec", disabled=st.session_state.is_recording):
            start_continuous_recording()
            st.success("Recording started! Speak now...")
    
    with col_rec2:
        if st.button("Stop Recording", key="stop_rec", disabled=not st.session_state.is_recording):
            stop_continuous_recording()
            st.success("Recording stopped!")
    
    # Recording status indicator
    if st.session_state.is_recording:
        st.markdown("🔴 **Recording in progress...**")
    else:
        st.markdown("⚪ **Not recording**")
    
    # Divider
    st.markdown("---")
    
    # Traditional recording option
    st.subheader("Traditional Recording")
    try:
        audio_bytes = st.audio_recorder()
    except Exception as e:
        logger.error(f"Error with audio recorder: {e}")
        st.error("Audio recorder is not available. Please use the real-time recording feature instead or update Streamlit.")
        audio_bytes = None
    
    if st.button("Transcribe"):
        if uploaded_file is not None:
            # Handle uploaded audio file
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
                    tmp_file.write(uploaded_file.getvalue())
                    tmp_file_path = tmp_file.name
                
                with st.spinner("Transcribing uploaded audio..."):
                    transcription = transcribe_audio(tmp_file_path)
                    if transcription:
                        st.session_state.transcription = transcription
                        st.success("Transcription complete!")
                    else:
                        st.warning("No speech detected in the audio.")
                os.unlink(tmp_file_path)  # Clean up temp file
            except Exception as e:
                logger.error(f"Error processing uploaded file: {e}")
                st.error(f"Error processing uploaded file: {e}")
                
        elif audio_bytes:
            # Handle recorded audio
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
                    tmp_file.write(audio_bytes)
                    tmp_file_path = tmp_file.name
                
                with st.spinner("Transcribing recorded audio..."):
                    transcription = transcribe_audio(tmp_file_path)
                    if transcription:
                        st.session_state.transcription = transcription
                        st.success("Transcription complete!")
                    else:
                        st.warning("No speech detected in the audio.")
                os.unlink(tmp_file_path)  # Clean up temp file
            except Exception as e:
                logger.error(f"Error processing recorded audio: {e}")
                st.error(f"Error processing recorded audio: {e}")
        else:
            st.warning("Please upload or record audio first")

with col2:
    st.header("Transcription")
    
    # Text area for displaying and editing transcription
    transcription = st.text_area(
        "Edit transcription if needed", 
        value=st.session_state.transcription,
        height=300
    )
    
    # Update session state when text area changes
    if transcription != st.session_state.transcription:
        st.session_state.transcription = transcription
    
    # Save button
    col_save1, col_save2 = st.columns([1, 2])
    with col_save1:
        if st.button("Save Transcription"):
            if st.session_state.transcription.strip():
                file_handler = get_file_manager()
                custom_filename = st.session_state.get("custom_filename", "")
                file_path, message = file_handler.save_transcription(
                    st.session_state.transcription, 
                    custom_filename if custom_filename else None
                )
                if file_path:
                    st.success(message)
                else:
                    st.error(message)
            else:
                st.warning("Nothing to save")
    
    with col_save2:
        custom_filename = st.text_input("Custom filename (optional)", "")
        st.session_state.custom_filename = custom_filename

# Footer
st.markdown("---")
st.markdown(
    """<div style='text-align: center'>
    <p>Built with Streamlit and Hugging Face Transformers</p>
    </div>""", 
    unsafe_allow_html=True
)