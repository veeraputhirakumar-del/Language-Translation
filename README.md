# Tamil-English Translator

A full-stack web application for translating text and speech between Tamil and English languages using Google Cloud APIs.

## Features

- **Text Translation**: Translate text between Tamil and English
- **Speech-to-Text**: Convert spoken Tamil/English to text
- **Speech Translation**: Direct speech-to-translation functionality
- **Text-to-Speech**: Convert translated text back to speech
- **Real-time Audio Recording**: High-quality audio capture with noise reduction
- **Responsive UI**: Modern, user-friendly interface built with React

## Tech Stack

### Backend
- **Flask**: Python web framework
- **Google Cloud APIs**:
  - Translation API
  - Speech-to-Text API
  - Text-to-Speech API
- **Flask-CORS**: Cross-origin resource sharing

### Frontend
- **React**: JavaScript library for building user interfaces
- **Tailwind CSS**: Utility-first CSS framework
- **Web Audio API**: For audio recording and processing
- **Axios**: HTTP client for API requests

## Prerequisites

- Python 3.8+
- Node.js 14+
- Google Cloud Platform account
- Google Cloud credentials file

## Installation

### 1. Clone the repository
```bash
git clone https://github.com/Manoj20705/Language-Translation.git
cd Language-Translation
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up Google Cloud credentials
# Copy your google-vision-key.json to the backend directory
# Or set GOOGLE_APPLICATION_CREDENTIALS environment variable
```

### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install
```

## Configuration

### Google Cloud Setup
1. Create a Google Cloud Project
2. Enable the following APIs:
   - Cloud Translation API
   - Speech-to-Text API
   - Text-to-Speech API
3. Create a service account and download the JSON key file
4. Place the key file in the `backend` directory as `google-vision-key.json`

### Environment Variables
Create a `.env` file in the backend directory:
```env
GOOGLE_APPLICATION_CREDENTIALS=./google-vision-key.json
FLASK_ENV=development
FLASK_DEBUG=1
```

## Running the Application

### 1. Start the Backend
```bash
cd backend
python app.py
# or
python run.py
```
The backend will run on `http://localhost:5001`

### 2. Start the Frontend
```bash
cd frontend
npm start
```
The frontend will run on `http://localhost:3000`

## API Endpoints

### Text Translation
- `POST /api/translate-text`
  - Body: `{"text": "Hello", "target_language": "ta"}`

### Speech Translation
- `POST /api/translate-speech`
  - Form data: `audio` file + `target_language`

### Text-to-Speech
- `POST /api/tts`
  - Body: `{"text": "வணக்கம்", "language": "ta"}`

### Health Check
- `GET /api/health`

### Supported Languages
- `GET /api/supported-languages`

## Usage

1. **Text Translation**:
   - Enter text in the input field
   - Select target language (Tamil or English)
   - Click "Translate" button

2. **Speech Translation**:
   - Click the microphone button
   - Speak clearly for 2-3 seconds
   - Release to stop recording
   - The system will transcribe and translate your speech

3. **Audio Playback**:
   - Use the speaker button to hear the translated text

## Audio Recording Tips

For better speech recognition:
- Speak clearly and at normal volume
- Record in a quiet environment
- Speak complete sentences (2-3 seconds minimum)
- Avoid background music or noise
- Keep microphone close to your mouth

## Project Structure

```
t2e/
├── backend/                 # Flask backend
│   ├── app.py              # Main Flask application
│   ├── config.py           # Configuration settings
│   ├── requirements.txt    # Python dependencies
│   └── google-vision-key.json  # Google Cloud credentials
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── context/        # React context
│   │   └── App.js          # Main App component
│   ├── package.json        # Node.js dependencies
│   └── public/             # Static files
├── .gitignore              # Git ignore rules
└── README.md               # Project documentation
```

## Testing

### Backend Tests
```bash
cd backend
python test_speech_recognition.py
python test_simple_speech.py
python test_audio_detection.py
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Troubleshooting

### Common Issues

1. **Speech Recognition Not Working**:
   - Check microphone permissions
   - Ensure Google Cloud credentials are valid
   - Verify audio recording quality

2. **Translation Errors**:
   - Check Google Cloud API quotas
   - Verify internet connection
   - Check API key permissions

3. **Audio Recording Issues**:
   - Allow microphone access in browser
   - Check browser compatibility
   - Ensure HTTPS (required for microphone access)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review Google Cloud API documentation

## Acknowledgments

- Google Cloud Platform for translation and speech APIs
- React and Flask communities
- Contributors and testers

---

**Note**: This project requires Google Cloud Platform credentials to function. Make sure to set up your credentials before running the application.
