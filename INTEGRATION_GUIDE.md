# Frontend-Backend Integration Guide

This guide explains how the React.js frontend and Flask backend are integrated to create a seamless Tamil ↔ English translation experience.

## 🔗 Integration Overview

The application uses a **proxy-based integration** during development, where the React development server automatically forwards API requests to the Flask backend. This approach eliminates CORS issues and provides a smooth development experience.

## 🌐 Architecture Flow

```
User Interface (React) → API Calls → Proxy Middleware → Flask Backend → Google Cloud APIs
                     ← Responses ←                    ←            ←
```

## 📡 API Communication

### Frontend API Calls

The frontend makes API calls to endpoints that are automatically proxied to the backend:

```javascript
// Example from TranslationContext.js
const response = await axios.post('/api/translate-text', {
  text: inputText,
  target_language: targetLang
});
```

### Backend API Endpoints

The Flask backend provides these endpoints that the frontend consumes:

- **POST** `/api/translate-text` - Text translation
- **POST** `/api/translate-speech` - Speech translation  
- **POST** `/api/tts` - Text-to-speech
- **GET** `/api/health` - Health check
- **GET** `/api/supported-languages` - Language support

## 🔧 Proxy Configuration

### Frontend Proxy Setup

The `frontend/setupProxy.js` file configures the development proxy:

```javascript
const { createProxyMiddleware } = require('http-proxy-middleware');

module.exports = function(app) {
  app.use(
    '/api',
    createProxyMiddleware({
      target: 'http://localhost:5000', // Backend server
      changeOrigin: true,
      pathRewrite: {
        '^/api': '/api', // Keep /api prefix
      },
    })
  );
};
```

### How It Works

1. **Frontend Request**: `http://localhost:3000/api/translate-text`
2. **Proxy Intercepts**: Detects `/api` path
3. **Forwarded to Backend**: `http://localhost:5000/api/translate-text`
4. **Response Returns**: Back through proxy to frontend

## 🚀 Running the Integrated Application

### Step 1: Start Backend

```bash
cd backend

# Windows
start_backend.bat

# macOS/Linux
./start_backend.sh

# Manual
python run.py
```

**Backend runs on**: `http://localhost:5000`

### Step 2: Start Frontend

```bash
cd frontend
npm install
npm start
```

**Frontend runs on**: `http://localhost:3000`

### Step 3: Verify Integration

1. **Check Backend Health**:
   ```bash
   curl http://localhost:5000/api/health
   ```

2. **Test Frontend-Backend Connection**:
   - Open http://localhost:3000
   - Try translating text
   - Check browser console for API calls

## 🔍 Integration Testing

### Test Backend Alone

```bash
cd backend
python test_setup.py
```

### Test Frontend-Backend Communication

1. **Start both services**
2. **Open browser developer tools**
3. **Navigate to Network tab**
4. **Perform a translation**
5. **Verify API calls are successful**

### Expected Network Requests

When translating text, you should see:
- **Request**: `POST /api/translate-text`
- **Status**: `200 OK`
- **Response**: JSON with translated text

## 🐛 Troubleshooting Integration Issues

### Common Problems

1. **Backend Not Running**
   - Error: "Proxy error: Backend server may be down"
   - Solution: Start the Flask backend first

2. **Port Conflicts**
   - Error: "Address already in use"
   - Solution: Check if port 5000 is free, kill conflicting processes

3. **CORS Issues**
   - Error: CORS policy blocking requests
   - Solution: Backend has CORS enabled, check proxy configuration

4. **API Endpoint Mismatch**
   - Error: 404 Not Found
   - Solution: Verify backend routes match frontend API calls

### Debug Steps

1. **Check Backend Status**:
   ```bash
   curl http://localhost:5000/api/health
   ```

2. **Check Frontend Proxy**:
   - Verify `setupProxy.js` exists
   - Check proxy target URL

3. **Check Network Requests**:
   - Browser developer tools → Network tab
   - Look for failed API calls

4. **Check Console Errors**:
   - Browser developer tools → Console tab
   - Look for JavaScript errors

## 🔄 Data Flow Examples

### Text Translation Flow

```
1. User types text in frontend
2. Frontend calls: POST /api/translate-text
3. Proxy forwards to: http://localhost:5000/api/translate-text
4. Backend processes with Google Cloud Translation API
5. Response flows back: Backend → Proxy → Frontend
6. Frontend displays translated text
```

### Speech Translation Flow

```
1. User records speech in frontend
2. Frontend sends audio: POST /api/translate-speech
3. Proxy forwards to backend
4. Backend processes with Speech-to-Text + Translation APIs
5. Response includes transcribed and translated text
6. Frontend displays both texts
```

## 🎯 Production Integration

### Frontend Build

```bash
cd frontend
npm run build
```

### Backend Production

```bash
cd backend
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Update API Endpoints

In production, update frontend API calls to use absolute URLs instead of relative paths:

```javascript
// Development (uses proxy)
const response = await axios.post('/api/translate-text', data);

// Production (direct backend URL)
const response = await axios.post('https://your-backend.com/api/translate-text', data);
```

## 📊 Monitoring Integration

### Health Checks

- **Backend Health**: `/api/health`
- **Frontend Status**: Check if React app loads
- **API Connectivity**: Monitor network requests

### Logs

- **Backend Logs**: Flask console output
- **Frontend Logs**: Browser console
- **Network Logs**: Browser Network tab

## 🔐 Security Considerations

### Development

- Backend runs on localhost only
- CORS enabled for development
- No authentication required

### Production

- Implement proper authentication
- Use HTTPS
- Rate limiting
- Input validation
- Secure environment variables

## 📚 Additional Resources

- [React Development Server](https://create-react-app.dev/docs/advanced-configuration/)
- [Flask CORS](https://flask-cors.readthedocs.io/)
- [HTTP Proxy Middleware](https://github.com/chimurai/http-proxy-middleware)
- [Google Cloud APIs](https://cloud.google.com/)

---

**Integration Complete! 🎉**

Your Tamil ↔ English Translator now has a fully integrated frontend and backend that work seamlessly together.
