# C:\Users\LENOVO\.gemini\antigravity\scratch\hcp-crm-module\backend\app\database.py

MOCK_HCPS = [
    {
        "id": 1,
        "name": "Dr. Smith",
        "specialty": "Oncology",
        "workplace": "City Cancer Center",
        "compliance_status": "Cleared",
        "aligned_products": ["OncoBoost"],
        "restricted_samples": []
    },
    {
        "id": 2,
        "name": "Dr. John",
        "specialty": "Cardiology",
        "workplace": "Metro Heart Institute",
        "compliance_status": "Cleared",
        "aligned_products": ["CardioShield"],
        "restricted_samples": []
    },
    {
        "id": 3,
        "name": "Dr. Sharma",
        "specialty": "Endocrinology",
        "workplace": "Apex Diabetes Clinic",
        "compliance_status": "Cleared",
        "aligned_products": ["DiabeCare"],
        "restricted_samples": []
    },
    {
        "id": 4,
        "name": "Dr. Emily Taylor",
        "specialty": "Oncology",
        "workplace": "St. Jude Medical Center",
        "compliance_status": "Cleared",
        "aligned_products": ["OncoBoost"],
        "restricted_samples": []
    },
    {
        "id": 5,
        "name": "Dr. Robert Chen",
        "specialty": "Neurology",
        "workplace": "Neurological Research Lab",
        "compliance_status": "Suspended",  # Sample distribution suspended
        "aligned_products": ["NeuroFlow"],
        "restricted_samples": ["NeuroFlow 20mg Sample"]
    }
]

MOCK_MATERIALS = [
    {"name": "OncoBoost Phase III Brochure", "product": "OncoBoost", "audience": "Oncology"},
    {"name": "OncoBoost Safety Study PDF", "product": "OncoBoost", "audience": "Oncology"},
    {"name": "CardioShield Efficacy Sheet", "product": "CardioShield", "audience": "Cardiology"},
    {"name": "DiabeCare Patient Guidelines", "product": "DiabeCare", "audience": "Endocrinology"},
    {"name": "NeuroFlow Trial Summary", "product": "NeuroFlow", "audience": "Neurology"}
]

MOCK_SAMPLES = [
    {"name": "OncoBoost 50mg Starter Pack", "product": "OncoBoost", "max_limit": 2},
    {"name": "CardioShield 10mg Sample Box", "product": "CardioShield", "max_limit": 5},
    {"name": "DiabeCare Test Kits", "product": "DiabeCare", "max_limit": 3},
    {"name": "NeuroFlow 20mg Sample", "product": "NeuroFlow", "max_limit": 1}
]

def search_hcp(query: str):
    """Search for HCPs by name or specialty (case-insensitive)"""
    query = query.lower()
    results = []
    for hcp in MOCK_HCPS:
        if query in hcp["name"].lower() or query in hcp["specialty"].lower():
            results.append(hcp)
    return results

def get_hcp_by_name(name: str):
    """Find exact or closest matching HCP by name"""
    name_clean = name.lower().replace("dr.", "").strip()
    for hcp in MOCK_HCPS:
        hcp_clean = hcp["name"].lower().replace("dr.", "").strip()
        if name_clean in hcp_clean or hcp_clean in name_clean:
            return hcp
    return None

def verify_materials(materials: list):
    """Verify if the shared materials exist in the CRM system"""
    valid = []
    invalid = []
    for m in materials:
        match = None
        for mock_m in MOCK_MATERIALS:
            if m.lower() in mock_m["name"].lower():
                match = mock_m["name"]
                break
        if match:
            valid.append(match)
        else:
            invalid.append(m)
    return valid, invalid

def verify_samples(samples: list):
    """Verify and fetch sample limits"""
    valid = {}
    invalid = []
    for s in samples:
        match = None
        for mock_s in MOCK_SAMPLES:
            if s.lower() in mock_s["name"].lower() or mock_s["name"].lower() in s.lower():
                match = mock_s
                break
        if match:
            valid[match["name"]] = match["max_limit"]
        else:
            invalid.append(s)
    return valid, invalid
