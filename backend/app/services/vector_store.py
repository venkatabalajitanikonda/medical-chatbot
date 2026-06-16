import os
import json
import numpy as np
import re
from typing import List, Dict, Any, Optional
import google.generativeai as genai
from app.config import settings

class VectorStore:
    def __init__(self):
        self.kb_data: List[Dict[str, Any]] = []
        self.kb_texts: List[str] = []
        self.kb_embeddings: Optional[np.ndarray] = None
        self.doc_store: Dict[str, Dict[str, Any]] = {}
        self.load_kb()
        
    def load_kb(self):
        kb_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "medical_kb.json")
        try:
            if os.path.exists(kb_path):
                with open(kb_path, "r", encoding="utf-8") as f:
                    self.kb_data = json.load(f)
                
                self.kb_texts = []
                for item in self.kb_data:
                    text = f"Disease: {item['name']}. Description: {item['description']}. Symptoms: {', '.join(item['symptoms'])}. History: {item.get('history', '')}"
                    self.kb_texts.append(text)
                
                self.compute_kb_embeddings()
            else:
                print(f"Warning: Medical knowledge base file not found at {kb_path}")
        except Exception as e:
            print(f"Error loading medical knowledge base: {e}")

    def compute_kb_embeddings(self):
        """Computes embeddings using Gemini API if available, else falls back to local TF-IDF."""
        has_gemini = settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your_gemini_api_key_here"
        if has_gemini:
            try:
                genai.configure(api_key=settings.GEMINI_API_KEY)
                embeddings = []
                for text in self.kb_texts:
                    response = genai.embed_content(
                        model="models/text-embedding-004",
                        content=text,
                        task_type="retrieval_document"
                    )
                    embeddings.append(response['embedding'])
                self.kb_embeddings = np.array(embeddings, dtype=np.float32)
                print("VectorStore: Loaded KB embeddings using Gemini API.")
                return
            except Exception as e:
                print(f"VectorStore: Failed to get Gemini embeddings ({e}). Falling back to local TF-IDF.")
        
        self.kb_embeddings = self._compute_local_embeddings(self.kb_texts)
        print("VectorStore: Loaded KB embeddings using local TF-IDF fallback.")

    def _get_tokens(self, text: str) -> List[str]:
        stop_words = {'a', 'about', 'above', 'after', 'again', 'against', 'all', 'am', 'an', 'and', 'any', 'are', 'arent', 'as', 'at', 'be', 'because', 'been', 'before', 'being', 'below', 'between', 'both', 'but', 'by', 'cant', 'cannot', 'could', 'couldnt', 'did', 'didnt', 'do', 'does', 'doesnt', 'doing', 'dont', 'down', 'during', 'each', 'few', 'for', 'from', 'further', 'had', 'hadnt', 'has', 'hasnt', 'have', 'havent', 'having', 'he', 'hed', 'hell', 'hes', 'her', 'here', 'heres', 'hers', 'herself', 'him', 'himself', 'his', 'how', 'hows', 'i', 'id', 'ill', 'im', 'ive', 'if', 'in', 'into', 'is', 'isnt', 'it', 'its', 'itself', 'lets', 'me', 'more', 'most', 'mustnt', 'my', 'myself', 'no', 'nor', 'not', 'of', 'off', 'on', 'once', 'only', 'or', 'other', 'ought', 'our', 'ours', 'ourselves', 'out', 'over', 'own', 'same', 'shant', 'she', 'shed', 'shell', 'shes', 'should', 'shouldnt', 'so', 'some', 'such', 'than', 'that', 'thats', 'the', 'their', 'theirs', 'them', 'themselves', 'then', 'there', 'theres', 'these', 'they', 'theyd', 'theyll', 'theyre', 'theyve', 'this', 'those', 'through', 'to', 'too', 'under', 'until', 'up', 'very', 'was', 'wasnt', 'we', 'wed', 'well', 'were', 'weve', 'werent', 'what', 'whats', 'when', 'whens', 'where', 'wheres', 'which', 'while', 'who', 'whos', 'whom', 'why', 'whys', 'with', 'wont', 'would', 'wouldnt', 'you', 'youd', 'youll', 'youre', 'youve', 'your', 'yours', 'yourself', 'yourselves'}
        words = re.findall(r'\b[a-zA-Z]{2,}\b', text.lower())
        return [w for w in words if w not in stop_words]

    def _compute_local_embeddings(self, texts: List[str]) -> np.ndarray:
        tokenized_docs = [self._get_tokens(text) for text in texts]
        vocab = set()
        for doc in tokenized_docs:
            vocab.update(doc)
        vocab = sorted(list(vocab))
        vocab_idx = {word: i for i, word in enumerate(vocab)}
        
        num_docs = len(texts)
        df = np.zeros(len(vocab))
        for doc in tokenized_docs:
            unique_words = set(doc)
            for w in unique_words:
                df[vocab_idx[w]] += 1
        
        idf = np.log((num_docs + 1) / (df + 1)) + 1
        vectors = np.zeros((num_docs, len(vocab)), dtype=np.float32)
        for i, doc in enumerate(tokenized_docs):
            if not doc:
                continue
            for w in doc:
                vectors[i, vocab_idx[w]] += 1
            norm = np.linalg.norm(vectors[i])
            if norm > 0:
                vectors[i] = (vectors[i] / norm) * idf
                
        self._vocab_idx = vocab_idx
        self._idf = idf
        self._vocab_len = len(vocab)
        return vectors

    def _encode_query_local(self, query: str) -> np.ndarray:
        tokens = self._get_tokens(query)
        vector = np.zeros(self._vocab_len, dtype=np.float32)
        for w in tokens:
            if w in self._vocab_idx:
                vector[self._vocab_idx[w]] += 1
        vector = vector * self._idf
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        return vector

    def search_kb(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Search the medical knowledge base for matches using hybrid semantic + symptom overlap scoring."""
        if not self.kb_data or self.kb_embeddings is None:
            return []
            
        # 1. Encode query & calculate similarities
        query_vector = None
        has_gemini = settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your_gemini_api_key_here"
        
        if has_gemini:
            try:
                genai.configure(api_key=settings.GEMINI_API_KEY)
                response = genai.embed_content(
                    model="models/text-embedding-004",
                    content=query,
                    task_type="retrieval_query"
                )
                query_vector = np.array(response['embedding'], dtype=np.float32)
            except Exception as e:
                print(f"VectorStore: Failed to get query embedding via Gemini ({e}). Using local fallback.")
        
        if query_vector is None:
            if not hasattr(self, '_vocab_idx'):
                self._compute_local_embeddings(self.kb_texts)
            query_vector = self._encode_query_local(query)
            
        # Compute Cosine Similarities (TF-IDF / Semantic)
        norms = np.linalg.norm(self.kb_embeddings, axis=1) * np.linalg.norm(query_vector)
        norms[norms == 0] = 1.0
        similarities = np.dot(self.kb_embeddings, query_vector) / norms
        
        # 2. Extract query keywords for direct symptom overlap matching
        query_clean = re.sub(r'\W+', ' ', query.lower()).strip()
        query_words = set(query_clean.split())
        
        # Synonym expansion helper
        def check_word_match(symptom_word: str, q_words: set) -> bool:
            if symptom_word in q_words:
                return True
            synonyms = {
                "pain": {"pain", "ache", "aches", "sore", "sores", "hurt", "throbbing", "stiffness", "stiff"},
                "cough": {"cough", "coughing", "congestion", "sputum"},
                "stomach": {"stomach", "abdomen", "abdominal", "belly", "gut", "gastric", "nausea", "vomiting"},
                "fever": {"fever", "chills", "shivering", "temperature", "sweating", "sweats"},
                "dizzy": {"dizzy", "dizziness", "vertigo", "lightheaded", "confused", "confusion"},
                "fatigue": {"fatigue", "tiredness", "weakness", "lethargy"}
            }
            for core, syn_set in synonyms.items():
                if symptom_word == core or symptom_word in syn_set:
                    if any(qw in syn_set for qw in q_words):
                        return True
            return False

        modifiers = {"high", "low", "grade", "chronic", "severe", "extreme", "mild", "sudden", "increased", "frequent", "unexplained", "slow", "healing", "active"}

        hybrid_scores = []
        for idx, item in enumerate(self.kb_data):
            similarity_score = float(similarities[idx])
            keyword_score = 0.0
            
            # Match disease name
            name_clean = item["name"].lower()
            if name_clean in query_clean:
                keyword_score += 5.0
            else:
                for word in name_clean.split():
                    if len(word) > 3 and word in query_words:
                        keyword_score += 1.5
            
            # Match symptoms with coverage and synonyms logic
            symptom_score = 0.0
            matched_symptoms_count = 0
            for symptom in item["symptoms"]:
                symptom_clean = symptom.lower()
                symptom_words = [w for w in symptom_clean.split() if w not in modifiers]
                if not symptom_words:
                    symptom_words = symptom_clean.split()
                
                matches = sum(1 for w in symptom_words if check_word_match(w, query_words))
                if matches == len(symptom_words):
                    symptom_score += 2.5  # Full symptom match
                    matched_symptoms_count += 1
                elif matches > 0:
                    symptom_score += (matches / len(symptom_words)) * 1.5  # Partial match
                    matched_symptoms_count += 1
                    
            if len(item["symptoms"]) > 0:
                coverage = matched_symptoms_count / len(item["symptoms"])
                keyword_score += symptom_score * (1.0 + coverage)
            
            # Match description content
            desc_words = item["description"].lower().split()
            desc_matches = sum(1 for w in desc_words if w in query_words)
            keyword_score += 0.05 * desc_matches
            
            # If there's absolutely no direct symptom, name, or description word match,
            # we reject the match (preventing matching random conditions for generic words like "medicine")
            if keyword_score == 0.0:
                final_score = 0.0
            else:
                final_score = similarity_score + keyword_score
            
            hybrid_scores.append((idx, final_score))
            
        # Sort by hybrid score descending
        hybrid_scores.sort(key=lambda x: x[1], reverse=True)
        
        results = []
        for rank, (idx, score) in enumerate(hybrid_scores[:top_k]):
            matched_item = self.kb_data[idx].copy()
            matched_item["score"] = score
            results.append(matched_item)
            
        return results

    # --- Document Upload RAG ---
    
    def ingest_document(self, session_id: str, doc_name: str, text: str):
        chunks = []
        chunk_size = 600
        overlap = 150
        cleaned_text = re.sub(r'\s+', ' ', text).strip()
        
        i = 0
        while i < len(cleaned_text):
            chunk = cleaned_text[i:i+chunk_size]
            chunks.append(chunk)
            i += (chunk_size - overlap)
            
        if not chunks:
            return
            
        embeddings = []
        has_gemini = settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your_gemini_api_key_here"
        
        if has_gemini:
            try:
                genai.configure(api_key=settings.GEMINI_API_KEY)
                for chunk in chunks:
                    response = genai.embed_content(
                        model="models/text-embedding-004",
                        content=chunk,
                        task_type="retrieval_document"
                    )
                    embeddings.append(response['embedding'])
                embeddings_arr = np.array(embeddings, dtype=np.float32)
                self.doc_store[session_id] = {
                    "doc_name": doc_name,
                    "chunks": chunks,
                    "embeddings": embeddings_arr,
                    "use_local": False
                }
                print(f"VectorStore: Ingested {doc_name} using Gemini embeddings.")
                return
            except Exception as e:
                print(f"VectorStore: Document embedding failed ({e}). Using local fallback.")
                
        doc_vocab_data = self._compute_doc_local_embeddings(chunks)
        self.doc_store[session_id] = {
            "doc_name": doc_name,
            "chunks": chunks,
            "embeddings": doc_vocab_data["embeddings"],
            "vocab_idx": doc_vocab_data["vocab_idx"],
            "idf": doc_vocab_data["idf"],
            "vocab_len": doc_vocab_data["vocab_len"],
            "use_local": True
        }
        print(f"VectorStore: Ingested {doc_name} using local TF-IDF.")

    def _compute_doc_local_embeddings(self, chunks: List[str]) -> Dict[str, Any]:
        tokenized_docs = [self._get_tokens(c) for c in chunks]
        vocab = set()
        for doc in tokenized_docs:
            vocab.update(doc)
        vocab = sorted(list(vocab))
        vocab_idx = {word: i for i, word in enumerate(vocab)}
        
        num_docs = len(chunks)
        df = np.zeros(len(vocab))
        for doc in tokenized_docs:
            unique_words = set(doc)
            for w in unique_words:
                df[vocab_idx[w]] += 1
                
        idf = np.log((num_docs + 1) / (df + 1)) + 1
        vectors = np.zeros((num_docs, len(vocab)), dtype=np.float32)
        for i, doc in enumerate(tokenized_docs):
            if not doc:
                continue
            for w in doc:
                vectors[i, vocab_idx[w]] += 1
            norm = np.linalg.norm(vectors[i])
            if norm > 0:
                vectors[i] = (vectors[i] / norm) * idf
                
        return {
            "embeddings": vectors,
            "vocab_idx": vocab_idx,
            "idf": idf,
            "vocab_len": len(vocab)
        }

    def search_document(self, session_id: str, query: str, top_k: int = 3) -> str:
        if session_id not in self.doc_store:
            return ""
            
        doc_info = self.doc_store[session_id]
        chunks = doc_info["chunks"]
        embeddings = doc_info["embeddings"]
        use_local = doc_info["use_local"]
        
        query_vector = None
        has_gemini = settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your_gemini_api_key_here"
        
        if not use_local and has_gemini:
            try:
                genai.configure(api_key=settings.GEMINI_API_KEY)
                response = genai.embed_content(
                    model="models/text-embedding-004",
                    content=query,
                    task_type="retrieval_query"
                )
                query_vector = np.array(response['embedding'], dtype=np.float32)
            except Exception:
                pass
                
        if query_vector is None:
            tokens = self._get_tokens(query)
            vocab_len = doc_info["vocab_len"]
            vocab_idx = doc_info["vocab_idx"]
            idf = doc_info["idf"]
            
            query_vector = np.zeros(vocab_len, dtype=np.float32)
            for w in tokens:
                if w in vocab_idx:
                    query_vector[vocab_idx[w]] += 1
            query_vector = query_vector * idf
            norm = np.linalg.norm(query_vector)
            if norm > 0:
                query_vector = query_vector / norm
                
        # Cosine Similarity
        norms = np.linalg.norm(embeddings, axis=1) * np.linalg.norm(query_vector)
        norms[norms == 0] = 1.0
        similarities = np.dot(embeddings, query_vector) / norms
        
        top_indices = np.argsort(similarities)[::-1][:top_k]
        matched_chunks = []
        for idx in top_indices:
            if similarities[idx] > 0.05:
                matched_chunks.append(chunks[idx])
                
        return "\n\n".join(matched_chunks)

vector_store = VectorStore()
