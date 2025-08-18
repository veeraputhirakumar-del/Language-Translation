# Tamil ↔ English Translator Backend

A Flask-based backend API for the Tamil ↔ English Speech and Text Translator application. This backend provides endpoints for text translation, speech translation, and text-to-speech functionality using Google Cloud APIs.

## Features

- **Text Translation**: Translate text between Tamil and English
- **Speech Translation**: Convert speech to text and translate it
- **Text-to-Speech**: Generate audio from translated text
- **RESTful API**: Clean, documented API endpoints
- **CORS Support**: Cross-origin resource sharing enabled
- **Error Handling**: Comprehensive error handling and validation

## Prerequisites

- Python 3.8 or higher
- Google Cloud Platform account with the following APIs enabled:
  - Cloud Translation API
  - Cloud Speech-to-Text API
  - Cloud Text-to-Speech API
- Google Cloud Service Account with appropriate permissions

## Installation

1. **Clone the repository and navigate to the backend folder:**
   ```bash
   cd backend
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up Google Cloud credentials:**
   - Download your service account JSON file from Google Cloud Console
   - Copy `env.example` to `.env`
   - Update the `GOOGLE_APPLICATION_CREDENTIALS` path in `.env`
   
   ```bash
   cp env.example .env
   # Edit .env file with your credentials path
   ```

## Configuration

### Environment Variables

Create a `.env` file in the backend directory with the following variables:

```env
# Flask Configuration
SECRET_KEY=your-secret-key-here
FLASK_DEBUG=True

# Google Cloud Configuration
GOOGLE_APPLICATION_CREDENTIALS=path/to/your/service-account.json
```

### Google Cloud Setup

1. **Enable APIs:**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Enable the following APIs:
     - Cloud Translation API
     - Cloud Speech-to-Text API
     - Cloud Text-to-Speech API

2. **Create Service Account:**
   - Go to IAM & Admin > Service Accounts
   - Create a new service account
   - Assign the following roles:
     - Cloud Translation API User
     - Cloud Speech-to-Text API User
     - Cloud Text-to-Speech API User
   - Download the JSON key file

3. **Set Credentials:**
   - Set the `GOOGLE_APPLICATION_CREDENTIALS` environment variable to the path of your JSON key file

## Running the Application

1. **Start the Flask server:**
   ```bash
   python app.py
   ```

2. **The server will start on:**
   - URL: `http://localhost:5000`
   - API Base: `http://localhost:5000/api`

## API Endpoints

### Health Check
- **GET** `/api/health`
- Returns service status and version information

### Supported Languages
- **GET** `/api/supported-languages`
- Returns list of supported languages for translation

### Text Translation
- **POST** `/api/translate-text`
- **Request Body:**
  ```json
  {
    "text": "Hello, how are you?",
    "target_language": "ta"
  }
  ```
- **Response:**
  ```json
  {
    "success": true,
    "translated_text": "வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?",
    "source_language": "en",
    "target_language": "ta",
    "original_text": "Hello, how are you?"
  }
  ```

### Speech Translation
- **POST** `/api/translate-speech`
- **Form Data:**
  - `audio`: Audio file (WAV format recommended)
  - `target_language`: Target language code (`ta` or `en`)
- **Response:**
  ```json
  {
    "success": true,
    "transcribed_text": "Hello, how are you?",
    "translated_text": "வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?",
    "source_language": "en",
    "target_language": "ta"
  }
  ```

### Text-to-Speech
- **POST** `/api/tts`
- **Request Body:**
  ```json
  {
    "text": "வணக்கம், நீங்கள் எப்படி இருக்கிறீர்கள்?",
    "language": "ta"
  }
  ```
- **Response:** Audio file (MP3 format)

## Language Codes

- **Tamil**: `ta`
- **English**: `en`

## Error Handling

The API returns appropriate HTTP status codes and error messages:

- **400 Bad Request**: Missing or invalid parameters
- **500 Internal Server Error**: Server-side errors (Google Cloud API issues, etc.)

Error response format:
```json
{
  "error": "Error description"
}
```

## Development

### Running in Development Mode
```bash
export FLASK_DEBUG=True
python app.py
```

### Running with Custom Port
```bash
export FLASK_RUN_PORT=8000
python app.py
```

## Testing

Test the API endpoints using tools like:
- **cURL**
- **Postman**
- **Insomnia**
- **Frontend application**

### Example cURL Commands

**Health Check:**
```bash
curl http://localhost:5000/api/health
```

**Text Translation:**
```bash
curl -X POST http://localhost:5000/api/translate-text \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello", "target_language": "ta"}'
```

## Troubleshooting

### Common Issues

1. **Google Cloud Credentials Error:**
   - Ensure `GOOGLE_APPLICATION_CREDENTIALS` is set correctly
   - Verify the service account has the required permissions
   - Check that the APIs are enabled in your Google Cloud project

2. **Audio Format Issues:**
   - Speech translation works best with WAV files
   - Ensure audio is recorded at 16kHz sample rate
   - Use LINEAR16 encoding for best results

3. **CORS Issues:**
   - CORS is enabled by default
   - If you encounter CORS issues, check the frontend proxy configuration

### Logs

Check the console output for detailed error messages and debugging information.

## Production Deployment

For production deployment:

1. **Set production environment variables:**
   ```env
   FLASK_DEBUG=False
   SECRET_KEY=your-production-secret-key
   ```

2. **Use a production WSGI server:**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

3. **Set up reverse proxy (nginx recommended)**
4. **Configure SSL/TLS certificates**
5. **Set up monitoring and logging**

## License

This project is part of the Tamil ↔ English Translator application.

## Support

For issues and questions, please check the main project documentation or create an issue in the project repository.
