import torch
from transformers import pipeline
import os
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class WhisperTranscriber:
    """A class to handle speech-to-text transcription using the Whisper model."""
    
    def __init__(self, model_name="openai/whisper-small"):
        """Initialize the WhisperTranscriber with the specified model.
        
        Args:
            model_name (str): The name of the Whisper model to use.
                Default is 'openai/whisper-small'.
        """
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Initializing WhisperTranscriber with model: {model_name} on {self.device}")
        self.transcriber = None
    
    def load_model(self):
        """Load the Whisper model.
        
        Returns:
            bool: True if model loaded successfully, False otherwise.
        """
        try:
            logger.info(f"Loading model {self.model_name} on {self.device}")
            self.transcriber = pipeline(
                "automatic-speech-recognition",
                model=self.model_name,
                device=self.device
            )
            logger.info("Model loaded successfully")
            return True
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def transcribe(self, audio_file):
        """Transcribe the given audio file to text.
        
        Args:
            audio_file (str): Path to the audio file to transcribe.
            
        Returns:
            str: The transcribed text, or empty string if transcription failed.
        """
        if not os.path.exists(audio_file):
            logger.error(f"Audio file not found: {audio_file}")
            return ""
        
        if self.transcriber is None:
            success = self.load_model()
            if not success:
                return ""
        
        try:
            logger.info(f"Transcribing audio file: {audio_file}")
            result = self.transcriber(audio_file)
            transcription = result["text"]
            logger.info("Transcription completed successfully")
            return transcription
        except Exception as e:
            logger.error(f"Error during transcription: {e}")
            return ""

# Function to get a singleton instance of the transcriber
_transcriber_instance = None

def get_transcriber(model_name="openai/whisper-small"):
    """Get a singleton instance of the WhisperTranscriber.
    
    Args:
        model_name (str): The name of the Whisper model to use.
            Default is 'openai/whisper-small'.
            
    Returns:
        WhisperTranscriber: A singleton instance of the WhisperTranscriber.
    """
    global _transcriber_instance
    if _transcriber_instance is None:
        _transcriber_instance = WhisperTranscriber(model_name)
    return _transcriber_instance