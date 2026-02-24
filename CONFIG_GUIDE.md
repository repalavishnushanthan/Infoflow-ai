# InfoFlow AI - Configuration Guide

## 🔧 Environment Variables (.env)

The `.env` file contains all configuration settings. Here's what each variable does:

### Flask Settings
```
FLASK_APP=app.py                    # Entry point
FLASK_ENV=development               # development or production
FLASK_DEBUG=True                    # Enable/disable debug mode
SECRET_KEY=your-secret-key-...      # Change this in production!
```

### Server Settings
```
HOST=localhost                      # Bind address
PORT=5000                          # Server port
THREADED=True                      # Enable threading
```

### RAG Engine Settings
```
RAG_DEMO_MODE=False                # False = use real AI, True = demo answers
RAG_CHUNK_SIZE=400                 # Text chunk size in characters
RAG_CHUNK_OVERLAP=100              # Overlap between chunks
RAG_TOP_K=3                        # Number of similar docs to retrieve
```

### Model Settings
```
EMBEDDINGS_MODEL=all-MiniLM-L6-v2  # SentenceTransformers model
LLM_MODEL=gpt2                     # GPT-2 model from HuggingFace
MAX_GENERATION_LENGTH=200          # Max tokens to generate
```

### Session Settings
```
SESSION_TYPE=filesystem            # filesystem or redis
PERMANENT_SESSION_LIFETIME=86400   # Session timeout in seconds (24 hours)
SESSION_DIR=./flask_session        # Where to store sessions
```

### Document Settings
```
DOCUMENTS_DIR=./documents          # Where documents are stored
MAX_UPLOAD_SIZE_MB=50              # Max file upload size
ALLOWED_EXTENSIONS=txt,pdf         # Allowed file extensions
```

### Logging
```
LOG_LEVEL=INFO                     # DEBUG, INFO, WARNING, ERROR
LOG_FILE=app.log                   # Log file location
```

## 🚀 Running the Application

### Windows
```batch
start.bat
```

### macOS/Linux
```bash
bash start.sh
```

### Manual Setup
```bash
# Create virtual environment
python -m venv .venv

# Activate it
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

## 🔐 Security Recommendations for Production

1. **Change SECRET_KEY**
   ```python
   import secrets
   print(secrets.token_hex(32))
   ```
   Update the `SECRET_KEY` in `.env`

2. **Use PostgreSQL instead of filesystem sessions**
   ```env
   SESSION_TYPE=sqlalchemy
   ```

3. **Enable HTTPS/SSL**
   - Use a reverse proxy (nginx, Apache)
   - Get SSL certificate from Let's Encrypt

4. **Set FLASK_ENV to production**
   ```env
   FLASK_ENV=production
   FLASK_DEBUG=False
   ```

5. **Use environment-specific .env files**
   - `.env.development`
   - `.env.production`

6. **Limit file upload size** - adjust `MAX_UPLOAD_SIZE_MB`

7. **Use better LLM** - Replace GPT-2 with Mistral, LLaMA, or commercial API

## 📊 Performance Tuning

### For slow document search:
- Reduce `RAG_CHUNK_SIZE`
- Use smaller `RAG_TOP_K` (fewer retrieved docs)
- Switch to GPU (change FAISS settings)

### For slow responses:
- Use a faster LLM (distilbert, DistilGPT-2)
- Reduce `MAX_GENERATION_LENGTH`
- Cache embeddings

### For memory issues:
- Reduce batch size in embeddings
- Use smaller models
- Implement document pagination

## 🔄 Deploying with Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 🐳 Docker Deployment

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

Build and run:
```bash
docker build -t infoflow-ai .
docker run -p 5000:5000 infoflow-ai
```

## 📝 Logging

Logs are written to `app.log`. Check for:
- Model loading errors
- Query processing issues
- Authentication problems

Enable debug logging:
```env
LOG_LEVEL=DEBUG
```

## ❓ Troubleshooting

**Issue: Models taking too long to download**
- Solution: Pre-download models using `transformers-cli`
- Set `HF_HOME` environment variable

**Issue: Out of memory**
- Solution: Use smaller models or reduce batch size
- Check `RAG_CHUNK_SIZE` setting

**Issue: Slow queries**
- Solution: Pre-compute embeddings
- Use GPU acceleration for FAISS

---

For more help, check [README.md](README.md) or the Issues section.
