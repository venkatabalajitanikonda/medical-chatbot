import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { api } from '../utils/api';
import { Printer, Save, Trash2, Plus, AlertCircle, Sparkles, RefreshCw, CheckCircle } from 'lucide-react';

// Local medical KB data for instant CDSS suggestions
const CLINICAL_DISEASES = [
  {
    name: "Tuberculosis (TB)",
    medications: ["Isoniazid", "Rifampin", "Pyrazinamide", "Ethambutol"],
    dosage_regimen: "Adult: Isoniazid 300mg QD + Rifampin 600mg QD + Pyrazinamide 1500mg QD + Ethambutol 1200mg QD for 2 months, followed by 4 months of Isoniazid + Rifampin. Pediatric: Isoniazid 10-15mg/kg QD, Rifampin 10-20mg/kg QD.",
    contraindications: "Active acute liver disease, history of severe hypersensitivity to rifamycins, drug-induced hepatitis.",
    pregnancy_category: "Category C (Preferred regimen still used due to maternal benefit outweighing fetal risks)."
  },
  {
    name: "Malaria",
    medications: ["Artemether / Lumefantrine", "Chloroquine", "Primaquine"],
    dosage_regimen: "Adult: Artemether 80mg / Lumefantrine 480mg (4 tablets) orally BID for 3 days (total 6 doses). Chloroquine 1000mg base stat, then 500mg at 6h, 24h, 48h. Pediatric (weight-based): e.g., 5-15kg: 1 tablet BID for 3 days.",
    contraindications: "Known QTc interval prolongation, severe hepatic failure, history of cardiac arrhythmia.",
    pregnancy_category: "Category C (Artemether/Lumefantrine is avoided in 1st trimester; Chloroquine/Clindamycin are preferred)."
  },
  {
    name: "Diabetes Mellitus",
    medications: ["Metformin", "Insulin Glargine", "Glipizide", "Empagliflozin"],
    dosage_regimen: "Adult: Metformin 500mg PO BID initially, titrate to max 2000mg/day. Insulin Glargine: Start 10 units SC daily at bedtime. Pediatric (Type 2, age > 10): Metformin 500mg QD.",
    contraindications: "Severe renal impairment (eGFR < 30 mL/min/1.73m²), acute or chronic metabolic acidosis (including diabetic ketoacidosis).",
    pregnancy_category: "Category B (Insulin remains the preferred first-line agent; Metformin is second-line)."
  },
  {
    name: "Hypertension (High Blood Pressure)",
    medications: ["Lisinopril", "Amlodipine", "Hydrochlorothiazide", "Losartan"],
    dosage_regimen: "Adult: Lisinopril 10mg PO QD, range 10-40mg. Amlodipine 5mg PO QD, range 5-10mg. Pediatric: Lisinopril 0.07mg/kg QD (max 5mg initially).",
    contraindications: "History of angioedema (hereditary or ACE-inhibitor induced), pregnancy, bilateral renal artery stenosis.",
    pregnancy_category: "Category D (Boxed warning for fetal toxicity: stop immediately upon pregnancy detection)."
  },
  {
    name: "Asthma",
    medications: ["Albuterol", "Fluticasone propionate", "Montelukast", "Salmeterol"],
    dosage_regimen: "Adult: Albuterol inhaler 2 puffs inhaled q4-6h PRN bronchospasm. Fluticasone propionate 110mcg (1-2 puffs inhaled BID). Pediatric: Albuterol 1-2 puffs q4-6h PRN.",
    contraindications: "Hypersensitivity to milk proteins (dry powder inhalers), severe cardiac tachycardia or arrhythmias.",
    pregnancy_category: "Category C (Maintaining asthma control is critical; inhaled corticosteroids are safe and recommended)."
  },
  {
    name: "COVID-19",
    medications: ["Paxlovid (Nirmatrelvir/Ritonavir)", "Remdesivir", "Molnupiravir"],
    dosage_regimen: "Adult: Paxlovid (Nirmatrelvir 300mg + Ritonavir 100mg) orally BID for 5 days. Remdesivir 200mg IV day 1, then 100mg IV QD for 3-5 days. Pediatric (weight > 40kg): Same as adult.",
    contraindications: "Severe renal impairment (eGFR < 30 mL/min), severe hepatic impairment, concurrent use of CYP3A-dependent drugs (e.g., amiodarone, simvastatin).",
    pregnancy_category: "Category C (Paxlovid recommended if clinical benefits outweigh potential risks)."
  },
  {
    name: "Appendicitis",
    medications: ["Cefotaxime", "Metronidazole", "Cefoxitin"],
    dosage_regimen: "Adult: Cefotaxime 1-2g IV q8h + Metronidazole 500mg IV q8h. Pre-op prophylaxis: Cefoxitin 2g IV single dose. Pediatric: Cefotaxime 100-150mg/kg/day IV divided q8h.",
    contraindications: "Known hypersensitivity to cephalosporins, penicillins (cross-sensitivity), or nitroimidazoles.",
    pregnancy_category: "Category B (Antibiotics are safe for surgical prophylaxis)."
  },
  {
    name: "Atopic Dermatitis (Eczema)",
    medications: ["Hydrocortisone cream", "Cetirizine", "Triamcinolone acetonide"],
    dosage_regimen: "Adult: Hydrocortisone 1% cream topically BID. Cetirizine 10mg PO QD at night. Pediatric: Hydrocortisone 0.5-1% topically BID (limit face application).",
    contraindications: "Active cutaneous viral infections (herpes simplex, varicella), untreated fungal or bacterial skin lesions.",
    pregnancy_category: "Category C (Topical corticosteroids should be used on minimal skin surface area for minimal duration)."
  },
  {
    name: "Migraine",
    medications: ["Sumatriptan", "Ibuprofen", "Propranolol", "Erenumab"],
    dosage_regimen: "Adult: Sumatriptan 50-100mg PO at migraine onset, repeat once after 2 hours if needed (max 200mg/day). Ibuprofen 400mg PO q6h PRN. Pediatric (age > 12): Sumatriptan 10mg nasal spray.",
    contraindications: "Ischemic coronary artery disease, vasospasm, uncontrolled hypertension, history of stroke/TIA, concurrent MAOI use.",
    pregnancy_category: "Category C (Sumatriptan should be used only if clearly indicated)."
  },
  {
    name: "Clinical Depression",
    medications: ["Sertraline", "Fluoxetine", "Escitalopram", "Duloxetine"],
    dosage_regimen: "Adult: Sertraline 50mg PO QD, titrate by 25-50mg increments weekly to max 200mg/day. Fluoxetine 20mg PO QD. Pediatric (OCD only): Sertraline 25mg PO QD.",
    contraindications: "Concurrent use of monoamine oxidase inhibitors (MAOIs), linezolid, pimozide, or within 14 days of stopping MAOIs (risk of Serotonin Syndrome).",
    pregnancy_category: "Category C (Assess risk of untreated depression; SSRIs at term can cause neonatal adaptation syndrome)."
  },
  {
    name: "Myocardial Infarction (Heart Attack)",
    medications: ["Aspirin", "Nitroglycerin", "Clopidogrel", "Atorvastatin"],
    dosage_regimen: "Adult: Aspirin 325mg non-enteric coated orally, chewed immediately. Nitroglycerin 0.4mg sublingually q5min PRN (max 3 doses). Clopidogrel 300-600mg loading dose PO. Pediatric: Not indicated.",
    contraindications: "Aspirin: Active GI bleed or severe aspirin hypersensitivity. Nitroglycerin: SBP < 90 mmHg, concurrent PDE-5 inhibitor use (sildenafil < 24h).",
    pregnancy_category: "Category C (Aspirin is Category D in the third trimester due to premature closure of ductus arteriosus)."
  },
  {
    name: "Stroke (Cerebrovascular Accident)",
    medications: ["Alteplase (tPA)", "Aspirin", "Clopidogrel"],
    dosage_regimen: "Adult (Thrombolytic): Alteplase (tPA) 0.9mg/kg IV (max 90mg) over 60 mins (10% as bolus over 1 min). Secondary: Aspirin 81mg PO QD. Pediatric: Not indicated.",
    contraindications: "Active internal bleeding, recent head trauma/stroke (<3 months), plate count < 100,000, BP > 185/110 mmHg, INR > 1.7.",
    pregnancy_category: "Category C (Alteplase is used in acute stroke when life-saving benefit is clear)."
  },
  {
    name: "Food Poisoning",
    medications: ["Oral Rehydration Salts (ORS)", "Ciprofloxacin", "Azithromycin"],
    dosage_regimen: "Adult: ORS 1 packet in 1L clean water PO, sip continuously. Ciprofloxacin 500mg PO BID for 3 days (severe traveler's diarrhea). Pediatric: ORS dosed by volume (50-100 mL/kg over 4 hours).",
    contraindications: "Ciprofloxacin: History of tendonitis/tendon rupture, concurrent tizanidine use.",
    pregnancy_category: "Category A (ORS) / Category C (Ciprofloxacin: fluoroquinolones are generally avoided in pregnancy)."
  },
  {
    name: "Dehydration",
    medications: ["Oral Rehydration Salts (ORS)", "Normal Saline (0.9% NaCl)"],
    dosage_regimen: "Adult: ORS 1-2 liters PO over 4 hours. IV: Normal Saline (0.9% NaCl) 1-2 liters IV bolus as needed. Pediatric: ORS 50-100 mL/kg PO over 4 hours.",
    contraindications: "Intestinal obstruction (dynamic ileus), intractable vomiting preventing oral intake, severe shock requiring emergency IV fluid resus.",
    pregnancy_category: "Category A (ORS/NS are completely safe and indicated)."
  },
  {
    name: "Kidney Stones (Nephrolithiasis)",
    medications: ["Tamsulosin", "Ketorolac", "Ibuprofen"],
    dosage_regimen: "Adult: Tamsulosin 0.4mg PO QD for expulsion. Ketorolac 30mg IV/IM q6h PRN pain (max 120mg/day, limit 5 days). Pediatric: Dosed by specialist.",
    contraindications: "Tamsulosin: Severe orthostatic hypotension. Ketorolac: Renal impairment (CrCl < 30 mL/min), active peptic ulcer disease, bleeding risk.",
    pregnancy_category: "Category B (Tamsulosin) / Category C/D (Ketorolac: contraindicated in late pregnancy)."
  },
  {
    name: "Iron Deficiency Anemia",
    medications: ["Ferrous Sulfate", "Ascorbic Acid (Vitamin C)"],
    dosage_regimen: "Adult: Ferrous Sulfate 325mg (65mg elemental iron) PO QD to TID, taken on empty stomach. Ascorbic Acid (Vit C) 250-500mg taken concurrently. Pediatric: 3-6 mg/kg/day elemental iron PO.",
    contraindications: "Hemochromatosis, hemosiderosis, active chronic hemolytic anemias (danger of systemic iron overload).",
    pregnancy_category: "Category A (Standard supplemental doses are safe and highly recommended)."
  },
  {
    name: "Hepatitis (Viral)",
    medications: ["Tenofovir disoproxil", "Sofosbuvir + Velpatasvir"],
    dosage_regimen: "Adult (Hep B): Tenofovir disoproxil 300mg PO QD. Adult (Hep C): Sofosbuvir 400mg + Velpatasvir 100mg PO QD for 12 weeks. Pediatric: Dosed by specialist.",
    contraindications: "Tenofovir: Renal impairment (CrCl < 30 mL/min requires dosing interval adjustments). Sofosbuvir: Severe renal failure.",
    pregnancy_category: "Category B (Antiviral regimens are safe under specialist supervision)."
  },
  {
    name: "Gout",
    medications: ["Colchicine", "Allopurinol", "Indomethacin"],
    dosage_regimen: "Adult (Acute): Colchicine 1.2mg PO stat, then 0.6mg PO 1 hour later (max 1.8mg total). Adult (Maintenance): Allopurinol 100mg PO QD, titrate to target uric acid < 6 mg/dL. Pediatric: Not indicated.",
    contraindications: "Allopurinol: HLA-B*5801 allele positivity (high risk of severe cutaneous reaction/SJS). Colchicine: Concomitant renal and hepatic failure.",
    pregnancy_category: "Category C (Avoid allopurinol/colchicine unless benefits clearly exceed potential risks)."
  },
  {
    name: "Peptic Ulcer Disease",
    medications: ["Omeprazole", "Amoxicillin", "Clarithromycin", "Famotidine"],
    dosage_regimen: "Adult (H. pylori triple therapy): Omeprazole 20mg PO BID + Amoxicillin 1g PO BID + Clarithromycin 500mg PO BID for 14 days. Pediatric: Not indicated.",
    contraindications: "Known hypersensitivity to beta-lactams (Amoxicillin) or macrolides (Clarithromycin). QT interval prolongation (Clarithromycin).",
    pregnancy_category: "Category C (Omeprazole/Clarithromycin) / Category B (Amoxicillin)."
  },
  {
    name: "Meningitis",
    medications: ["Ceftriaxone", "Dexamethasone", "Vancomycin"],
    dosage_regimen: "Adult: Ceftriaxone 2g IV q12h + Dexamethasone 10mg IV q6h. Pediatric: Ceftriaxone 100mg/kg/day IV divided q12h.",
    contraindications: "Ceftriaxone: Severe history of cephalosporin allergy. Dexamethasone: Active systemic fungal infections.",
    pregnancy_category: "Category B (Ceftriaxone) / Category C (Dexamethasone)."
  }
];

export default function PrescriptionCreator({ initialData = null, onSaved = () => {} }) {
  const { user } = useAuth();
  
  // Patient details state
  const [patientName, setPatientName] = useState('');
  const [patientAge, setPatientAge] = useState('');
  const [patientGender, setPatientGender] = useState('Male');
  const [vitalsBp, setVitalsBp] = useState('');
  const [vitalsPulse, setVitalsPulse] = useState('');
  const [symptoms, setSymptoms] = useState('');
  const [diagnosis, setDiagnosis] = useState('');
  const [selectedDisease, setSelectedDisease] = useState(null);
  
  // Medications state
  const [medications, setMedications] = useState([]);
  
  // UI indicators
  const [saving, setSaving] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);
  const [saveError, setSaveError] = useState('');

  // Handle loading/editing a prescription
  useEffect(() => {
    if (initialData) {
      setPatientName(initialData.patient_name || '');
      setPatientAge(initialData.patient_age?.toString() || '');
      setPatientGender(initialData.patient_gender || 'Male');
      setVitalsBp(initialData.vitals_bp || '');
      setVitalsPulse(initialData.vitals_pulse?.toString() || '');
      setSymptoms(initialData.symptoms || '');
      setDiagnosis(initialData.diagnosis || '');
      
      try {
        const parsedMeds = JSON.parse(initialData.medications);
        setMedications(parsedMeds || []);
      } catch (e) {
        setMedications([]);
      }
    }
  }, [initialData]);

  // Autocomplete diagnosis matching
  useEffect(() => {
    if (!diagnosis) {
      setSelectedDisease(null);
      return;
    }
    const match = CLINICAL_DISEASES.find(
      d => d.name.toLowerCase().includes(diagnosis.toLowerCase()) || 
           diagnosis.toLowerCase().includes(d.name.toLowerCase())
    );
    setSelectedDisease(match || null);
  }, [diagnosis]);

  const handleAddMedication = () => {
    setMedications([
      ...medications,
      { name: '', dosage: '', frequency: 'QD', duration: '', instructions: '' }
    ]);
  };

  const handleRemoveMedication = (index) => {
    setMedications(medications.filter((_, i) => i !== index));
  };

  const handleMedicationChange = (index, field, value) => {
    const updated = [...medications];
    updated[index][field] = value;
    setMedications(updated);
  };

  const handleAutoPopulateMeds = () => {
    if (!selectedDisease) return;
    const defaultMeds = selectedDisease.medications.map(med => ({
      name: med,
      dosage: selectedDisease.name === "Diabetes Mellitus" && med === "Metformin" ? "500mg" : 
              selectedDisease.name === "Gout" && med === "Colchicine" ? "1.2mg" : "Standard",
      frequency: selectedDisease.name.includes("Malaria") ? "BID" : "QD",
      duration: "5 days",
      instructions: "Take after meals"
    }));
    setMedications(defaultMeds);
  };

  const handleClear = () => {
    setPatientName('');
    setPatientAge('');
    setPatientGender('Male');
    setVitalsBp('');
    setVitalsPulse('');
    setSymptoms('');
    setDiagnosis('');
    setMedications([]);
    setSaveSuccess(false);
    setSaveError('');
  };

  const handleSave = async () => {
    if (!patientName || !patientAge || !diagnosis || medications.length === 0) {
      setSaveError('Please complete Patient Name, Age, Diagnosis, and add at least one medication.');
      return;
    }
    
    setSaving(true);
    setSaveError('');
    setSaveSuccess(false);

    const rxData = {
      patient_name: patientName,
      patient_age: parseInt(patientAge, 10),
      patient_gender: patientGender,
      vitals_bp: vitalsBp || null,
      vitals_pulse: vitalsPulse ? parseInt(vitalsPulse, 10) : null,
      symptoms: symptoms,
      diagnosis: diagnosis,
      medications: JSON.stringify(medications)
    };

    try {
      await api.createPrescription(rxData);
      setSaveSuccess(true);
      onSaved();
      setTimeout(() => setSaveSuccess(false), 4000);
    } catch (err) {
      setSaveError(err.message || 'Failed to save prescription.');
    } finally {
      setSaving(false);
    }
  };

  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="flex-1 flex flex-col h-full bg-[#11131c] border-l border-white/5 overflow-y-auto no-print">
      
      {/* Pad Header */}
      <div className="p-4 border-b border-white/5 bg-[#141724]/90 flex items-center justify-between sticky top-0 z-10 backdrop-blur-md">
        <div className="flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-medical" />
          <h2 className="font-heading font-bold text-white text-lg">Interactive Rx Pad</h2>
        </div>
        
        <div className="flex items-center gap-2">
          <button 
            onClick={handleClear}
            className="px-3 py-1.5 border border-white/5 hover:bg-white/5 text-gray-400 hover:text-white rounded-lg text-xs font-semibold cursor-pointer transition-all flex items-center gap-1.5"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            Clear
          </button>
          <button 
            onClick={handleSave}
            disabled={saving}
            className="px-3 py-1.5 bg-purple-600/20 hover:bg-purple-600/35 border border-purple-500/35 text-purple-300 hover:text-purple-200 rounded-lg text-xs font-semibold cursor-pointer transition-all flex items-center gap-1.5 disabled:opacity-50"
          >
            <Save className="w-3.5 h-3.5" />
            {saving ? 'Saving...' : 'Save Rx'}
          </button>
          <button 
            onClick={handlePrint}
            className="px-3.5 py-1.5 bg-medical hover:bg-[#08a2be] text-white rounded-lg text-xs font-bold cursor-pointer transition-all flex items-center gap-1.5 shadow-lg shadow-medical/15"
          >
            <Printer className="w-3.5 h-3.5" />
            Print Prescription
          </button>
        </div>
      </div>

      {/* Main Form Area */}
      <div className="p-5 space-y-5 flex-1 max-w-4xl mx-auto w-full">
        {saveError && (
          <div className="p-3 bg-red-950/40 border border-red-500/30 text-red-400 text-sm rounded-xl flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{saveError}</span>
          </div>
        )}
        {saveSuccess && (
          <div className="p-3 bg-green-950/40 border border-green-500/30 text-green-400 text-sm rounded-xl flex items-center gap-2">
            <CheckCircle className="w-4 h-4 shrink-0" />
            <span>Prescription saved to clinical history database successfully!</span>
          </div>
        )}

        {/* Clinician Warnings */}
        {!user?.license_number && (
          <div className="p-3 bg-amber-500/10 border border-amber-500/20 text-amber-300 text-xs rounded-xl flex items-start gap-2.5">
            <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
            <div>
              <p className="font-semibold">Licensing Information Missing</p>
              <p className="text-gray-400 mt-0.5">Please add your Medical License/Registration Number and Clinic Name in settings (bottom-left) to enable professional prescription header formatting.</p>
            </div>
          </div>
        )}

        {/* Patient Vitals and Demographics */}
        <div className="bg-[#161925]/60 border border-white/5 rounded-xl p-4 space-y-4">
          <h3 className="text-xs font-bold text-gray-400 uppercase tracking-wider">Patient Demographics & Vitals</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="space-y-1">
              <label className="text-xs text-gray-500 font-semibold">Patient Name *</label>
              <input 
                type="text"
                placeholder="Full Name"
                value={patientName}
                onChange={e => setPatientName(e.target.value)}
                className="w-full px-3 py-2 glass-input rounded-lg text-sm text-white focus:outline-none"
              />
            </div>
            
            <div className="space-y-1">
              <label className="text-xs text-gray-500 font-semibold">Patient Age (Years) *</label>
              <input 
                type="number"
                placeholder="Age"
                value={patientAge}
                onChange={e => setPatientAge(e.target.value)}
                className="w-full px-3 py-2 glass-input rounded-lg text-sm text-white focus:outline-none"
              />
            </div>

            <div className="space-y-1">
              <label className="text-xs text-gray-500 font-semibold">Gender *</label>
              <select 
                value={patientGender}
                onChange={e => setPatientGender(e.target.value)}
                className="w-full px-3 py-2.5 bg-[#0b0c12] border border-white/5 rounded-lg text-sm text-white focus:outline-none focus:border-medical"
              >
                <option value="Male">Male</option>
                <option value="Female">Female</option>
                <option value="Other">Other</option>
              </select>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-1">
              <label className="text-xs text-gray-500 font-semibold">Blood Pressure (BP)</label>
              <input 
                type="text"
                placeholder="e.g. 120/80 mmHg"
                value={vitalsBp}
                onChange={e => setVitalsBp(e.target.value)}
                className="w-full px-3 py-2 glass-input rounded-lg text-sm text-white focus:outline-none"
              />
            </div>

            <div className="space-y-1">
              <label className="text-xs text-gray-500 font-semibold">Pulse Rate (BPM)</label>
              <input 
                type="number"
                placeholder="e.g. 72"
                value={vitalsPulse}
                onChange={e => setVitalsPulse(e.target.value)}
                className="w-full px-3 py-2 glass-input rounded-lg text-sm text-white focus:outline-none"
              />
            </div>
          </div>
        </div>

        {/* Clinical Presentation & Diagnosis */}
        <div className="bg-[#161925]/60 border border-white/5 rounded-xl p-4 space-y-4">
          <h3 className="text-xs font-bold text-gray-400 uppercase tracking-wider">Clinical Assessment</h3>
          
          <div className="space-y-3">
            <div className="space-y-1">
              <label className="text-xs text-gray-500 font-semibold">Symptoms & Clinical Notes</label>
              <textarea 
                rows={2}
                placeholder="Enter patient complaints, symptom onset, severity..."
                value={symptoms}
                onChange={e => setSymptoms(e.target.value)}
                className="w-full px-3 py-2 glass-input rounded-lg text-sm text-white focus:outline-none resize-none"
              />
            </div>

            <div className="space-y-1 relative">
              <label className="text-xs text-gray-500 font-semibold">Diagnosis (Active Search) *</label>
              <input 
                type="text"
                placeholder="Type clinical diagnosis..."
                value={diagnosis}
                onChange={e => setDiagnosis(e.target.value)}
                className="w-full px-3 py-2 glass-input rounded-lg text-sm text-white focus:outline-none"
              />
              
              {/* Clinical Advisory Info Panel */}
              {selectedDisease && (
                <div className="mt-3 p-3 bg-purple-950/20 border border-purple-500/10 rounded-xl space-y-2 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="text-purple-400 font-bold flex items-center gap-1.5">
                      <Sparkles className="w-3.5 h-3.5" />
                      CDSS Guidelines: {selectedDisease.name}
                    </span>
                    <button 
                      onClick={handleAutoPopulateMeds}
                      className="px-2 py-0.5 bg-purple-500/20 hover:bg-purple-500/35 border border-purple-500/30 text-purple-300 rounded font-semibold cursor-pointer transition-all"
                    >
                      🪄 Auto-populate Rx
                    </button>
                  </div>
                  
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-gray-400 mt-1">
                    <div>
                      <p className="text-gray-300 font-semibold">📏 Default Regimen:</p>
                      <p className="mt-0.5 leading-relaxed">{selectedDisease.dosage_regimen}</p>
                    </div>
                    <div>
                      <p className="text-gray-300 font-semibold">🚫 Contraindications:</p>
                      <p className="mt-0.5 leading-relaxed text-red-300/80">{selectedDisease.contraindications}</p>
                    </div>
                  </div>
                  <div className="pt-1 border-t border-white/5 flex items-center gap-1">
                    <span className="text-gray-300 font-semibold">🤰 Pregnancy Classification:</span>
                    <span className="text-yellow-400 font-bold">{selectedDisease.pregnancy_category}</span>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Medication Pad */}
        <div className="bg-[#161925]/60 border border-white/5 rounded-xl p-4 space-y-4">
          <div className="flex items-center justify-between border-b border-white/5 pb-2">
            <h3 className="text-xs font-bold text-gray-400 uppercase tracking-wider">Medication Prescriptions (Rx)</h3>
            <button 
              onClick={handleAddMedication}
              className="py-1 px-3 bg-medical/10 hover:bg-medical/20 border border-medical/30 text-medical rounded-lg text-xs font-semibold cursor-pointer transition-all flex items-center gap-1"
            >
              <Plus className="w-3.5 h-3.5" />
              Add Drug
            </button>
          </div>

          {medications.length === 0 ? (
            <div className="text-center py-6 text-sm text-gray-500">
              No medications added. Click "Add Drug" or use "Auto-populate Rx" from CDSS recommendations.
            </div>
          ) : (
            <div className="space-y-4">
              <datalist id="suggested-medications">
                {selectedDisease ? (
                  selectedDisease.medications.map((medName, i) => (
                    <option key={i} value={medName} />
                  ))
                ) : (
                  ["Paracetamol", "Ibuprofen", "Amoxicillin", "Metformin", "Amlodipine", "Atorvastatin", "Omeprazole", "Cetirizine"].map((medName, i) => (
                    <option key={i} value={medName} />
                  ))
                )}
              </datalist>
              <datalist id="suggested-dosages">
                <option value="500mg" />
                <option value="650mg" />
                <option value="1000mg" />
                <option value="1 tablet" />
                <option value="2 tablets" />
                <option value="10mg" />
                <option value="20mg" />
                <option value="40mg" />
                <option value="50mg" />
                <option value="100mg" />
                <option value="1 puff" />
                <option value="2 puffs" />
                <option value="1 packet" />
              </datalist>
              <datalist id="suggested-durations">
                <option value="3 days" />
                <option value="5 days" />
                <option value="7 days" />
                <option value="10 days" />
                <option value="14 days" />
                <option value="1 month" />
                <option value="12 weeks" />
                <option value="6 months" />
              </datalist>
              <datalist id="suggested-instructions">
                <option value="Take after food (Post-prandial)" />
                <option value="Take on empty stomach (Pre-prandial)" />
                <option value="Take at bedtime" />
                <option value="Take with plenty of water" />
                <option value="Chew immediately (Stat)" />
                <option value="Dissolve in clean water" />
                <option value="Apply topically to affected areas" />
                <option value="Use as needed (PRN) for symptoms" />
              </datalist>
              {medications.map((med, index) => (
                <div key={index} className="p-3 bg-[#11131c]/80 border border-white/5 rounded-xl space-y-3 relative group">
                  <button 
                    onClick={() => handleRemoveMedication(index)}
                    className="absolute top-2 right-2 p-1 text-gray-500 hover:text-red-400 rounded-lg hover:bg-red-500/10 transition-all cursor-pointer"
                    title="Remove Drug"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pr-6">
                    <div className="space-y-1">
                      <label className="text-[10px] font-bold text-gray-500 uppercase">Drug / Generic Name *</label>
                      <input 
                        type="text"
                        list="suggested-medications"
                        placeholder="e.g. Paracetamol, Metformin"
                        value={med.name}
                        onChange={e => handleMedicationChange(index, 'name', e.target.value)}
                        className="w-full px-2.5 py-1.5 glass-input rounded-lg text-xs text-white focus:outline-none"
                      />
                    </div>
                    <div className="space-y-1">
                      <label className="text-[10px] font-bold text-gray-500 uppercase">Dosage Strength *</label>
                      <input 
                        type="text"
                        list="suggested-dosages"
                        placeholder="e.g. 500mg, 1 tablet, 10 units"
                        value={med.dosage}
                        onChange={e => handleMedicationChange(index, 'dosage', e.target.value)}
                        className="w-full px-2.5 py-1.5 glass-input rounded-lg text-xs text-white focus:outline-none"
                      />
                    </div>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                    <div className="space-y-1">
                      <label className="text-[10px] font-bold text-gray-500 uppercase">Frequency *</label>
                      <select 
                        value={med.frequency}
                        onChange={e => handleMedicationChange(index, 'frequency', e.target.value)}
                        className="w-full px-2.5 py-1.5 bg-[#0b0c12] border border-white/5 rounded-lg text-xs text-white focus:outline-none"
                      >
                        <option value="QD">QD (Once Daily)</option>
                        <option value="BID">BID (Twice Daily)</option>
                        <option value="TID">TID (Three Times Daily)</option>
                        <option value="QID">QID (Four Times Daily)</option>
                        <option value="PRN">PRN (As Needed)</option>
                      </select>
                    </div>

                    <div className="space-y-1">
                      <label className="text-[10px] font-bold text-gray-500 uppercase">Duration *</label>
                      <input 
                        type="text"
                        list="suggested-durations"
                        placeholder="e.g. 5 days, 1 month"
                        value={med.duration}
                        onChange={e => handleMedicationChange(index, 'duration', e.target.value)}
                        className="w-full px-2.5 py-1.5 glass-input rounded-lg text-xs text-white focus:outline-none"
                      />
                    </div>

                    <div className="space-y-1">
                      <label className="text-[10px] font-bold text-gray-500 uppercase">Instructions</label>
                      <input 
                        type="text"
                        list="suggested-instructions"
                        placeholder="e.g. Post-prandial, empty stomach"
                        value={med.instructions}
                        onChange={e => handleMedicationChange(index, 'instructions', e.target.value)}
                        className="w-full px-2.5 py-1.5 glass-input rounded-lg text-xs text-white focus:outline-none"
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* ========================================================================= */}
      {/* HTML PRINT TEMPLATE FOR @media print INJECTED IN CONTAINER */}
      {/* ========================================================================= */}
      <div id="prescription-print-area" className="hidden">
        {/* Clinician Brand Header */}
        <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '2px solid #333', paddingBottom: '12px' }}>
          <div>
            <h2 style={{ margin: 0, fontSize: '24px', fontWeight: 'bold', color: '#111' }}>
              {user?.clinic_name || 'MEDGPT CLINIC & CDSS CENTER'}
            </h2>
            <p style={{ margin: '4px 0 0 0', fontSize: '12px', color: '#555' }}>
              Clinical Decision Support & Assistive Healthcare Unit
            </p>
          </div>
          <div style={{ textAlign: 'right' }}>
            <h3 style={{ margin: 0, fontSize: '16px', fontWeight: 'bold', color: '#111' }}>
              {user?.full_name || 'Medical Officer'}
            </h3>
            <p style={{ margin: '4px 0 0 0', fontSize: '11px', color: '#555' }}>
              Reg/License No: <strong>{user?.license_number || 'PENDING VERIFICATION'}</strong>
            </p>
          </div>
        </div>

        {/* Date Field */}
        <div style={{ textAlign: 'right', marginTop: '8px', fontSize: '12px', color: '#444' }}>
          Date: {new Date().toLocaleDateString(undefined, { year: 'numeric', month: 'long', day: 'numeric' })}
        </div>

        {/* Patient Info Block */}
        <div style={{ background: '#f5f5f5', border: '1px solid #ddd', borderRadius: '4px', padding: '10px', marginTop: '15px' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
            <tbody>
              <tr>
                <td style={{ width: '50%', padding: '3px 0' }}>
                  Patient Name: <strong>{patientName || '____________________'}</strong>
                </td>
                <td style={{ width: '25%', padding: '3px 0' }}>
                  Age: <strong>{patientAge ? `${patientAge} yrs` : '_____'}</strong>
                </td>
                <td style={{ width: '25%', padding: '3px 0' }}>
                  Gender: <strong>{patientGender}</strong>
                </td>
              </tr>
              <tr>
                <td style={{ padding: '3px 0' }}>
                  Blood Pressure: <strong>{vitalsBp || 'Not Recorded'}</strong>
                </td>
                <td style={{ padding: '3px 0' }} colSpan={2}>
                  Pulse Rate: <strong>{vitalsPulse ? `${vitalsPulse} BPM` : 'Not Recorded'}</strong>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        {/* Case Notes */}
        <div style={{ marginTop: '15px', fontSize: '13px' }}>
          <p style={{ margin: '0 0 6px 0' }}>
            <strong>Presenting Symptoms:</strong> {symptoms || 'None recorded.'}
          </p>
          <p style={{ margin: '0' }}>
            <strong>Diagnosis / Clinical Assessment:</strong> <u>{diagnosis || 'Standard Health Check'}</u>
          </p>
        </div>

        {/* Divider */}
        <div style={{ margin: '20px 0', borderBottom: '1px solid #ccc' }}></div>

        {/* Rx Symbol & Medication Table */}
        <div style={{ minHeight: '300px' }}>
          <div style={{ fontSize: '28px', fontWeight: 'bold', fontFamily: 'Georgia, serif', color: '#111', marginBottom: '10px' }}>
            ℞
          </div>
          
          <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '10px', fontSize: '13px' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid #444', textAlign: 'left' }}>
                <th style={{ padding: '6px 0', width: '35%' }}>Medication</th>
                <th style={{ padding: '6px 0', width: '15%' }}>Dosage</th>
                <th style={{ padding: '6px 0', width: '15%' }}>Frequency</th>
                <th style={{ padding: '6px 0', width: '15%' }}>Duration</th>
                <th style={{ padding: '6px 0', width: '20%' }}>Instructions</th>
              </tr>
            </thead>
            <tbody>
              {medications.map((med, i) => (
                <tr key={i} style={{ borderBottom: '1px dashed #ddd' }}>
                  <td style={{ padding: '8px 0', fontWeight: 'bold' }}>{med.name}</td>
                  <td style={{ padding: '8px 0' }}>{med.dosage}</td>
                  <td style={{ padding: '8px 0' }}>{med.frequency}</td>
                  <td style={{ padding: '8px 0' }}>{med.duration}</td>
                  <td style={{ padding: '8px 0', fontStyle: 'italic', color: '#555' }}>{med.instructions || 'As directed'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Doctor Signature Block */}
        <div style={{ marginTop: '40px', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end' }}>
          <div style={{ fontSize: '10px', color: '#777', maxWidth: '60%' }}>
            <em>*This prescription was compiled using MedGPT Clinical Decision Support. The prescribing clinician certifies clinical assessment validation before signing.*</em>
          </div>
          <div style={{ textAlign: 'center', width: '220px', borderTop: '1px solid #777', paddingTop: '8px' }}>
            <p style={{ margin: 0, fontFamily: 'cursive', fontSize: '15px', color: '#222' }}>
              {user?.signature_text || user?.full_name || 'Dr. Medical Officer'}
            </p>
            <p style={{ margin: '4px 0 0 0', fontSize: '11px', color: '#555' }}>
              Authorized Signature
            </p>
          </div>
        </div>
      </div>
      
    </div>
  );
}
