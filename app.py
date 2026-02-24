from flask import Flask, render_template, request, jsonify, session, redirect, url_for, Response
from flask_session import Session
import os
from datetime import datetime, timedelta
from rag_engine import RAGEngine
import secrets
from dotenv import load_dotenv
from werkzeug.utils import secure_filename

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configuration from .env or defaults
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', secrets.token_hex(32))
app.config['SESSION_TYPE'] = os.getenv('SESSION_TYPE', 'filesystem')
app.config['SESSION_PERMANENT'] = False
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=int(os.getenv('PERMANENT_SESSION_LIFETIME', 86400)))
app.config['SESSION_DIR'] = os.path.join(os.path.dirname(__file__), os.getenv('SESSION_DIR', 'flask_session'))
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_UPLOAD_SIZE_MB', 50)) * 1024 * 1024

# Upload settings
ALLOWED_EXTENSIONS = set(os.getenv('ALLOWED_EXTENSIONS', 'txt,pdf').split(','))
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), os.getenv('DOCUMENTS_DIR', 'documents'))

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(app.config['SESSION_DIR'], exist_ok=True)

Session(app)

# Demo login credentials
VALID_USERS = {
    'admin': {'password': 'admin123', 'role': 'Admin'},
    'hr': {'password': 'hr123', 'role': 'HR Manager'},
    'it': {'password': 'it123', 'role': 'IT Support'}
}

# Initialize RAG Engine
rag_engine = None

def get_rag_engine():
    global rag_engine
    if rag_engine is None:
        try:
            demo_mode = os.getenv('RAG_DEMO_MODE', 'False').lower() == 'true'
            rag_engine = RAGEngine(demo_mode=demo_mode)
            print("✓ RAG Engine initialized successfully")
        except Exception as e:
            print(f"⚠ RAG Engine initialization failed: {str(e)}")
            print("  App will run in Demo Mode with sample answers")
            rag_engine = RAGEngine(demo_mode=True)
    return rag_engine

@app.route('/')
def home():
    if 'user' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('chat'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()
        
        if username in VALID_USERS and VALID_USERS[username]['password'] == password:
            session['user'] = username
            session['role'] = VALID_USERS[username]['role']
            session.permanent = True
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    
    return render_template('login.html')

@app.route('/chat')
def chat():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('index.html', user=session['user'], role=session['role'])

@app.route('/api/query', methods=['POST'])
def query():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        user_query = data.get('query', '').strip()
        
        if not user_query:
            return jsonify({'error': 'Query cannot be empty'}), 400
        
        # Get RAG Engine
        engine = get_rag_engine()
        
        # Generate answer
        answer, context_docs = engine.query(user_query)
        
        return jsonify({
            'query': user_query,
            'answer': answer,
            'context_docs': context_docs,
            'timestamp': datetime.now().isoformat(),
            'user': session['user'],
            'role': session['role']
        })
    except Exception as e:
        print(f"Error in /api/query: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/status', methods=['GET'])
def status():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        engine = get_rag_engine()
        return jsonify({
            'rag_initialized': engine.rag_initialized,
            'demo_mode': engine.demo_mode,
            'document_count': engine.document_count,
            'index_size': engine.index_size,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/api/chat-history', methods=['GET'])
def chat_history():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    # Return sample chat history (in production, fetch from database)
    return jsonify({
        'history': [
            {'role': 'user', 'message': 'What is the leave policy?', 'timestamp': datetime.now().isoformat()},
            {'role': 'assistant', 'message': 'Employees are entitled to...', 'timestamp': datetime.now().isoformat()}
        ]
    })

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/api/upload', methods=['POST'])
def upload_document():
    if 'user' not in session or session.get('role') != 'Admin':
        return jsonify({'error': 'Only admins can upload documents'}), 403
    
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': f'File type not allowed. Allowed: {", ".join(ALLOWED_EXTENSIONS)}'}), 400
        
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Reload RAG engine with new document
        engine = get_rag_engine()
        engine._load_documents()
        engine._build_index()
        
        return jsonify({
            'success': True,
            'message': f'File {filename} uploaded successfully',
            'filename': filename,
            'document_count': engine.document_count
        })
    except Exception as e:
        print(f"Error in /api/upload: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/documents', methods=['GET'])
def list_documents():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        documents = []
        for filename in os.listdir(UPLOAD_FOLDER):
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            if os.path.isfile(filepath):
                size = os.path.getsize(filepath)
                documents.append({
                    'name': filename,
                    'size': size,
                    'size_kb': round(size / 1024, 2),
                    'modified': datetime.fromtimestamp(os.path.getmtime(filepath)).isoformat()
                })
        
        return jsonify({
            'documents': sorted(documents, key=lambda x: x['modified'], reverse=True),
            'total': len(documents)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export-chat', methods=['POST'])
def export_chat():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        chat_history = data.get('history', [])
        
        # Format chat as text
        export_text = f"""InfoFlow AI - Chat Export
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
User: {session['user']}
Role: {session['role']}

{'='*60}

"""
        
        for msg in chat_history:
            role = msg.get('role', 'unknown').upper()
            content = msg.get('message', '')
            timestamp = msg.get('timestamp', '')
            export_text += f"[{role}] {timestamp}\n{content}\n\n"
        
        return jsonify({
            'success': True,
            'content': export_text,
            'filename': f"chat_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/user-info', methods=['GET'])
def user_info():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    return jsonify({
        'username': session.get('user', 'User'),
        'role': session.get('role', 'user')
    })

@app.route('/api/chat', methods=['POST'])
def send_message():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        message = data.get('message', '').strip()
        
        if not message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Get RAG Engine
        engine = get_rag_engine()
        
        # Generate answer
        answer, context_docs = engine.query(message)
        
        return jsonify({
            'response': answer,
            'context': context_docs,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        print(f"Error in /api/chat: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting InfoFlow AI Enterprise Knowledge Assistant")
    print("=" * 60)
    
    # Initialize RAG Engine
    engine = get_rag_engine()
    
    print(f"📊 System Status:")
    print(f"   - RAG Initialized: {engine.rag_initialized}")
    print(f"   - Demo Mode: {engine.demo_mode}")
    print(f"   - Documents Loaded: {engine.document_count}")
    print(f"   - Vector Index Size: {engine.index_size}")
    print("=" * 60)
    print("🔐 Demo Credentials:")
    print("   Admin:      admin / admin123")
    print("   HR Manager: hr / hr123")
    print("   IT Support: it / it123")
    print("=" * 60)
    print("🌐 Open http://localhost:5000 in your browser")
    print("=" * 60)
    
    app.run(debug=True, host='localhost', port=5000)
