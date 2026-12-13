"""Curated Medicine & Tablet Information Database."""

from typing import Dict, List

MEDICINE_DATABASE: List[Dict[str, str]] = [
    {
        "name": "Paracetamol (Acetaminophen)",
        "active_ingredient": "Paracetamol 500mg / 650mg",
        "primary_uses": "Relief of mild-to-moderate pain (headache, toothache, muscle ache) and fever reduction.",
        "dosage_guidelines": "Adults: 500mg–1000mg every 4–6 hours as needed. Maximum 4,000mg in 24 hours.",
        "side_effects": "Generally well tolerated; rare nausea, rash, or liver toxicity at high doses.",
        "interactions": "Avoid combining with alcohol or other paracetamol-containing cold/flu medications; caution with warfarin.",
    },
    {
        "name": "Amoxicillin",
        "active_ingredient": "Amoxicillin Trihydrate 250mg / 500mg",
        "primary_uses": "Broad-spectrum penicillin antibiotic for bacterial ear, throat, sinus, urinary, and skin infections.",
        "dosage_guidelines": "Adults: Typically 250mg–500mg every 8 hours for 7–10 days. Complete the full course.",
        "side_effects": "Nausea, diarrhea, mild stomach upset, or skin rash.",
        "interactions": "Contraindicated in penicillin allergy. May reduce efficacy of oral contraceptives; interacts with methotrexate and allopurinol.",
    },
    {
        "name": "Metformin",
        "active_ingredient": "Metformin Hydrochloride 500mg / 850mg / 1000mg",
        "primary_uses": "First-line oral medication for Type 2 Diabetes Mellitus to lower blood glucose levels.",
        "dosage_guidelines": "Usually started at 500mg once or twice daily with meals to minimize GI upset.",
        "side_effects": "Nausea, bloating, diarrhea, metallic taste; rare lactic acidosis.",
        "interactions": "Avoid excessive alcohol; hold temporarily before iodinated contrast imaging; caution in kidney impairment.",
    },
    {
        "name": "Atorvastatin",
        "active_ingredient": "Atorvastatin Calcium 10mg / 20mg / 40mg",
        "primary_uses": "Statin used to lower LDL cholesterol and triglycerides and reduce cardiovascular risk.",
        "dosage_guidelines": "10mg–40mg once daily, usually taken in the evening or at the same time each day.",
        "side_effects": "Mild muscle aches, joint pain, headache, or elevated liver enzymes.",
        "interactions": "Avoid large quantities of grapefruit juice; interacts with clarithromycin, cyclosporine, and some antifungals.",
    },
    {
        "name": "Amlodipine",
        "active_ingredient": "Amlodipine Besylate 5mg / 10mg",
        "primary_uses": "Calcium channel blocker for high blood pressure (hypertension) and angina.",
        "dosage_guidelines": "5mg once daily; may be increased to 10mg once daily per physician guidance.",
        "side_effects": "Ankle/foot swelling (edema), flushing, dizziness, or palpitations.",
        "interactions": "Caution with simvastatin (>20mg) and strong CYP3A4 inhibitors; monitor blood pressure closely.",
    },
    {
        "name": "Omeprazole",
        "active_ingredient": "Omeprazole 20mg / 40mg",
        "primary_uses": "Proton pump inhibitor (PPI) for acid reflux (GERD), heartburn, and stomach ulcers.",
        "dosage_guidelines": "20mg once daily, taken 30–60 minutes before breakfast.",
        "side_effects": "Headache, abdominal pain, nausea; long-term use may lower magnesium or vitamin B12.",
        "interactions": "May reduce effectiveness of clopidogrel; alters absorption of ketoconazole and iron supplements.",
    },
    {
        "name": "Cetirizine",
        "active_ingredient": "Cetirizine Hydrochloride 10mg",
        "primary_uses": "Second-generation antihistamine for seasonal allergies, hay fever, and hives.",
        "dosage_guidelines": "Adults & children 6+: 10mg once daily.",
        "side_effects": "Mild drowsiness, dry mouth, or fatigue.",
        "interactions": "Avoid alcohol and sedatives/CNS depressants which may increase drowsiness.",
    },
    {
        "name": "Ibuprofen",
        "active_ingredient": "Ibuprofen 200mg / 400mg / 600mg",
        "primary_uses": "NSAID for inflammation, arthritis, menstrual cramps, fever, and acute pain.",
        "dosage_guidelines": "200mg–400mg every 4–6 hours with food or milk. Max 1,200mg/day OTC.",
        "side_effects": "Stomach irritation, heartburn, nausea; long-term use risks GI bleeding or kidney strain.",
        "interactions": "Avoid with aspirin, blood thinners (warfarin), lithium, and ACE inhibitors; avoid in kidney disease.",
    },
    {
        "name": "Losartan",
        "active_ingredient": "Losartan Potassium 25mg / 50mg / 100mg",
        "primary_uses": "Angiotensin II receptor blocker (ARB) for hypertension and diabetic kidney protection.",
        "dosage_guidelines": "50mg once daily (range 25mg–100mg daily).",
        "side_effects": "Dizziness, fatigue, or elevated potassium levels.",
        "interactions": "Avoid potassium supplements/salt substitutes, NSAIDs, and lithium; contraindicated in pregnancy.",
    },
    {
        "name": "Azithromycin",
        "active_ingredient": "Azithromycin 250mg / 500mg",
        "primary_uses": "Macrolide antibiotic for respiratory tract infections, bronchitis, and certain skin infections.",
        "dosage_guidelines": "Typically 500mg on Day 1, followed by 250mg once daily on Days 2–5.",
        "side_effects": "Diarrhea, nausea, abdominal cramping.",
        "interactions": "May prolong QT interval; caution with warfarin, digoxin, and antacids containing aluminum/magnesium.",
    },
]


def search_medicines(query: str) -> List[Dict[str, str]]:
    """Search medicines by name or active ingredient (case-insensitive)."""
    q = query.strip().lower()
    if not q:
        return MEDICINE_DATABASE
    return [
        med
        for med in MEDICINE_DATABASE
        if q in med["name"].lower()
        or q in med["active_ingredient"].lower()
        or q in med["primary_uses"].lower()
    ]
