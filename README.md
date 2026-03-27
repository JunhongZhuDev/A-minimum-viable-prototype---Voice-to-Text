# A Minimum Viable Prototype - Voice-to-Text

This project is a **Whisper-based multi-language audio transcription prototype**, capable of automatically transcribing German and English audio files, including long recordings with opening music or noise. It splits audio into manageable segments and outputs clean, readable text files.

---

## Features

- **Multi-language support**: Automatically detects German and English without manual language setting.
- **Automatic segmentation**: Long audio is split into smaller chunks (default 30 seconds) for more reliable transcription.
- **Noise/music handling**: Opening music or background noise doesn’t affect transcription accuracy.
- **High-precision model**: Uses OpenAI Whisper `large-v2` model for high accuracy.
- **Clean output**: Each segment is saved as a separate `.txt` file.
- **Temporary file management**: Segment audio files are automatically deleted after transcription.

---

## Requirements

1. **Python 3.9+**
2. **Whisper**
   ```bash
   pip install git+https://github.com/openai/whisper.git
