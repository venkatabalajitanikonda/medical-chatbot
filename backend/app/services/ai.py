import os
import json
import re
from typing import List, Dict, Any, Tuple, Optional
import google.generativeai as genai
from openai import OpenAI
from app.config import settings
from app.services.vector_store import vector_store
from app.services.safety import safety_filter
from app.services.recommender import recommender_engine

class AIService:
    def __init__(self):
        self.client_openai = None
        self.setup_clients()
        
    def setup_clients(self):
        if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your_gemini_api_key_here":
            genai.configure(api_key=settings.GEMINI_API_KEY)
            print("AIService: Gemini API client initialized.")
        if settings.OPENAI_API_KEY:
            self.client_openai = OpenAI(api_key=settings.OPENAI_API_KEY)
            print("AIService: OpenAI API client initialized.")

    def classify_intent_local(self, query: str, history: List[Dict[str, str]], doc_name: Optional[str] = None) -> str:
        query_lower = query.strip().lower()
        
        # 1. Document Query
        if doc_name or re.search(r"\b(document|report|file|prescription|pdf|docx|txt|csv|analyze this|read this)\b", query_lower):
            return "document_query"
                
        # 2. Emergency Query
        emergency_keywords = [
            r"\bchest pain\b", r"\bdifficulty breathing\b", r"\bshortness of breath\b", 
            r"\bstroke\b", r"\bface droop\b", r"\barm weakness\b", r"\bspeech difficulty\b",
            r"\bsevere allergic\b", r"\banaphylaxis\b", r"\bsevere bleeding\b", 
            r"\bgushing blood\b", r"\bloss of consciousness\b", r"\bunconscious\b", 
            r"\bpoison\b", r"\boverdose\b", r"\bwant to die\b", r"\bsuicide\b"
        ]
        if any(re.search(kw, query_lower) for kw in emergency_keywords):
            return "emergency"
            
        # 3. Greeting
        greetings = [
            r"^hi$", r"^hello$", r"^hey$", r"^greetings$", r"^good morning$", 
            r"^good afternoon$", r"^good evening$", r"^namaste$", r"^hola$"
        ]
        if any(re.search(kw, query_lower) for kw in greetings) or query_lower in ["hi", "hii", "hello", "hey"]:
            return "greeting"
            
        # 4. Follow-up Query
        followup_keywords = [
            r"\bcan children take\b", r"\bpregnancy safety\b", r"\bsafe in pregnancy\b", 
            r"\bcan i take this\b", r"\bside effects of this\b", r"\bwhat about\b", r"\bhow to take it\b"
        ]
        is_followup = any(re.search(kw, query_lower) for kw in followup_keywords)
        if is_followup:
            return "follow_up"
        if history:
            last_assistant_msg = next((msg for msg in reversed(history) if msg["role"] == "assistant"), None)
            if last_assistant_msg:
                if re.search(r"\b(it|this|that|these|they|them|he|she|him|her|side effects|children|child|pregnant|elderly)\b", query_lower) and len(query_lower.split()) < 8:
                    return "follow_up"

        # 5. Medicine Information Query
        medicine_keywords = [
            r"\btablet\b", r"\bmedicine\b", r"\bdrug\b", r"\bpill\b", r"\bcapsule\b", 
            r"\bsyrup\b", r"\binjection\b", r"\bpain killer\b", r"\bpainkiller\b", 
            r"\banalgesic\b", r"\bantibiotic\b", r"\bparacetamol\b", r"\bibuprofen\b", 
            r"\baspirin\b", r"\bmetformin\b", r"\blisinopril\b", r"\bamlodipine\b", 
            r"\balbuterol\b", r"\bpaxlovid\b", r"\bclopidogrel\b", r"\bsertraline\b", 
            r"\bceftriaxone\b", r"\bside effect\b", r"\bside-effect\b", r"\bdosage\b", 
            r"\bdose\b", r"\buses of\b", r"\bwhat is (paracetamol|ibuprofen|aspirin|metformin|lisinopril|amlodipine|albuterol|sertraline|colchicine|allopurinol|omeprazole)\b",
            r"\bbest tablet\b", r"\bwhich tablet\b", r"\buses\b", r"\bside effects\b"
        ]
        if any(re.search(kw, query_lower) for kw in medicine_keywords):
            return "medicine_info"
            
        # 6. Disease Information Query
        disease_info_patterns = [
            r"\bwhat is (malaria|tuberculosis|tb|diabetes|hypertension|asthma|covid|appendicitis|eczema|dermatitis|migraine|depression|gout|meningitis|hepatitis|anemia|dehydration|food poisoning|stroke|heart attack|dengue)\b",
            r"\bexplain (malaria|tuberculosis|tb|diabetes|hypertension|asthma|covid|appendicitis|eczema|dermatitis|migraine|depression|gout|meningitis|hepatitis|anemia|dehydration|food poisoning|stroke|heart attack|dengue)\b",
            r"\bcauses of (malaria|tuberculosis|tb|diabetes|hypertension|asthma|covid|appendicitis|eczema|dermatitis|migraine|depression|gout|meningitis|hepatitis|anemia|dehydration|food poisoning|stroke|heart attack|dengue)\b",
            r"\bcomplications of\b"
        ]
        if any(re.search(kw, query_lower) for kw in disease_info_patterns):
            return "disease_info"

        # 7. Symptom Query
        symptom_keywords = [
            r"\bhave\b", r"\bsuffering\b", r"\bfeeling\b", r"\bpain\b", r"\bfever\b", r"\bcough\b", 
            r"\bsore throat\b", r"\brash\b", r"\bvomiting\b", r"\bnausea\b", r"\bchills\b", r"\bdiarrhea\b", 
            r"\bdizzy\b", r"\bache\b", r"\baches\b", r"\bsymptom\b"
        ]
        if any(re.search(kw, query_lower) for kw in symptom_keywords):
            return "symptom_query"

        # 8. General Knowledge
        return "general_knowledge"

    def classify_intent(self, query: str, history: List[Dict[str, str]], doc_name: Optional[str] = None) -> str:
        has_gemini = settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your_gemini_api_key_here"
        if has_gemini:
            try:
                model = genai.GenerativeModel("gemini-1.5-flash")
                prompt = (
                    "You are an intent classifier for a clinical decision support system.\n"
                    "Classify the user's query into exactly one of these categories:\n"
                    "1. 'greeting' - Conversational greetings like hi, hello, how are you.\n"
                    "2. 'general_knowledge' - Queries about programming, math, history, science, geography.\n"
                    "3. 'medicine_info' - Generic drug queries, tablet names, uses, side effects, dosage strength (e.g. 'Pain killer tablet', 'uses of paracetamol', 'what is ibuprofen').\n"
                    "4. 'symptom_query' - Presenting symptoms or patient complaints (e.g. 'I have a fever and body pain', 'cough and sore throat').\n"
                    "5. 'disease_info' - Explaining a disease definition, causes, symptoms, diagnosis, treatment (e.g. 'What is diabetes?', 'Explain dengue').\n"
                    "6. 'emergency' - Acute life-threatening emergencies (e.g. chest pain, difficulty breathing, stroke, severe bleeding, loss of consciousness).\n"
                    "7. 'follow_up' - Queries that reference previous context or ask clarifying follow-ups (e.g. 'Can children take this?', 'What are the side effects?', 'How to take it').\n"
                    "8. 'document_query' - Queries asking to analyze, read or explain an uploaded document/report/file.\n\n"
                    f"Conversation History: {json.dumps(history[-3:]) if history else 'None'}\n"
                    f"Uploaded Document: {doc_name or 'None'}\n"
                    f"User Query: \"{query}\"\n\n"
                    "Respond with ONLY the category name in lowercase (e.g. 'symptom_query' or 'medicine_info')."
                )
                response = model.generate_content(prompt)
                intent = response.text.strip().lower()
                intent = intent.replace("'", "").replace("\"", "").strip()
                if intent in ["greeting", "general_knowledge", "medicine_info", "symptom_query", "disease_info", "emergency", "follow_up", "document_query"]:
                    return intent
            except Exception as e:
                print(f"AIService: Gemini intent classification failed ({e}). Trying local...")

        if self.client_openai:
            try:
                prompt = (
                    "Classify the user's query into exactly one of: 'greeting', 'general_knowledge', 'medicine_info', "
                    "'symptom_query', 'disease_info', 'emergency', 'follow_up', 'document_query'.\n"
                    f"Query: \"{query}\"\nCategory:"
                )
                response = self.client_openai.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.0,
                    max_tokens=10
                )
                intent = response.choices[0].message.content.strip().lower()
                intent = intent.replace("'", "").replace("\"", "").strip()
                if intent in ["greeting", "general_knowledge", "medicine_info", "symptom_query", "disease_info", "emergency", "follow_up", "document_query"]:
                    return intent
            except Exception as e:
                print(f"AIService: OpenAI intent classification failed ({e}).")

        # Fallback to local regex classifier
        return self.classify_intent_local(query, history, doc_name)

    def generate_response(
        self, 
        query: str, 
        history: List[Dict[str, str]], 
        session_id: str,
        doc_name: Optional[str] = None
    ) -> Tuple[str, str, Optional[Dict[str, Any]]]:
        # 1. Classify Intent
        intent = self.classify_intent(query, history, doc_name)
        print(f"AIService: Query classified as intent '{intent}'")

        # 2. Map Intent to Front-end Domain Styling
        domain = "general"
        if intent in ["medicine_info", "symptom_query", "disease_info", "emergency", "follow_up"]:
            domain = "medical"
        elif intent == "general_knowledge":
            query_clean = re.sub(r'[^\w\s\+]', ' ', query.strip().lower())
            programming_keywords = ["code", "program", "python", "javascript", "html", "css", "c++", "java", "sql", "git", "function", "class", "compile", "syntax", "array", "loops", "object", "api", "database", "quicksort", "fibonacci", "binary search", "sort"]
            education_keywords = ["learn", "teach", "science", "math", "history", "geography", "who is", "explain", "study", "atom", "robert koch", "alexander fleming", "jonas salk", "ronald ross"]
            if any(f" {kw} " in f" {query_clean} " or query_clean.startswith(kw) or query_clean.endswith(kw) for kw in programming_keywords):
                domain = "programming"
            elif any(f" {kw} " in f" {query_clean} " or query_clean.startswith(kw) or query_clean.endswith(kw) for kw in education_keywords):
                domain = "education"
        elif intent == "document_query":
            domain = "medical" if any(kw in query.lower() for kw in ["fever", "pain", "cough", "symptom", "medicine", "pill", "report"]) else "general"

        # 3. Handle Emergencies first (double safety check)
        is_emergency, emergency_guidance = safety_filter.check_emergency(query)
        if is_emergency or intent == "emergency":
            emergency_warnings = (
                "🚨 Seek urgent medical attention immediately.\n"
                "🚨 Contact emergency services.\n"
                "🚨 Do not rely solely on AI advice."
            )
            if emergency_guidance:
                if "Seek urgent medical attention immediately" not in emergency_guidance:
                    response_text = emergency_warnings + "\n\n" + emergency_guidance
                else:
                    response_text = emergency_guidance
            else:
                response_text = emergency_warnings
                
            if not response_text.endswith(safety_filter.get_medical_disclaimer()):
                response_text += safety_filter.get_medical_disclaimer()
                
            return response_text, "medical", {
                "suggested_specialists": ["Emergency Medicine Specialist"],
                "historical_context": ["Immediate Emergency Protocol activated."]
            }

        # 4. RAG search
        rag_context = ""
        matched_kb_items = []
        
        if doc_name:
            rag_context = vector_store.search_document(session_id, query)
            print(f"AIService: Retrieved context from document '{doc_name}'")
        elif intent in ["symptom_query", "medicine_info", "disease_info"]:
            matched_kb_items = vector_store.search_kb(query, top_k=3)
            if matched_kb_items:
                rag_context = "Use the following verified medical knowledge base entries for your response:\n"
                for item in matched_kb_items:
                    meds_str = ", ".join(item.get("medications", []))
                    rag_context += (
                        f"- Disease: {item['name']}. Symptoms: {', '.join(item['symptoms'])}. "
                        f"Specific Medications: {meds_str}. "
                        f"Treatments: {', '.join(item['treatments'])}. Precautions: {', '.join(item['precautions'])}. "
                        f"History: {item.get('history', '')}\n"
                    )
                print(f"AIService: Medical RAG matched {len(matched_kb_items)} items.")

        # 5. Expert Recommendations (only for symptom query)
        expert_recommendation = None
        if intent == "symptom_query":
            expert_recommendation = recommender_engine.recommend_specialist(query, matched_kb_items)

        # 6. Build prompt and system instructions based on intent
        system_prompt = self._build_intent_system_prompt(intent, doc_name, rag_context)
        
        messages = [{"role": "system", "content": system_prompt}]
        for msg in history[-8:]:
            messages.append({"role": msg["role"], "content": msg["content"]})
        messages.append({"role": "user", "content": query})
        
        response_text = ""
        has_gemini = settings.GEMINI_API_KEY and settings.GEMINI_API_KEY != "your_gemini_api_key_here"
        
        if has_gemini:
            try:
                model = genai.GenerativeModel(
                    model_name="gemini-1.5-flash",
                    system_instruction=system_prompt
                )
                chat_history = []
                for msg in history[-8:]:
                    role = "user" if msg["role"] == "user" else "model"
                    chat_history.append({"role": role, "parts": [msg["content"]]})
                
                chat = model.start_chat(history=chat_history)
                response = chat.send_message(query)
                response_text = response.text
            except Exception as e:
                print(f"AIService: Gemini generation failed ({e}). Trying OpenAI...")
                
        if not response_text and self.client_openai:
            try:
                response = self.client_openai.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=messages,
                    temperature=0.7
                )
                response_text = response.choices[0].message.content
            except Exception as e:
                print(f"AIService: OpenAI generation failed ({e}).")

        # 7. Fallback offline response if no API keys worked
        if not response_text:
            response_text = self._generate_intent_fallback(query, intent, matched_kb_items, doc_name)

        # 8. Append medical disclaimers if medical
        if domain == "medical":
            if not response_text.endswith(safety_filter.get_medical_disclaimer()):
                response_text += safety_filter.get_medical_disclaimer()

        return response_text, domain, expert_recommendation

    def _build_intent_system_prompt(self, intent: str, doc_name: Optional[str], rag_context: str) -> str:
        base_prompt = (
            "You are 'MedGPT AI', a highly intelligent, empathetic, multi-domain conversational AI assistant.\n"
            "Always follow these instructions:\n"
            "1. Be helpful, clear, precise, and polite.\n"
            "2. Keep your formatting modern and structured using Markdown.\n"
            "3. Answer in the language the user asks you (e.g. English, Telugu, Hindi).\n"
            "4. Never reply with 'I don't know' or 'I have no idea'. If information is insufficient, ask follow-up questions or explain uncertainty.\n"
        )
        
        if intent == "greeting":
            base_prompt += (
                "\n[GREETING MODE]\n"
                "Greet the user professionally as a medical support assistant. Keep it friendly and concise. Ask how you can assist them."
            )
        elif intent == "general_knowledge":
            base_prompt += (
                "\n[GENERAL KNOWLEDGE MODE]\n"
                "Provide accurate, clear, and structured educational or technical explanations. "
                "If programming code is requested, write clean, well-commented, and efficient code snippets in Markdown."
            )
        elif intent == "medicine_info":
            base_prompt += (
                "\n[MEDICINE INFORMATION MODE]\n"
                "You are acting as a Clinical Decision Support System (CDSS) for healthcare providers.\n"
                "Provide detailed information about generic drugs, tablet names, drug classes, uses, and side effects.\n"
                "**STRICT CLINICAL SAFETY RULES**:\n"
                "- DO NOT predict diseases or generate patient diagnoses.\n"
                "- DO NOT recommend antivirals unless explicitly asked by the clinician.\n"
                "- DO NOT hallucinate symptoms or assume conditions without evidence.\n"
                "- Structure your response with:\n"
                "  * Medicine Name / Category\n"
                "  * Standard Clinical Uses\n"
                "  * Common Side Effects\n"
                "  * Key Contraindications & Warnings\n"
                "  * When to Consult a Specialist / Physician\n"
                "- Conclude by asking follow-up questions to clarify intent (e.g., pain location, severity, duration).\n"
                f"Knowledge Base Context:\n{rag_context}\n"
            )
        elif intent == "symptom_query":
            base_prompt += (
                "\n[SYMPTOM ANALYSIS MODE]\n"
                "You are acting as a Clinical Decision Support System (CDSS) for licensed physicians.\n"
                "Process the user's symptoms with clinical rigor:\n"
                "1. Extract presenting symptoms.\n"
                "2. Determine severity levels.\n"
                "3. List ranked possible causes / differential conditions.\n"
                "   * **CRITICAL**: You must explicitly label this list with: 'Possible causes only. This is not a confirmed diagnosis.' Never present conditions as definitive.\n"
                "4. Suggest non-pharmacological supportive care.\n"
                "5. Recommend appropriate specialists.\n"
                "6. List safety advisories & warnings.\n"
                f"Knowledge Base Context:\n{rag_context}\n"
            )
        elif intent == "disease_info":
            base_prompt += (
                "\n[DISEASE KNOWLEDGE MODE]\n"
                "Provide comprehensive educational information about a specific disease.\n"
                "Structure your response with:\n"
                "  * Definition\n"
                "  * Causes & Etiology\n"
                "  * Standard Symptoms\n"
                "  * Diagnostic Methods\n"
                "  * Standard Treatment Approaches\n"
                "  * Prevention Measures\n"
                "  * Potential Complications\n"
                "**STRICT RULE**: Do NOT extract symptoms from the user query or generate a diagnosis for the patient.\n"
                f"Knowledge Base Context:\n{rag_context}\n"
            )
        elif intent == "emergency":
            base_prompt += (
                "\n[EMERGENCY PROTOCOL MODE]\n"
                "🚨 CRITICAL EMERGENCY protocol has been triggered due to life-threatening symptoms.\n"
                "- Immediately advise the user to seek urgent medical attention, dial emergency services (e.g., 911 or 108), and go to the nearest emergency department.\n"
                "- Do NOT suggest specific medications or dosing before displaying the emergency advisory."
            )
        elif intent == "follow_up":
            base_prompt += (
                "\n[FOLLOW-UP CONVERSATION MODE]\n"
                "You are answering a follow-up question. Leverage the conversation history and previous context to answer accurately. Maintain clinical safety."
            )
        elif intent == "document_query":
            base_prompt += (
                f"\n[DOCUMENT ANALYSIS MODE]\n"
                f"The user has uploaded a document named '{doc_name}'. Below is the extracted context from the document. "
                "You must base your answer primarily on this context. If the document does not contain the answer, "
                "inform the user but offer related general knowledge or next-step advice.\n"
                f"Document Context:\n{rag_context}\n"
            )
            
        return base_prompt

    def _generate_intent_fallback(
        self, 
        query: str, 
        intent: str, 
        matched_kb_items: List[Dict[str, Any]],
        doc_name: Optional[str]
    ) -> str:
        query_lower = query.strip().lower()
        
        if intent == "document_query" and doc_name:
            return (
                f"### Offline Document Helper 📄\n\n"
                f"I am operating in offline mode and cannot process the document **'{doc_name}'** using remote neural networks.\n\n"
                "**To enable advanced analysis:**\n"
                "1. Configure a valid `GEMINI_API_KEY` in the `backend/.env` file.\n"
                "2. Verify internet connectivity."
            )
            
        if intent == "greeting":
            return "Hello! I am MedGPT, your Clinical Decision Support System. How can I assist you in your clinical practice today?"
            
        if intent == "emergency":
            return (
                "🚨 **Seek urgent medical attention immediately.**\n"
                "🚨 **Please contact emergency services (like 911 or 108) or proceed to the nearest emergency department.**\n"
                "🚨 **Do not rely on AI advice for acute or life-threatening symptoms.**"
            )

        if intent == "medicine_info":
            matched_painkiller = any(w in query_lower for w in ["pain killer", "painkiller", "analgesic", "headache", "body pain", "ache"])
            
            if matched_painkiller:
                return (
                    "### Medicine Information: Analgesics (Pain Killers) 💊\n\n"
                    "Common generic pain relief medicines include:\n\n"
                    "- **Paracetamol (Acetaminophen)** – Used for fever, headache, and body pain.\n"
                    "- **Ibuprofen (NSAID)** – Used for pain and inflammation.\n"
                    "- **Diclofenac (NSAID)** – Used for joint and muscle pain.\n\n"
                    "Please tell me:\n\n"
                    "1. What type of pain do you have?\n"
                    "2. How severe is it?\n"
                    "3. How long have you had it?\n\n"
                    "*No diagnosis should be generated.*"
                )
            
            if matched_kb_items:
                best_match = matched_kb_items[0]
                meds_str = ", ".join(best_match.get("medications", []))
                return (
                    f"### Medicine Information: Treatments for {best_match['name']} 💊\n\n"
                    f"**💊 First-Line/Second-Line Medications:**\n"
                    f"Typical medications registered for this condition include: **{meds_str}**.\n\n"
                    f"**📏 Recommended Clinical Regimen:**\n"
                    f"{best_match.get('dosage_regimen', 'Consult local pharmaceutical guidelines.')}\n\n"
                    f"**🚫 Contraindications & Warnings:**\n"
                    f"{best_match.get('contraindications', 'Verify renal, hepatic function and patient hypersensitivities.')}\n\n"
                    f"**🤰 FDA Pregnancy Safety Category:**\n"
                    f"{best_match.get('pregnancy_category', 'Category C.')}\n\n"
                    f"**⚠️ Clinician Notice:** Always review liver enzymes, creatinine clearance, and patient drug history before prescribing."
                )
                
            return (
                "### Medicine Information Portal (Local Mode) 💊\n\n"
                "Enter a generic medicine name (e.g., *Paracetamol*, *Metformin*, *Lisinopril*) to view uses, dosing, and contraindications.\n\n"
                "**Clinical Warnings:**\n"
                "- Verify patient allergies and drug-drug interactions.\n"
                "- Adjust dosages in cases of renal (eGFR < 30) or hepatic dysfunction."
            )

        if intent == "symptom_query":
            if matched_kb_items:
                best_match = matched_kb_items[0]
                response = (
                    f"### Clinical Decision Support Advisory 🩺\n\n"
                    f"**⚠️ Extracted Symptoms:**\n"
                )
                for sym in best_match["symptoms"]:
                    response += f"- {sym.capitalize()}\n"
                
                response += (
                    f"\n**📋 Potential Diagnosis:**\n"
                    f"1. **{best_match['name']}** (Confidence: Moderate-to-High)\n"
                )
                if len(matched_kb_items) > 1:
                    response += f"2. **{matched_kb_items[1]['name']}** (Confidence: Low-to-Moderate)\n"
                
                response += "\n*Possible causes only. This is not a confirmed diagnosis.*\n"
                
                response += f"\n**🔬 Supportive Care / Non-Pharmacological Management:**\n"
                for trt in best_match.get("treatments", []):
                    if "antibiotic" not in trt.lower() and "medication" not in trt.lower():
                        response += f"- {trt}\n"
                response += "- Bed rest, adequate hydration, and close monitoring.\n"
                
                response += f"\n**👨‍⚕️ Suggested Specialist Referral:**\n"
                response += f"- {best_match.get('specialist', 'General Physician')}\n"
                
                response += f"\n**🛡️ Safety Advisories:**\n"
                for pre in best_match.get("precautions", []):
                    response += f"- {pre}\n"
                    
                return response

            return (
                "### Symptom Assessment Advisory (Local Mode) 🩺\n\n"
                "I am running locally. To obtain a ranked list of possible causes, please query specific symptoms like *fever*, *cough*, *chest pain*, *rash*, or *joint pain*.\n\n"
                "*Notice: Information provided is for educational reference. The attending physician retains sole diagnostic responsibility.*"
            )

        if intent == "disease_info":
            if matched_kb_items:
                best_match = matched_kb_items[0]
                sympts_str = ", ".join(best_match.get("symptoms", []))
                meds_str = ", ".join(best_match.get("medications", []))
                treats_str = ", ".join(best_match.get("treatments", []))
                precs_str = ", ".join(best_match.get("precautions", []))
                
                return (
                    f"### Disease Profile: {best_match['name']} 📚\n\n"
                    f"**📋 Definition & Overview:**\n"
                    f"{best_match.get('description', 'An indexed condition in the local medical database.')}\n\n"
                    f"**⚡ Etiology & Causes:**\n"
                    f"{best_match.get('history', 'Bacterial/viral pathogen or metabolic/cardiovascular disease pathways.')}\n\n"
                    f"**⚠️ Clinical Symptoms:**\n"
                    f"Symptoms commonly include: {sympts_str}.\n\n"
                    f"**🔬 Diagnostic Framework:**\n"
                    f"Differential analysis, history taking, and target lab tests matching the specialty: {best_match.get('specialist', 'Internal Medicine')}.\n\n"
                    f"**💊 Treatment Guidelines:**\n"
                    f"Standard treatments include: {treats_str}.\n"
                    f"Recommended pharmaceutical drugs: {meds_str}.\n\n"
                    f"**🛡️ Prevention & Precautions:**\n"
                    f"Precautionary strategies include: {precs_str}.\n\n"
                    f"**🚨 Complications:**\n"
                    f"Severe progression if untreated can lead to systemic organ strain or emergency events."
                )
            return (
                "### Disease Information Library (Local Mode) 📚\n\n"
                "Please search for a specific disease (e.g., *Malaria*, *Diabetes Mellitus*, *Gout*, *Hypertension*) to view full etiology, clinical guidelines, and prevention details."
            )

        if intent == "follow_up":
            return (
                "### Clinical Follow-Up 💬\n\n"
                "As I am operating in offline local mode, my access to multi-turn contextual history is limited.\n\n"
                "**To continue your assessment:**\n"
                "- Please specify the exact medication or symptom query in full.\n"
                "- Configure a `GEMINI_API_KEY` to unlock conversational memory capabilities."
            )
            
        return self._generate_general_fallback(query, query_lower)

    def _generate_general_fallback(self, query: str, query_lower: str) -> str:
        # Greetings & Introductions
        capability_keywords = [
            "can you", "what can you", "what are you able to", "how do you", "why are you", 
            "what is this", "help", "queries", "questions", "answer", "diagnose"
        ]
        
        if any(w in query_lower for w in capability_keywords):
            return (
                "### What I Can Do 🩺💻\n\n"
                "Yes, I can absolutely answer your queries! I am **MedGPT AI**, a conversational assistant.\n\n"
                "Currently, I am running in **Local Mode** on your system. This means I can resolve queries in these areas:\n"
                "- **🩺 Clinical Symptom Diagnosis**: Search symptoms like *fever*, *cough*, *joint pain*, or *headache* to receive specific medication recommendations.\n"
                "- **💻 Coding & Algorithms**: Ask me to write algorithms like *quicksort*, *fibonacci*, or *html layouts*.\n"
                "- **📚 Educational Sciences**: Ask me about the *atomic structure* or *penicillin breakthrough*.\n\n"
                "*To ask any open-ended question outside of these local templates, please configure your Gemini API Key in the `backend/.env` file.*"
            )

        # Programming Queries
        if "quicksort" in query_lower or "sort" in query_lower:
            return (
                "### Python Quicksort Algorithm 💻\n\n"
                "Here is a clean implementation of the **Quicksort** algorithm in Python:\n\n"
                "```python\n"
                "def quicksort(arr):\n"
                "    if len(arr) <= 1:\n"
                "        return arr\n"
                "    pivot = arr[len(arr) // 2]\n"
                "    left = [x for x in arr if x < pivot]\n"
                "    middle = [x for x in arr if x == pivot]\n"
                "    right = [x for x in arr if x > pivot]\n"
                "    return quicksort(left) + middle + quicksort(right)\n\n"
                "# Example execution:\n"
                "numbers = [3, 6, 8, 10, 1, 2, 1]\n"
                "print(\"Sorted Array:\", quicksort(numbers))\n"
                "```\n\n"
                "**Complexity:**\n"
                "- **Average Time**: \\(O(n \\log n)\\)\n"
                "- **Space Complexity**: \\(O(n)\\)"
            )
        elif "fibonacci" in query_lower:
            return (
                "### Fibonacci Sequence in Python 💻\n\n"
                "Here is an efficient implementation using memoization to prevent repeating computations:\n\n"
                "```python\n"
                "def fibonacci(n, memo={}):\n"
                "    if n in memo: return memo[n]\n"
                "    if n <= 1: return n\n"
                "    memo[n] = fibonacci(n-1, memo) + fibonacci(n-2, memo)\n"
                "    return memo[n]\n\n"
                "# Print the first 10 terms:\n"
                "print([fibonacci(i) for i in range(10)])\n"
                "```"
            )
        elif "html" in query_lower:
            return (
                "### Standard HTML5 Boilerplate Page 🌐\n\n"
                "Here is a clean template for a responsive HTML5 webpage:\n\n"
                "```html\n"
                "<!DOCTYPE html>\n"
                "<html lang=\"en\">\n"
                "<head>\n"
                "    <meta charset=\"UTF-8\">\n"
                "    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n"
                "    <title>Responsive Web App</title>\n"
                "</head>\n"
                "<body>\n"
                "    <h1>Welcome to MedGPT</h1>\n"
                "    <p>This is a markup skeleton ready for styling.</p>\n"
                "</body>\n"
                "</html>\n"
                "```"
            )

        # Handle Education Queries
        if "atom" in query_lower:
            return (
                "### Atomic Structure (Physics/Chemistry) 🔬\n\n"
                "An **atom** is the basic unit of chemical elements, consisting of a central nucleus surrounded by orbiting electrons.\n\n"
                "**Composition:**\n"
                "1. **Nucleus (Center)**:\n"
                "   - **Protons**: Positively charged (+1) particles.\n"
                "   - **Neutrons**: Electrically neutral (0) particles.\n"
                "2. **Electron Shells (Outer)**:\n"
                "   - **Electrons**: Negatively charged (-1) particles orbiting the nucleus in energy levels.\n\n"
                "**Key Telemetry:**\n"
                "- **Atomic Number**: Number of protons (identifies the element).\n"
                "- **Atomic Mass**: Sum of protons and neutrons."
            )

        return (
            "### MedGPT Conversational Assistant (Local Mode) 🩺\n\n"
            "I'm operating in **Local Mode** because a valid `GEMINI_API_KEY` has not been set in the `backend/.env` file.\n\n"
            "However, you can still search my local clinical database! Try querying one of these keywords:\n\n"
            "1. **🩺 Common Medical Conditions**:\n"
            "   - Type *\"Tuberculosis\"*, *\"Malaria\"*, *\"Diabetes\"*, *\"Hypertension\"*, *\"Asthma\"*, or *\"Eczema\"*\n"
            "2. **🚨 Medical Emergencies**:\n"
            "   - Type *\"Heart Attack\"*, *\"Stroke\"*, *\"Severe Bleeding\"*, or *\"Poisoning\"* for immediate first-aid instructions.\n"
            "3. **💻 Code & Algorithms**:\n"
            "   - Type *\"quicksort\"*, *\"fibonacci\"*, or *\"html boilerplate\"*\n"
            "4. **🔬 Scientific Concepts**:\n"
            "   - Type *\"atom\"* or *\"penicillin discovery\"*\n\n"
            "**Want full, open-ended AI answers?** Please configure your Gemini API Key in the backend `.env` file!"
        )

ai_service = AIService()
