# Smart e-KYC System

AI-powered identity verification system with multi-layer document validation and biometric matching.

## 🎯 Overview

This system provides **two approaches** for KYC verification:
1. **Online Mode**: Uses Google Gemini AI (requires internet + API key)
2. **Offline Mode**: Uses Ollama with local LLM models (fully offline)

## 📋 Requirements

### Software & Applications
- **Python 3.10+**
- **MySQL Server** (for database)
- **Ollama** (optional, for offline mode) - [Download](https://ollama.com/download)

### Python Modules
```bash
pip install flask google-generativeai deepface mysql-connector-python opencv-python pillow ollama
```

### Ollama Models (for offline mode)
```bash
ollama pull llama3.2-vision:11b
```

### API Keys (for online mode)
- **Google Gemini API Key** - [Get here](https://aistudio.google.com/apikey)

## 🏗️ Project Structure

```
kuhac26/
├── alternatemode/              # ONLINE: Gemini AI OCR
│   ├── ai_aadhar_front.py     # Extract Aadhaar front
│   ├── ai_aadhar_back.py      # Extract Aadhaar back
│   └── ai_pan_front.py        # Extract PAN card
│
├── offline_ocr/               # OFFLINE: Ollama OCR
│   ├── one_all_ocr/          # Step 1: Extract raw text from image
│   │   ├── aadhar_front.py
│   │   ├── aadhar_back.py
│   │   └── pan_front.py
│   └── two_after_ocr/        # Step 2: Parse structured data from text
│       ├── aadhar_front.py
│       ├── aadhar_back.py
│       └── pan_front.py
│
├── three_all_validator/       # Validate document format
│   ├── aadhar_front.py       # Check Aadhaar number format
│   └── pan_front.py          # Check PAN number format
│
├── four_matcher/             # Cross-verify documents
│   ├── aadhar_front_back.py # Match front & back Aadhaar
│   └── aadhar_pan.py        # Match Aadhaar & PAN data
│
├── face_match/               # Face biometric verification
│   ├── extract_face.py      # Extract face from image
│   └── compare_faces.py     # Compare faces using DeepFace
│
├── identity_gate/            # OTP & KBA verification
│   ├── otp_verification.py  # Generate & verify OTP
│   └── kba_verification.py  # Knowledge-based questions
│
├── risk_scoring/             # Calculate risk score (0-100)
│   └── risk_engine.py       # Weighted scoring system
│
├── decision_engine/          # Final decision logic
│   └── decision_maker.py    # Approve/Reject/Manual Review
│
├── database_layer/           # MySQL operations
│   └── kyc_database.py      # Store & retrieve records
│
└── web_app/                  # Flask web application
    ├── app.py               # Main Flask server
    ├── templates/           # HTML pages
    │   ├── index.html       # Home page
    │   ├── application.html # KYC form
    │   └── records.html     # Search records
    └── static/              # CSS, JS, images
        ├── css/style.css
        └── js/
            ├── main.js      # Utilities
            └── application.js # KYC logic
```

## 🔄 Two Approaches Explained

### 1️⃣ Online Mode (alternatemode/)
- Uses **Google Gemini AI** for OCR
- Requires **internet connection**
- Requires **API key**
- **Faster** and more accurate
- Single-step extraction

**Flow:**
```
Image → Gemini AI → Structured JSON (name, DOB, number)
```

### 2️⃣ Offline Mode (offline_ocr/)
- Uses **Ollama** with local LLM
- **No internet** required
- **No API key** needed
- Two-step process

**Flow:**
```
Image → Ollama (Step 1: Extract all text) → Raw OCR text
      → Ollama (Step 2: Parse text) → Structured JSON
```

## 🌐 Web App Flow

```
┌─────────────────────────────────────────────────────────────┐
│                         HOME PAGE                            │
│                    (index.html)                              │
│                                                              │
│  ┌──────────────────┐        ┌──────────────────┐          │
│  │  New Application │        │  Search Records  │          │
│  │   (Start KYC)    │        │  (By Ticket ID)  │          │
│  └────────┬─────────┘        └────────┬─────────┘          │
└───────────┼──────────────────────────┼────────────────────┘
            │                          │
            ▼                          ▼
┌───────────────────────┐    ┌──────────────────────┐
│  NEW KYC APPLICATION  │    │   SEARCH RECORDS     │
│  (application.html)   │    │   (records.html)     │
│                       │    │                      │
│  Step 1: Name Entry   │    │  Enter Ticket ID     │
│  Step 2: Aadhaar      │    │  View Full Report    │
│  Step 3: PAN          │    │  - Name              │
│  Step 4: OTP          │    │  - Aadhaar Number    │
│  Step 5: Face         │    │  - PAN Number        │
│  Step 6: KBA          │    │  - Risk Score        │
│  Step 7: Result       │    │  - Decision          │
│         │             │    │  - Reasons           │
│         ▼             │    └──────────────────────┘
│  ┌─────────────────┐ │
│  │  Final Report   │ │
│  │  - Ticket ID    │ │
│  │  - Score: X/100 │ │
│  │  - Decision     │ │
│  │  - Breakdown    │ │
│  └─────────────────┘ │
└───────────────────────┘
```

## ✅ Validation Rules

### Aadhaar Validation (three_all_validator/aadhar_front.py)
1. **Government Text**: Must contain "Government of India"
2. **Number Length**: Exactly 12 digits
3. **Number Format**: Only numeric characters
4. **First Digit**: Cannot be 0 or 1
5. **Pattern Check**: No sequential (123456789012) or repeated (111111111111) patterns

### PAN Validation (three_all_validator/pan_front.py)
1. **Number Length**: Exactly 10 characters
2. **Format**: ABCDE1234F
   - First 5: Uppercase letters
   - Next 4: Digits
   - Last 1: Uppercase letter
3. **Fourth Character**: Must be 'P' (for individual)

## 🔗 Matching Rules

### Aadhaar Front-Back Match (four_matcher/aadhar_front_back.py)
- **Aadhaar Number**: Front and back must have same 12-digit number
- **Name**: Must match exactly (case-insensitive)
- **DOB**: Must match exactly

### Aadhaar-PAN Match (four_matcher/aadhar_pan.py)
- **Name**: Must match exactly (case-insensitive)
- **DOB**: Must match exactly (DD/MM/YYYY format)

### Face Match (face_match/compare_faces.py)
- **Model**: Facenet512 with cosine distance
- **Threshold**: Distance ≤ 0.5 for approval
- **Scoring**:
  - Distance ≤ 0.3: 25 points (Excellent)
  - Distance ≤ 0.4: 23 points (Very Good)
  - Distance ≤ 0.5: 20 points (Good)
  - Distance ≤ 0.6: 15 points (Fair)
  - Distance ≤ 0.7: 10 points (Poor)
  - Distance > 0.7: 5 points (Very Poor)

## 🚀 Setup & Run

### 1. Configure Database
Edit `database_layer/kyc_database.py`:
```python
host='localhost'
user='root'
password='your_password'
database='kyc_system'
```

### 2. Set API Key (for online mode)
Edit `web_app/app.py`:
```python
API_KEY = "your_gemini_api_key"
```
Or set environment variable:
```bash
export GEMINI_API_KEY="your_key"
```

### 3. Run Application
```bash
cd web_app
python app.py
```

Open: `http://127.0.0.1:5000`

## 📊 Verification Flow

1. **Name Entry** → Store applicant name
2. **Aadhaar Upload** → OCR + Validate + Match front/back (2 attempts)
3. **PAN Upload** → OCR + Validate + Match with Aadhaar (2 attempts)
4. **OTP Verification** → Generate & verify 6-digit OTP
5. **Face Verification** → Extract face + Compare with Aadhaar photo (3 attempts)
6. **KBA** → Answer 2/3 questions correctly
7. **Decision** → Calculate score + Generate report

## 🎯 Scoring System (Total: 100 points)

| Component | Points | Criteria |
|-----------|--------|----------|
| OTP Verified | 20 | OTP matches |
| PAN Valid | 20 | Format valid + matches Aadhaar |
| Name Match | 20 | Aadhaar-PAN name match |
| Face Match | 25 | Distance-based (see above) |
| KBA Correct | 15 | 2/3 questions correct |

## ✅ Decision Logic

### Approval Criteria
- Face distance ≤ 0.5 **AND**
- Risk score ≥ 75 **AND**
- Identity Gate passed (OTP + KBA)

### Rejection Criteria
- Face distance > 0.6 **OR**
- Identity Gate failed **OR**
- Face verification failed 3 times

### Manual Review
- Face distance between 0.5 and 0.6 **OR**
- Risk score between 65 and 75 **OR**
- Edge cases

## 🔧 Key Features

- ✅ Dual mode: Online (Gemini) + Offline (Ollama)
- ✅ Multi-layer verification (6 steps)
- ✅ Face biometric matching (DeepFace)
- ✅ Document cross-validation
- ✅ Risk scoring engine
- ✅ MySQL database with unique ticket IDs
- ✅ Retry limits (2 for docs, 3 for face)
- ✅ Skip functionality for testing
- ✅ Real-time camera monitoring
- ✅ Multiple face detection warning

## 📝 License

MIT License

## ⚠️ Disclaimer

This is a demonstration project. Not production-ready.
