import json
import os

kb_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "medical_kb.json")

clinical_updates = {
    "Tuberculosis (TB)": {
        "dosage_regimen": "Adult: Isoniazid 300mg QD + Rifampin 600mg QD + Pyrazinamide 1500mg QD + Ethambutol 1200mg QD for 2 months, followed by 4 months of Isoniazid + Rifampin. Pediatric: Isoniazid 10-15mg/kg QD, Rifampin 10-20mg/kg QD.",
        "contraindications": "Active acute liver disease, history of severe hypersensitivity to rifamycins, drug-induced hepatitis.",
        "pregnancy_category": "Category C (Preferred regimen still used due to maternal benefit outweighing fetal risks)."
    },
    "Malaria": {
        "dosage_regimen": "Adult: Artemether 80mg / Lumefantrine 480mg (4 tablets) orally BID for 3 days (total 6 doses). Chloroquine 1000mg base stat, then 500mg at 6h, 24h, 48h. Pediatric (weight-based): e.g., 5-15kg: 1 tablet BID for 3 days.",
        "contraindications": "Known QTc interval prolongation, severe hepatic failure, history of cardiac arrhythmia.",
        "pregnancy_category": "Category C (Artemether/Lumefantrine is avoided in 1st trimester; Chloroquine/Clindamycin are preferred)."
    },
    "Diabetes Mellitus": {
        "dosage_regimen": "Adult: Metformin 500mg PO BID initially, titrate to max 2000mg/day. Insulin Glargine: Start 10 units SC daily at bedtime. Pediatric (Type 2, age > 10): Metformin 500mg QD.",
        "contraindications": "Severe renal impairment (eGFR < 30 mL/min/1.73m²), acute or chronic metabolic acidosis (including diabetic ketoacidosis).",
        "pregnancy_category": "Category B (Insulin remains the preferred first-line agent; Metformin is second-line)."
    },
    "Hypertension (High Blood Pressure)": {
        "dosage_regimen": "Adult: Lisinopril 10mg PO QD, range 10-40mg. Amlodipine 5mg PO QD, range 5-10mg. Pediatric: Lisinopril 0.07mg/kg QD (max 5mg initially).",
        "contraindications": "History of angioedema (hereditary or ACE-inhibitor induced), pregnancy, bilateral renal artery stenosis.",
        "pregnancy_category": "Category D (Boxed warning for fetal toxicity: stop immediately upon pregnancy detection)."
    },
    "Asthma": {
        "dosage_regimen": "Adult: Albuterol inhaler 2 puffs inhaled q4-6h PRN bronchospasm. Fluticasone propionate 110mcg (1-2 puffs inhaled BID). Pediatric: Albuterol 1-2 puffs q4-6h PRN.",
        "contraindications": "Hypersensitivity to milk proteins (dry powder inhalers), severe cardiac tachycardia or arrhythmias.",
        "pregnancy_category": "Category C (Maintaining asthma control is critical; inhaled corticosteroids are safe and recommended)."
    },
    "COVID-19": {
        "dosage_regimen": "Adult: Paxlovid (Nirmatrelvir 300mg + Ritonavir 100mg) orally BID for 5 days. Remdesivir 200mg IV day 1, then 100mg IV QD for 3-5 days. Pediatric (weight > 40kg): Same as adult.",
        "contraindications": "Severe renal impairment (eGFR < 30 mL/min), severe hepatic impairment, concurrent use of CYP3A-dependent drugs (e.g., amiodarone, simvastatin).",
        "pregnancy_category": "Category C (Paxlovid recommended if clinical benefits outweigh potential risks)."
    },
    "Appendicitis": {
        "dosage_regimen": "Adult: Cefotaxime 1-2g IV q8h + Metronidazole 500mg IV q8h. Pre-op prophylaxis: Cefoxitin 2g IV single dose. Pediatric: Cefotaxime 100-150mg/kg/day IV divided q8h.",
        "contraindications": "Known hypersensitivity to cephalosporins, penicillins (cross-sensitivity), or nitroimidazoles.",
        "pregnancy_category": "Category B (Antibiotics are safe for surgical prophylaxis)."
    },
    "Atopic Dermatitis (Eczema)": {
        "dosage_regimen": "Adult: Hydrocortisone 1% cream topically BID. Cetirizine 10mg PO QD at night. Pediatric: Hydrocortisone 0.5-1% topically BID (limit face application).",
        "contraindications": "Active cutaneous viral infections (herpes simplex, varicella), untreated fungal or bacterial skin lesions.",
        "pregnancy_category": "Category C (Topical corticosteroids should be used on minimal skin surface area for minimal duration)."
    },
    "Migraine": {
        "dosage_regimen": "Adult: Sumatriptan 50-100mg PO at migraine onset, repeat once after 2 hours if needed (max 200mg/day). Ibuprofen 400mg PO q6h PRN. Pediatric (age > 12): Sumatriptan 10mg nasal spray.",
        "contraindications": "Ischemic coronary artery disease, vasospasm, uncontrolled hypertension, history of stroke/TIA, concurrent MAOI use.",
        "pregnancy_category": "Category C (Sumatriptan should be used only if clearly indicated)."
    },
    "Clinical Depression": {
        "dosage_regimen": "Adult: Sertraline 50mg PO QD, titrate by 25-50mg increments weekly to max 200mg/day. Fluoxetine 20mg PO QD. Pediatric (OCD only): Sertraline 25mg PO QD.",
        "contraindications": "Concurrent use of monoamine oxidase inhibitors (MAOIs), linezolid, pimozide, or within 14 days of stopping MAOIs (risk of Serotonin Syndrome).",
        "pregnancy_category": "Category C (Assess risk of untreated depression; SSRIs at term can cause neonatal adaptation syndrome)."
    },
    "Myocardial Infarction (Heart Attack)": {
        "dosage_regimen": "Adult: Aspirin 325mg non-enteric coated orally, chewed immediately. Nitroglycerin 0.4mg sublingually q5min PRN (max 3 doses). Clopidogrel 300-600mg loading dose PO. Pediatric: Not indicated.",
        "contraindications": "Aspirin: Active GI bleed or severe aspirin hypersensitivity. Nitroglycerin: SBP < 90 mmHg, concurrent PDE-5 inhibitor use (sildenafil < 24h).",
        "pregnancy_category": "Category C (Aspirin is Category D in the third trimester due to premature closure of ductus arteriosus)."
    },
    "Stroke (Cerebrovascular Accident)": {
        "dosage_regimen": "Adult (Thrombolytic): Alteplase (tPA) 0.9mg/kg IV (max 90mg) over 60 mins (10% as bolus over 1 min). Secondary: Aspirin 81mg PO QD. Pediatric: Not indicated.",
        "contraindications": "Active internal bleeding, recent head trauma/stroke (<3 months), plate count < 100,000, BP > 185/110 mmHg, INR > 1.7.",
        "pregnancy_category": "Category C (Alteplase is used in acute stroke when life-saving benefit is clear)."
    },
    "Food Poisoning": {
        "dosage_regimen": "Adult: ORS 1 packet in 1L clean water PO, sip continuously. Ciprofloxacin 500mg PO BID for 3 days (severe traveler's diarrhea). Pediatric: ORS dosed by volume (50-100 mL/kg over 4 hours).",
        "contraindications": "Ciprofloxacin: History of tendonitis/tendon rupture, concurrent tizanidine use.",
        "pregnancy_category": "Category A (ORS) / Category C (Ciprofloxacin: fluoroquinolones are generally avoided in pregnancy)."
    },
    "Dehydration": {
        "dosage_regimen": "Adult: ORS 1-2 liters PO over 4 hours. IV: Normal Saline (0.9% NaCl) 1-2 liters IV bolus as needed. Pediatric: ORS 50-100 mL/kg PO over 4 hours.",
        "contraindications": "Intestinal obstruction (dynamic ileus), intractable vomiting preventing oral intake, severe shock requiring emergency IV fluid resus.",
        "pregnancy_category": "Category A (ORS/NS are completely safe and indicated)."
    },
    "Kidney Stones (Nephrolithiasis)": {
        "dosage_regimen": "Adult: Tamsulosin 0.4mg PO QD for expulsion. Ketorolac 30mg IV/IM q6h PRN pain (max 120mg/day, limit 5 days). Pediatric: Dosed by specialist.",
        "contraindications": "Tamsulosin: Severe orthostatic hypotension. Ketorolac: Renal impairment (CrCl < 30 mL/min), active peptic ulcer disease, bleeding risk.",
        "pregnancy_category": "Category B (Tamsulosin) / Category C/D (Ketorolac: contraindicated in late pregnancy)."
    },
    "Iron Deficiency Anemia": {
        "dosage_regimen": "Adult: Ferrous Sulfate 325mg (65mg elemental iron) PO QD to TID, taken on empty stomach. Ascorbic Acid (Vit C) 250-500mg taken concurrently. Pediatric: 3-6 mg/kg/day elemental iron PO.",
        "contraindications": "Hemochromatosis, hemosiderosis, active chronic hemolytic anemias (danger of systemic iron overload).",
        "pregnancy_category": "Category A (Standard supplemental doses are safe and highly recommended)."
    },
    "Hepatitis (Viral)": {
        "dosage_regimen": "Adult (Hep B): Tenofovir disoproxil 300mg PO QD. Adult (Hep C): Sofosbuvir 400mg + Velpatasvir 100mg PO QD for 12 weeks. Pediatric: Dosed by specialist.",
        "contraindications": "Tenofovir: Renal impairment (CrCl < 30 mL/min requires dosing interval adjustments). Sofosbuvir: Severe renal failure.",
        "pregnancy_category": "Category B (Antiviral regimens are safe under specialist supervision)."
    },
    "Gout": {
        "dosage_regimen": "Adult (Acute): Colchicine 1.2mg PO stat, then 0.6mg PO 1 hour later (max 1.8mg total). Adult (Maintenance): Allopurinol 100mg PO QD, titrate to target uric acid < 6 mg/dL. Pediatric: Not indicated.",
        "contraindications": "Allopurinol: HLA-B*5801 allele positivity (high risk of severe cutaneous reaction/SJS). Colchicine: Concomitant renal and hepatic failure.",
        "pregnancy_category": "Category C (Avoid allopurinol/colchicine unless benefits clearly exceed potential risks)."
    },
    "Peptic Ulcer Disease": {
        "dosage_regimen": "Adult (H. pylori triple therapy): Omeprazole 20mg PO BID + Amoxicillin 1g PO BID + Clarithromycin 500mg PO BID for 14 days. Pediatric: Not indicated.",
        "contraindications": "Known hypersensitivity to beta-lactams (Amoxicillin) or macrolides (Clarithromycin). QT interval prolongation (Clarithromycin).",
        "pregnancy_category": "Category C (Omeprazole/Clarithromycin) / Category B (Amoxicillin)."
    },
    "Meningitis": {
        "dosage_regimen": "Adult: Ceftriaxone 2g IV q12h + Dexamethasone 10mg IV q6h. Pediatric: Ceftriaxone 100mg/kg/day IV divided q12h.",
        "contraindications": "Ceftriaxone: Severe history of cephalosporin allergy. Dexamethasone: Active systemic fungal infections.",
        "pregnancy_category": "Category B (Ceftriaxone) / Category C (Dexamethasone)."
    }
}

if not os.path.exists(kb_path):
    print("Error: Knowledge base file not found.")
    exit(1)

with open(kb_path, "r", encoding="utf-8") as f:
    kb_data = json.load(f)

for item in kb_data:
    name = item["name"]
    matched_name = None
    for k in clinical_updates:
        if k in name or name in k:
            matched_name = k
            break
            
    if matched_name:
        item["dosage_regimen"] = clinical_updates[matched_name]["dosage_regimen"]
        item["contraindications"] = clinical_updates[matched_name]["contraindications"]
        item["pregnancy_category"] = clinical_updates[matched_name]["pregnancy_category"]
        print(f"Updated: {name}")
    else:
        print(f"Warning: Could not match: {name}")
        item["dosage_regimen"] = "Consult professional guidelines for this condition."
        item["contraindications"] = "Assess renal, hepatic function and hypersensitivities."
        item["pregnancy_category"] = "Category C."

with open(kb_path, "w", encoding="utf-8") as f:
    json.dump(kb_data, f, indent=2, ensure_ascii=False)

print("Finished updating knowledge base successfully!")
