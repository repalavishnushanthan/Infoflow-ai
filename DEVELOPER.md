# 👨‍💻 Developer Guide

## Project Structure

```
infloooo/
├── Core Application
│   ├── app.py              # Flask routes & main application
│   ├── rag_engine.py       # RAG pipeline implementation
│   └── requirements.txt    # Python dependencies
│
├── Frontend
│   └── templates/
│       ├── login.html      # Login page
│       └── index.html      # Main chat interface
│
├── Configuration
│   ├── .env               # Environment variables
│   ├── .gitignore         # Git ignore patterns
│   ├── Dockerfile         # Container config
│   └── docker-compose.yml # Container orchestration
│
├── Startup
│   ├── start.bat          # Windows startup
│   └── start.sh           # macOS/Linux startup
│
├── Documentation
│   ├── README.md          # Main documentation
│   ├── CONFIG_GUIDE.md    # Configuration guide
│   ├── SETUP_COMPLETE.md  # Setup summary
│   └── DEVELOPER.md       # This file
│
└── Runtime
    ├── documents/         # Knowledge base files
    ├── flask_session/     # Session storage
    └── logs/              # Application logs
```

## Architecture Overview

### RAG Pipeline Flow

```
User Query
    ↓
[Flask Route: /api/query]
    ↓
[RAG Engine]
    ├── Embed Query (SentenceTransformers)
    ├── Search FAISS Index (top-k retrieval)
    ├── Generate Answer (GPT-2)
    └── Return with Context
    ↓
[JSON Response to Frontend]
    ↓
Display in Chat Interface
```

## Key Components

### app.py - Flask Backend

**Routes:**
- `GET /` - Redirect to chat or login
- `GET/POST /login` - User authentication
- `GET /chat` - Main chat interface
- `POST /api/query` - Process user queries
- `GET /api/status` - System status
- `POST /api/upload` - Upload new documents
- `GET /api/documents` - List documents
- `POST /api/export-chat` - Export chat history
- `GET /logout` - Clear session

**Key Functions:**
- `get_rag_engine()` - Singleton RAG instance
- `allowed_file()` - Validate uploads
- Session management with Flask-Session

### rag_engine.py - RAG Implementation

**Classes:**
- `RAGEngine` - Main class

**Key Methods:**
- `_initialize_models()` - Load embedding & LLM models
- `_load_documents()` - Read documents from disk
- `_chunk_text()` - Split docs into overlapping chunks
- `_build_index()` - Create FAISS vector index
- `_retrieve()` - Find relevant chunks (top-k)
- `_generate()` - Generate answer from context
- `query()` - Main pipeline

**Demo Mode:**
- Falls back to pre-written answers if models fail
- Allows testing without full AI stack

### index.html - Chat Interface

**Sections:**
- Sidebar: User info, chat history, admin panel
- Header: Status, doc count, export button
- Chat area: Messages with context docs
- Input: Query submission

**Features:**
- Real-time chat updates
- Document context display
- Upload interface (admin only)
- Export functionality
- Loading indicators

## Development Workflow

### 1. Adding a New Feature

```python
# 1. Add route in app.py
@app.route('/api/new-feature', methods=['POST'])
def new_feature():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    try:
        # Implementation
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 2. Add JavaScript handler in index.html
const newFeatureBtn = document.getElementById('newFeatureBtn');
if (newFeatureBtn) {
    newFeatureBtn.addEventListener('click', async () => {
        try {
            const response = await fetch('/api/new-feature', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({/* data */})
            });
            const data = await response.json();
            // Handle response
        } catch (error) {
            console.error('Error:', error);
        }
    });
}

# 3. Add styling in index.html <style> section
```

### 2. Modifying RAG Engine

```python
# In rag_engine.py, add new method:
def new_rag_feature(self):
    """Description"""
    if self.demo_mode:
        return demo_result
    # Implementation using FAISS, embeddings, etc.
    return result

# Call from app.py:
engine = get_rag_engine()
result = engine.new_rag_feature()
```

### 3. Adding Environment Variable

```env
# In .env
NEW_FEATURE_ENABLED=True
NEW_FEATURE_PARAM=value
```

```python
# In app.py
new_param = os.getenv('NEW_FEATURE_PARAM', 'default')
```

## Database Integration (Future)

### SQLite (Development)
```python
from flask_sqlalchemy import SQLAlchemy

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///infoflow.db'
db = SQLAlchemy(app)

class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user = db.Column(db.String(100))
    query = db.Column(db.Text)
    response = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
```

### PostgreSQL (Production)
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:pwd@localhost/infoflow'
```

## Performance Optimization

### 1. Caching Embeddings
```python
import pickle

# Save embeddings
with open('embeddings.pkl', 'wb') as f:
    pickle.dump(embeddings, f)

# Load embeddings
with open('embeddings.pkl', 'rb') as f:
    embeddings = pickle.load(f)
```

### 2. GPU Acceleration
```python
import torch

# Check for GPU
if torch.cuda.is_available():
    device = torch.device('cuda')
else:
    device = torch.device('cpu')
```

### 3. Async Processing
```python
from concurrent.futures import ThreadPoolExecutor

executor = ThreadPoolExecutor(max_workers=4)
future = executor.submit(expensive_operation)
result = future.result()
```

## Testing

### Unit Tests
```python
# test_rag_engine.py
import unittest
from rag_engine import RAGEngine

class TestRAGEngine(unittest.TestCase):
    def setUp(self):
        self.engine = RAGEngine(demo_mode=True)
    
    def test_chunk_text(self):
        chunks = self.engine._chunk_text("Test text")
        self.assertGreater(len(chunks), 0)
    
    def test_query(self):
        answer, docs = self.engine.query("Test query")
        self.assertIsNotNone(answer)

if __name__ == '__main__':
    unittest.main()
```

### Integration Tests
```python
# test_routes.py
import unittest
from app import app

class TestRoutes(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
    
    def test_login(self):
        response = self.client.post('/login', json={
            'username': 'admin',
            'password': 'admin123'
        })
        self.assertEqual(response.status_code, 200)
    
    def test_query_requires_auth(self):
        response = self.client.post('/api/query', json={'query': 'test'})
        self.assertEqual(response.status_code, 401)
```

## Deployment Checklist

- [ ] Change `SECRET_KEY` in .env
- [ ] Set `FLASK_ENV=production`
- [ ] Set `FLASK_DEBUG=False`
- [ ] Use PostgreSQL instead of SQLite
- [ ] Enable HTTPS/SSL
- [ ] Set up proper logging
- [ ] Configure file upload limits
- [ ] Use Gunicorn + reverse proxy
- [ ] Set up monitoring/alerting
- [ ] Test with docker-compose
- [ ] Use environment-specific configs
- [ ] Set up CI/CD pipeline

## Common Issues & Solutions

### Issue: Model Loading Takes Forever
**Solution:**
```python
# Pre-download models
from transformers import AutoModel, AutoTokenizer
model = AutoModel.from_pretrained('sentence-transformers/all-MiniLM-L6-v2')
```

### Issue: FAISS Index Too Large
**Solution:**
```python
# Use indexed HNSW instead of flat
import faiss
index = faiss.IndexHNSWFlat(embedding_dim, 32)
```

### Issue: Session Not Persisting
**Solution:**
```env
SESSION_TYPE=sqlalchemy
SQLALCHEMY_DATABASE_URI=postgresql://...
```

## Contributing

1. Create feature branch: `git checkout -b feature/my-feature`
2. Make changes
3. Test locally: `python app.py`
4. Commit: `git commit -am 'Add feature'`
5. Push: `git push origin feature/my-feature`
6. Create Pull Request

## Debugging

### Enable Debug Mode
```env
FLASK_DEBUG=True
LOG_LEVEL=DEBUG
```

### Flask Shell
```bash
flask shell
>>> from rag_engine import RAGEngine
>>> engine = RAGEngine()
>>> engine.query("test")
```

### Browser DevTools
- F12 in Chrome/Firefox
- Network tab to monitor API calls
- Console for JavaScript errors

## Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SentenceTransformers](https://www.sbert.net/)
- [FAISS Documentation](https://github.com/facebookresearch/faiss)
- [HuggingFace Transformers](https://huggingface.co/transformers/)

---

Happy coding! 🚀
