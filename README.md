# Voice Writer

![Voice Writer Logo](https://img.shields.io/badge/Voice-Writer-blue?style=for-the-badge&logo=microphone&logoColor=white)

A Streamlit application that converts speech to text using the Whisper-small model from Hugging Face. This application allows users to record audio or upload audio files, transcribe them to text, edit the transcription if needed, and save the results to a file. It now features real-time transcription that captures your voice and transcribes it as you speak!

## Features

- 🎤 Record audio directly from your microphone
- 🔴 **NEW!** Real-time speech-to-text transcription as you speak
- 📁 Upload audio files (WAV, MP3, M4A)
- 🔄 Transcribe speech to text using Whisper-small model
- ✏️ Edit transcriptions as needed
- 💾 Save transcriptions to text files
- 📋 Load and manage saved transcriptions
- 📊 Comprehensive error logging and handling

## Requirements

- Python 3.8 or higher
- Dependencies listed in `requirements.txt`
- Microphone (for real-time transcription)

## Installation

1. Clone this repository or download the source code

2. Create a virtual environment (recommended)
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. Install the required dependencies
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Start the Streamlit application
   ```bash
   streamlit run app.py
   ```

2. The application will open in your default web browser

3. For real-time transcription:
   - Click "Start Recording" to begin capturing and transcribing your speech in real-time
   - Speak clearly into your microphone
   - Click "Stop Recording" when finished
   - The transcription will appear in the text area

4. Alternatively, record audio or upload an audio file and click the "Transcribe" button

5. Edit the transcription if needed

6. Save the transcription with an optional custom filename

7. Access your saved transcriptions from the sidebar

## Project Structure

```
voice_writer/
├── app.py                 # Main Streamlit application
├── transcriber.py         # Whisper model integration
├── file_handler.py        # File operations for saving/loading transcriptions
├── requirements.txt       # Project dependencies
├── README.md              # Project documentation
└── transcriptions/        # Directory for saved transcriptions (created automatically)
```

## How It Works

1. **Real-time Transcription**: The application can capture your voice in real-time and transcribe it as you speak. It processes audio in chunks with silence detection to provide a smooth transcription experience.

2. **Recording/Uploading**: The application also allows you to record audio directly from your microphone or upload an audio file.

3. **Transcription**: When you click the "Transcribe" button, the application uses the Whisper-small model from Hugging Face to convert the speech in your audio to text.

3. **Editing**: You can edit the transcription in the text area if needed.

4. **Saving**: You can save the transcription to a text file with an optional custom filename. If no filename is provided, a timestamp-based filename will be generated.

5. **Loading**: You can load saved transcriptions from the sidebar.

## Troubleshooting

- **Model Loading Issues**: If you encounter issues loading the Whisper model, ensure you have a stable internet connection for the initial download.

- **Audio Recording Issues**: If you're having trouble with audio recording, check your browser permissions and ensure your microphone is properly connected.

- **Memory Issues**: The Whisper model requires significant memory. If you encounter memory issues, try using a smaller audio file or recording shorter clips.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- [Streamlit](https://streamlit.io/) for the web application framework
- [Hugging Face Transformers](https://huggingface.co/transformers/) for the Whisper model
- [OpenAI Whisper](https://github.com/openai/whisper) for the original speech recognition model