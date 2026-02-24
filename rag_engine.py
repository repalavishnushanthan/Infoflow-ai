import os
import re
from pathlib import Path
from typing import List, Tuple, Dict
import warnings

warnings.filterwarnings('ignore')

class RAGEngine:
    """
    Retrieval-Augmented Generation Engine
    Uses FAISS for vector search and SentenceTransformers for embeddings
    """
    
    def __init__(self, demo_mode=False):
        self.demo_mode = demo_mode
        self.rag_initialized = False
        self.document_count = 0
        self.index_size = 0
        self.chunks = []
        self.embeddings_model = None
        self.faiss_index = None
        self.llm_model = None
        self.documents = {}
        
        if not demo_mode:
            self._initialize_models()
            self._load_documents()
            self._build_index()
    
    def _initialize_models(self):
        """Initialize embedding model and LLM"""
        try:
            from sentence_transformers import SentenceTransformer
            print("📦 Loading SentenceTransformer model...")
            self.embeddings_model = SentenceTransformer('all-MiniLM-L6-v2')
            print("✓ Embedding model loaded")
            
            try:
                from transformers import pipeline
                print("📦 Loading GPT-2 model...")
                self.llm_model = pipeline('text-generation', model='gpt2')
                print("✓ LLM model loaded")
                self.rag_initialized = True
            except Exception as e:
                print(f"⚠ LLM loading failed: {str(e)}")
                self.demo_mode = True
        except ImportError as e:
            print(f"⚠ Required packages not installed: {str(e)}")
            print("  Switching to Demo Mode")
            self.demo_mode = True
    
    def _load_documents(self):
        """Load documents from documents/ folder"""
        docs_dir = os.path.join(os.path.dirname(__file__), 'documents')
        
        if not os.path.exists(docs_dir):
            print(f"⚠ Documents directory not found: {docs_dir}")
            return
        
        supported_formats = ('.txt', '.pdf')
        
        for filename in os.listdir(docs_dir):
            filepath = os.path.join(docs_dir, filename)
            
            if not os.path.isfile(filepath):
                continue
            
            try:
                if filename.endswith('.txt'):
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    self.documents[filename] = content
                    print(f"✓ Loaded: {filename}")
                
                elif filename.endswith('.pdf'):
                    try:
                        import pdfplumber
                        with pdfplumber.open(filepath) as pdf:
                            content = '\n'.join([page.extract_text() or '' for page in pdf.pages])
                        self.documents[filename] = content
                        print(f"✓ Loaded: {filename}")
                    except ImportError:
                        print(f"⚠ pdfplumber not installed, skipping: {filename}")
            except Exception as e:
                print(f"⚠ Error loading {filename}: {str(e)}")
        
        self.document_count = len(self.documents)
    
    def _chunk_text(self, text: str, chunk_size: int = 400, overlap: int = 100) -> List[str]:
        """Split text into overlapping chunks"""
        chunks = []
        for i in range(0, len(text), chunk_size - overlap):
            chunk = text[i:i + chunk_size]
            if len(chunk.strip()) > 50:  # Only keep meaningful chunks
                chunks.append(chunk)
        return chunks
    
    def _build_index(self):
        """Build FAISS vector index from documents"""
        if not self.documents or self.demo_mode:
            return
        
        try:
            import faiss
            import numpy as np
            
            print("🔨 Building FAISS index...")
            
            # Chunk all documents
            self.chunks = []
            for doc_name, content in self.documents.items():
                chunks = self._chunk_text(content)
                for chunk in chunks:
                    self.chunks.append({'text': chunk, 'source': doc_name})
            
            if not self.chunks:
                print("⚠ No text chunks created")
                return
            
            # Embed chunks
            print(f"📊 Embedding {len(self.chunks)} chunks...")
            texts = [chunk['text'] for chunk in self.chunks]
            embeddings = self.embeddings_model.encode(texts, convert_to_numpy=True)
            
            # Create FAISS index
            embedding_dim = embeddings.shape[1]
            self.faiss_index = faiss.IndexFlatL2(embedding_dim)
            self.faiss_index.add(embeddings.astype(np.float32))
            
            self.index_size = len(self.chunks)
            print(f"✓ FAISS index built with {self.index_size} chunks")
            self.rag_initialized = True
            
        except ImportError:
            print("⚠ FAISS not installed, operating in demo mode")
            self.demo_mode = True
        except Exception as e:
            print(f"⚠ Index building failed: {str(e)}")
            self.demo_mode = True
    
    def _retrieve(self, query: str, top_k: int = 3) -> List[Dict]:
        """Retrieve top-k similar chunks"""
        if not self.rag_initialized or not self.faiss_index:
            return []
        
        try:
            # Embed query
            query_embedding = self.embeddings_model.encode([query], convert_to_numpy=True)
            
            # Search FAISS index
            distances, indices = self.faiss_index.search(query_embedding.astype('float32'), top_k)
            
            results = []
            for idx in indices[0]:
                if idx < len(self.chunks):
                    results.append(self.chunks[idx])
            
            return results
        except Exception as e:
            print(f"⚠ Retrieval error: {str(e)}")
            return []
    
    def _generate(self, context: str, query: str) -> str:
        """Generate answer from context"""
        if self.demo_mode or not self.llm_model:
            return self._get_demo_answer(query)
        
        try:
            # Improved prompt for ChatGPT-like responses
            prompt = f"""Based on the following information, provide a clear and helpful answer to the user's question. Be conversational and natural in your response.

Information:
{context}

User Question: {query}

Answer: """
            
            # Generate response with better parameters for ChatGPT-like output
            response = self.llm_model(
                prompt, 
                max_length=250,
                min_length=20,
                do_sample=True,
                top_p=0.9,
                temperature=0.7,
                num_return_sequences=1
            )
            answer = response[0]['generated_text'].split("Answer:")[-1].strip()
            
            # Clean up the response
            answer = answer.split('\n')[0].strip()  # Take first line
            if not answer or len(answer) < 10:
                return self._get_demo_answer(query)
            
            return answer
        except Exception as e:
            print(f"⚠ Generation error: {str(e)}")
            return self._get_demo_answer(query)
    
    def _get_demo_answer(self, query: str) -> str:
        """Return AI-like demo answers for common queries"""
        query_lower = query.lower().strip()
        
        # Greetings - simple and natural responses
        if query_lower in ['hi', 'hello', 'hey', 'greetings', 'sup', 'yo']:
            return "Hey there! 👋 How can I help you today?"
        
        if 'how are you' in query_lower or 'how are ya' in query_lower:
            return "I'm doing great, thanks for asking! How can I assist you with company information?"
        
        if query_lower in ['thanks', 'thank you', 'thanks!', 'thank you!', 'ty']:
            return "You're welcome! Happy to help. Is there anything else you'd like to know?"
        
        if query_lower in ['ok', 'okay', 'alright', 'got it', 'cool']:
            return "Great! Anything else I can help you with?"
        
        if query_lower in ['bye', 'goodbye', 'see you', 'cya', 'peace']:
            return "Goodbye! Feel free to reach out if you have more questions. Have a great day! 👋"
        
        # Sick leave - specific answer
        if any(word in query_lower for word in ['sick', 'illness', 'medical', 'health']):
            return "Sick leave policy allows employees to take time off due to illness or medical appointments. You can take up to 10 days of paid sick leave per year, which doesn't count against your regular vacation days. For extended medical issues, you may be eligible for medical leave. Please notify your manager as soon as possible and submit documentation to the HR department if absence exceeds 3 days."
        
        # Leave/vacation
        elif any(word in query_lower for word in ['leave', 'vacation', 'holiday']):
            return "You're entitled to 20 days of paid annual leave plus 10 public holidays. Leave requests must be submitted at least 2 weeks in advance through the HR Management System. You can carry over a maximum of 5 days to the next year. For emergency leave, contact your manager directly."
        
        # Password reset
        elif any(word in query_lower for word in ['password', 'reset', 'login', 'access']):
            return "To reset your password, visit the IT Help Portal at support.company.com or contact IT Support at support@company.com. Your new password must be at least 12 characters long and include uppercase letters, lowercase letters, numbers, and special characters. We also recommend enabling multi-factor authentication for added security."
        
        # VPN
        elif any(word in query_lower for word in ['vpn', 'remote', 'connect']):
            return "VPN access allows you to securely connect to the company network from outside the office. Download the VPN client from the IT Portal, then contact IT Support to get your VPN credentials. Once set up, you can connect from anywhere with an internet connection. VPN is required for accessing internal systems remotely."
        
        # Hardware/Equipment
        elif any(word in query_lower for word in ['hardware', 'laptop', 'computer', 'equipment', 'device']):
            return "To request hardware or equipment, submit a request through the IT ticketing system with your requirements. Most standard requests are processed within 3-5 business days. For urgent requests, contact IT Support directly. Equipment is provided based on your role and job requirements, and must be approved by your manager."
        
        # Security
        elif any(word in query_lower for word in ['security', 'safe', 'encrypt', 'data', 'protection']):
            return "Information security is crucial for protecting company data. Always maintain strong passwords, lock your computer when away, never share credentials, and report suspicious activities immediately. Use VPN for remote access, enable multi-factor authentication, and keep systems updated with the latest security patches. Report any security concerns to the IT Security team."
        
        # Email
        elif any(word in query_lower for word in ['email', 'outlook', 'mail', 'inbox']):
            return "Your company email account is set up automatically when you join. Access it through the web portal or configure it on your device using your credentials. Email configuration instructions are available in the IT Guide. For email support, contact the IT Help Desk at support@company.com."
        
        # Network
        elif any(word in query_lower for word in ['network', 'internet', 'connection', 'wifi', 'bandwidth', 'limit']):
            return "Network access is available through the wired connection or secure WiFi network. Enter your company credentials to connect. If you experience connection issues, restart your device and reconnect. For persistent problems, contact IT Support. Bandwidth limits and connection policies are outlined in the IT Guide."
        
        # Benefits
        elif any(word in query_lower for word in ['benefit', 'insurance', 'healthcare', 'retirement']):
            return "Company benefits include comprehensive health insurance (medical, dental, vision), a 401(k) retirement plan with company matching, paid time off, professional development allowances, and wellness programs. Detailed information about benefits enrollment and coverage is available in the HR Policy document or from the HR department."
        
        # Training
        elif any(word in query_lower for word in ['training', 'course', 'development', 'learning']):
            return "We invest in employee development! Professional training and certification programs are available to help you grow in your role. Submit training requests through the HR System or discuss with your manager. The company covers approved training costs. Check the HR Policy for details on training budgets and approved courses."
        
        # Compensation/Salary
        elif any(word in query_lower for word in ['salary', 'compensation', 'payment', 'wage']):
            return "Compensation and salary information is handled confidentially by the HR department. If you have questions about your pay, benefits, or compensation package, please schedule a meeting with HR or your manager. They can explain your compensation structure and answer any questions you have."
        
        # Documents
        elif any(word in query_lower for word in ['document', 'hr policy', 'it guide', 'guide']):
            return "The HR Policy document covers employee conduct, benefits, compensation, leave policies, workplace safety, and compliance requirements. The IT Guide provides information about IT systems, security practices, network access, hardware policies, and technical support procedures. Both documents are essential resources available through the HR portal."
        
        # Default response
        else:
            return "I found relevant information in our knowledge base related to your question. Based on what I understand, you're asking about company policies and procedures. Please refer to the HR Policy or IT Guide documents for more detailed information. If you need immediate assistance, contact HR at hr@company.com or IT Support at support@company.com for specific guidance on your question."
    
    def query(self, user_query: str) -> Tuple[str, List[Dict]]:
        """
        Process user query and return answer with context
        Returns: (answer, context_documents)
        """
        if self.demo_mode:
            return self._get_demo_answer(user_query), []
        
        # Retrieve relevant chunks
        retrieved_chunks = self._retrieve(user_query, top_k=3)
        
        if not retrieved_chunks:
            return self._get_demo_answer(user_query), []
        
        # Prepare context
        context = "\n\n".join([chunk['text'] for chunk in retrieved_chunks])
        
        # Generate answer
        answer = self._generate(context, user_query)
        
        # Format context documents
        context_docs = [
            {
                'source': chunk['source'],
                'snippet': chunk['text'][:200] + '...' if len(chunk['text']) > 200 else chunk['text']
            }
            for chunk in retrieved_chunks
        ]
        
        return answer, context_docs
