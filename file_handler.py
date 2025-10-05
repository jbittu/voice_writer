import os
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class FileHandler:
    """A class to handle file operations for saving and loading transcriptions."""
    
    def __init__(self, save_dir="transcriptions"):
        """Initialize the FileHandler with the specified save directory.
        
        Args:
            save_dir (str): The directory to save transcriptions to.
                Default is 'transcriptions'.
        """
        self.save_dir = save_dir
        self._ensure_save_dir_exists()
    
    def _ensure_save_dir_exists(self):
        """Ensure that the save directory exists, creating it if necessary."""
        try:
            os.makedirs(self.save_dir, exist_ok=True)
            logger.info(f"Save directory ensured: {self.save_dir}")
        except Exception as e:
            logger.error(f"Error creating save directory: {e}")
    
    def save_transcription(self, text, filename=None):
        """Save the transcription to a file.
        
        Args:
            text (str): The text to save.
            filename (str, optional): The filename to save to. If None, a timestamp-based
                filename will be generated.
                
        Returns:
            tuple: (file_path, message) where file_path is the path to the saved file
                (or None if saving failed), and message is a status message.
        """
        if not text.strip():
            logger.warning("No text to save")
            return None, "No text to save"
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"transcription_{timestamp}.txt"
        elif not filename.endswith(".txt"):
            filename += ".txt"
        
        file_path = os.path.join(self.save_dir, filename)
        
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(text)
            logger.info(f"Transcription saved to: {file_path}")
            return file_path, "Transcription saved successfully"
        except Exception as e:
            logger.error(f"Error saving file: {e}")
            return None, f"Error saving file: {e}"
    
    def load_transcription(self, file_path):
        """Load a transcription from a file.
        
        Args:
            file_path (str): The path to the file to load.
            
        Returns:
            tuple: (text, message) where text is the loaded text (or None if loading failed),
                and message is a status message.
        """
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return None, "File not found"
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()
            logger.info(f"Transcription loaded from: {file_path}")
            return text, "Transcription loaded successfully"
        except Exception as e:
            logger.error(f"Error loading file: {e}")
            return None, f"Error loading file: {e}"
    
    def list_transcriptions(self):
        """List all saved transcriptions.
        
        Returns:
            list: A list of file paths to saved transcriptions.
        """
        try:
            if not os.path.exists(self.save_dir):
                return []
            
            files = [os.path.join(self.save_dir, f) for f in os.listdir(self.save_dir) 
                    if f.endswith(".txt")]
            files.sort(key=os.path.getmtime, reverse=True)  # Sort by modification time, newest first
            return files
        except Exception as e:
            logger.error(f"Error listing transcriptions: {e}")
            return []

# Function to get a singleton instance of the file handler
_file_handler_instance = None

def get_file_handler(save_dir="transcriptions"):
    """Get a singleton instance of the FileHandler.
    
    Args:
        save_dir (str): The directory to save transcriptions to.
            Default is 'transcriptions'.
            
    Returns:
        FileHandler: A singleton instance of the FileHandler.
    """
    global _file_handler_instance
    if _file_handler_instance is None:
        _file_handler_instance = FileHandler(save_dir)
    return _file_handler_instance