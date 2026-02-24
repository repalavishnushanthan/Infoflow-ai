# 🧠 InfoFlow AI – Enterprise Knowledge Assistant

A full-stack AI-powered internal knowledge assistant using **RAG (Retrieval-Augmented Generation)** architecture, FAISS vector search, SentenceTransformers, and GPT-2.

## 🏗 Architecture

```
Frontend (HTML + CSS + JS)
        ↓
Flask Backend (Python)
        ↓
Vector Database (FAISS)
        ↓
Language Model (GPT-2 / SentenceTransformers)
```

## 🚀 Quick Start

### 1. Install Python dependencies

```bash
pip install -r requirements.txt
```

**Note:** `torch` and `sentence-transformers` are large downloads (~2GB). Be patient on first install.

### 2. Add your documents

Place `.txt` or `.pdf` files inside the `documents/` folder. Two sample files are already included:
- **HR_Policy.txt** – Leave, WFH, conduct policies
- **IT_Guide.txt** – Password reset, VPN, hardware guides

### 3. Run the app

```bash
python app.py
```

Then open: **http://localhost:5000**

## 🔐 Demo Login Credentials

| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | Admin |
| hr | hr123 | HR Manager |
| it | it123 | IT Support |

## 📁 Project Structure

```
infoflow-ai/
├── app.py              ← Flask backend & routes
├── rag_engine.py       ← RAG pipeline (FAISS + Embeddings + LLM)
├── requirements.txt    ← Python dependencies
├── documents/          ← Your knowledge base documents
│   ├── HR_Policy.txt
│   └── IT_Guide.txt
├── templates/
│   ├── login.html      ← Login page
│   └── index.html      ← Main chat interface
├── flask_session/      ← Auto-created for session storage
└── README.md           ← This file
```

## 🤖 How RAG Works

1. **Document Loading** – Reads `.txt` and `.pdf` files from `/documents`
2. **Text Chunking** – Splits docs into 400-char overlapping chunks
3. **Embedding** – Uses `all-MiniLM-L6-v2` to convert chunks → vectors
4. **FAISS Index** – Builds a vector similarity search index
5. **Query** – User question → embed → find top 3 similar chunks
6. **Generation** – GPT-2 generates answer from retrieved context

## ✨ Features

- 🔍 **Semantic Search** – Finds answers by meaning, not just keywords
- 🔐 **Session Auth** – Login system with protected routes
- 📚 **Document Support** – Works with `.txt` and `.pdf` files
- 🎯 **Demo Mode** – Works without full AI stack (sample answers)
- 💬 **Chat History** – Sidebar tracks recent queries
- 📊 **System Status** – Real-time RAG and document count display
- 🎨 **Modern UI** – Responsive design with gradient theme

## 🚀 Future Improvements

- [ ] Role-based access control (HR vs IT access different docs)
- [ ] Persistent chat history in SQLite/PostgreSQL
- [ ] JWT authentication
- [ ] Docker containerization
- [ ] Support for better LLMs (Mistral, LLaMA, Ollama)
- [ ] Analytics dashboard
- [ ] Admin panel for user management
- [ ] Dynamic document re-indexing
- [ ] File upload interface for admins
- [ ] Conversation memory and context awareness

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | HTML, CSS, Vanilla JavaScript |
| Backend | Flask (Python) |
| Embeddings | SentenceTransformers (MiniLM) |
| Vector DB | FAISS |
| LLM | GPT-2 (HuggingFace) |
| Auth | Flask Session |
| PDF Support | pdfplumber |

## 💡 Notes

- **First startup** takes ~2-5 minutes to download AI models
- **Demo Mode** – The app runs in Demo Mode if dependencies aren't installed (pre-written answers)
- **Production** – Replace GPT-2 with a better LLM (Mistral 7B, LLaMA, Ollama, etc.)
- **Security** – In production, use proper JWT authentication and database storage
- **Scalability** – For large datasets, consider using hosted vector databases (Pinecone, Weaviate)

## 🔧 Troubleshooting

### Issue: Models not downloading
**Solution:** Check internet connection, increase timeout in `rag_engine.py`

### Issue: Out of memory errors
**Solution:** Reduce batch size in embeddings or use smaller models

### Issue: Slow queries
**Solution:** FAISS search is fast; issue likely in LLM generation. Switch to GPU or use smaller LLM

### Issue: Login not working
**Solution:** Check Flask-Session directory permissions

## 📝 License

This project is provided as-is for educational and internal use.

## 👥 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review logs in the terminal where Flask is running
3. Ensure all dependencies are properly installed: `pip install -r requirements.txt`

---

**Built with ❤️ for enterprise knowledge management**
