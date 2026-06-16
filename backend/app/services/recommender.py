import re
from typing import Dict, Any, List, Optional

class RecommenderEngine:
    def __init__(self):
        self.keyword_specialist_map = {
            r"\b(heart|chest pain|angina|palpitation|cardiac|coronary)\b": "Cardiologist",
            r"\b(skin|rash|itch|eczema|acne|dermatitis|psoriasis|bump|hives)\b": "Dermatologist",
            r"\b(kidney|stone|renal|urine|urinary|dysuria|groin pain)\b": "Nephrologist / Urologist",
            r"\b(brain|stroke|seizure|paralysis|migraine|neuropathy|dizzy|headache)\b": "Neurologist",
            r"\b(stomach|vomit|diarrhea|nausea|ulcer|peptic|acid|bloating|bowel|gut|gastric)\b": "Gastroenterologist",
            r"\b(depress|anxiet|suicid|mental|psych|hallucinat|bipolar|insomnia|mood)\b": "Psychiatrist / Clinical Psychologist",
            r"\b(lung|breath|cough|asthma|wheez|shortness of breath|bronchitis|sputum)\b": "Pulmonologist",
            r"\b(joint|arthrit|gout|rheum|bone|fracture|muscle pain|stiff)\b": "Rheumatologist / Orthopedist",
            r"\b(fever|infect|infectious|malaria|tb|tuberculosis|virus|bacterial|sepsis|parasite)\b": "Infectious Disease Specialist",
            r"\b(thyroid|diabetes|hormone|endocrine|insulin|pancreas)\b": "Endocrinologist",
            r"\b(cancer|tumor|chemo|oncolog)\b": "Oncologist",
            r"\b(child|pediatric|baby|infant)\b": "Pediatrician",
            r"\b(pregnant|pregnancy|gynecology|obstetrics|delivery)\b": "Gynecologist / Obstetrician"
        }
        
        self.notable_discoveries = [
            {
                "keywords": ["antibiotic", "penicillin", "infection", "bacteria", "sepsis"],
                "researcher": "Sir Alexander Fleming",
                "discovery": "Discovered penicillin in 1928, the world's first effective broad-spectrum antibiotic, which revolutionized infectious disease treatment and saved countless lives."
            },
            {
                "keywords": ["vaccine", "immunization", "smallpox", "cowpox"],
                "researcher": "Edward Jenner",
                "discovery": "Pioneered the smallpox vaccine in 1796, establishing the field of vaccinology. Smallpox became the first human disease to be completely eradicated globally in 1980."
            },
            {
                "keywords": ["polio", "paralysis", "infantile paralysis"],
                "researcher": "Jonas Salk",
                "discovery": "Developed the first successful inactivated polio vaccine (IPV) in 1955. Salk chose not to patent the vaccine, prioritizing public distribution over financial gain."
            },
            {
                "keywords": ["dna", "gene", "genetic", "chromosome"],
                "researcher": "James Watson, Francis Crick, and Rosalind Franklin",
                "discovery": "Identified the double-helix molecular structure of DNA in 1953, unlocking the field of molecular biology and genetic mapping."
            },
            {
                "keywords": ["x-ray", "radiation", "imaging", "scan"],
                "researcher": "Wilhelm Röntgen",
                "discovery": "Discovered X-rays in 1895, earning the first Nobel Prize in Physics in 1901. This discovery enabled non-invasive visualization of internal human anatomy."
            },
            {
                "keywords": ["hand wash", "hygiene", "septic", "disinfect", "childbed fever"],
                "researcher": "Ignaz Semmelweis",
                "discovery": "Discovered in 1847 that hand disinfection dramatically reduced childbed fever mortality rates in obstetrical clinics, laying the groundwork for modern antiseptic procedures."
            }
        ]

    def recommend_specialist(self, query: str, matched_kb_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        specialists = set()
        history_snippets = []
        
        # 1. Pull from RAG matches
        for item in matched_kb_items:
            if item.get("score", 0) > 0.35:
                if "specialist" in item:
                    specialists.add(item["specialist"])
                if "history" in item:
                    history_snippets.append(f"Regarding {item['name']}: {item['history']}")
        
        # 2. Keyword scan fallback
        if not specialists:
            query_lower = query.lower()
            for pattern, specialist in self.keyword_specialist_map.items():
                if re.search(pattern, query_lower):
                    specialists.add(specialist)
                    
        if not specialists:
            specialists.add("General Physician / Primary Care Provider")
            
        # 3. Breakthrough connections
        query_lower = query.lower()
        for discovery in self.notable_discoveries:
            for keyword in discovery["keywords"]:
                if keyword in query_lower:
                    history_snippets.append(
                        f"**Notable Historical Reference:** {discovery['researcher']} {discovery['discovery']}"
                    )
                    break
                    
        return {
            "suggested_specialists": list(specialists),
            "historical_context": history_snippets
        }

recommender_engine = RecommenderEngine()
