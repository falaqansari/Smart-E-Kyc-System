from flask import Flask, render_template, request, jsonify, session
import sys
import os
import json
import uuid
sys.path.append('..')

from alternatemode.ai_aadhar_front import extract_aadhar_front
from alternatemode.ai_aadhar_back import extract_aadhar_back
from alternatemode.ai_pan_front import extract_pan_front
from three_all_validator.aadhar_front import validate_aadhar_front
from three_all_validator.pan_front import validate_pan_front
from four_matcher.aadhar_front_back import match_aadhar_front_back
from four_matcher.aadhar_pan import match_aadhar_pan
from face_match.extract_face import extract_face
from face_match.compare_faces import compare_faces
from identity_gate.identity_gate import IdentityGate
from risk_scoring.risk_engine import RiskScoringEngine
from decision_engine.decision_maker import DecisionEngine
from database_layer.kyc_database import KYCDatabase

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this in production
API_KEY = os.getenv('GEMINI_API_KEY', 'YOUR_API_KEY_HERE')

if API_KEY == "YOUR_API_KEY_HERE":
    print("\n⚠️  WARNING: No valid Gemini API key found!")
    print("Please set GEMINI_API_KEY environment variable or update API_KEY in app.py")
    print("Get your API key from: https://aistudio.google.com/apikey\n")

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/application')
def application():
    return render_template('application.html')

@app.route('/records')
def records():
    return render_template('records.html')

@app.route('/demo-result')
def demo_result():
    return render_template('demo_result.html')

@app.route('/api/submit-name', methods=['POST'])
def submit_name():
    print("\n[CHECKPOINT 1] Starting name submission...")
    data = request.json
    session.clear()  # Clear all previous session data for new application
    session['user_name'] = data['name']
    session['session_id'] = str(uuid.uuid4())[:8]
    session['gate'] = {}
    session['kba_passed'] = False
    session['kba_score'] = 0
    session['skipped_steps'] = {}
    
    # Create temp folder if not exists
    os.makedirs('temp_files', exist_ok=True)
    
    print(f"[CHECKPOINT 2] Name saved: {data['name']}, Session ID: {session['session_id']}")
    return jsonify({'success': True})

@app.route('/api/upload-aadhar', methods=['POST'])
def upload_aadhar():
    print("\n[CHECKPOINT 3] Starting Aadhaar upload...")
    front = request.files['front']
    back = request.files['back']
    session_id = session['session_id']
    
    # Track upload attempts
    if 'aadhar_attempts' not in session:
        session['aadhar_attempts'] = 0
    session['aadhar_attempts'] += 1
    
    front_path = f"temp_files/temp_aadhar_front_{session_id}.png"
    back_path = f"temp_files/temp_aadhar_back_{session_id}.png"
    
    print(f"[CHECKPOINT 4] Saving files: {front_path}, {back_path}")
    front.save(front_path)
    back.save(back_path)
    
    print("[CHECKPOINT 5] Calling Gemini API for Aadhaar front...")
    front_data = extract_aadhar_front(front_path, API_KEY)
    print("[CHECKPOINT 6] Aadhaar front extracted")
    
    print("[CHECKPOINT 7] Calling Gemini API for Aadhaar back...")
    back_data = extract_aadhar_back(back_path, API_KEY)
    print("[CHECKPOINT 8] Aadhaar back extracted")
    
    session['aadhar_front'] = json.loads(front_data.replace('```json', '').replace('```', ''))
    session['aadhar_back'] = json.loads(back_data.replace('```json', '').replace('```', ''))
    
    print(f"[DATA DEBUG] Aadhaar Front: {session['aadhar_front']}")
    print(f"[DATA DEBUG] Aadhaar Back: {session['aadhar_back']}")
    
    # Validate Aadhaar immediately after extraction
    print("[CHECKPOINT 8.1] Validating Aadhaar...")
    aadhar_valid = validate_aadhar_front(session['aadhar_front'])
    
    # Check front-back matching
    match_result = match_aadhar_front_back(session['aadhar_front'], session['aadhar_back'])
    
    if not aadhar_valid['valid'] or not match_result['match']:
        errors = aadhar_valid['errors'] + (match_result.get('errors', []) if not match_result['match'] else [])
        print(f"[CHECKPOINT 8.2] Aadhaar validation failed: {errors}")
        
        if session['aadhar_attempts'] >= 2:
            return jsonify({
                'success': False,
                'errors': errors,
                'final_failure': True,
                'message': 'Aadhaar validation failed after 2 attempts. Please restart with correct documents.'
            })
        else:
            return jsonify({
                'success': False,
                'errors': errors,
                'retry': True,
                'attempts': session['aadhar_attempts'],
                'message': f'Aadhaar validation failed. You have {2 - session["aadhar_attempts"]} attempt remaining.'
            })
    
    print("[CHECKPOINT 9] Aadhaar validation passed")
    return jsonify({'success': True})

@app.route('/api/upload-pan', methods=['POST'])
def upload_pan():
    print("\n[CHECKPOINT 10] Starting PAN upload...")
    pan = request.files['pan']
    session_id = session['session_id']
    pan_path = f"temp_files/temp_pan_{session_id}.png"
    
    # Track upload attempts
    if 'pan_attempts' not in session:
        session['pan_attempts'] = 0
    session['pan_attempts'] += 1
    
    print(f"[CHECKPOINT 11] Saving PAN file: {pan_path}")
    pan.save(pan_path)
    
    print("[CHECKPOINT 12] Calling Gemini API for PAN...")
    pan_data = extract_pan_front(pan_path, API_KEY)
    print("[CHECKPOINT 13] PAN extracted")
    
    session['pan'] = json.loads(pan_data.replace('```json', '').replace('```', ''))
    
    print(f"[DATA DEBUG] PAN: {session['pan']}")
    
    print("[CHECKPOINT 14] Validating PAN...")
    pan_valid = validate_pan_front(session['pan'])
    
    # Check Aadhaar-PAN matching
    match_result = match_aadhar_pan(session['aadhar_front'], session['pan'])
    
    if not pan_valid['valid'] or not match_result['match']:
        errors = pan_valid['errors'] + (match_result.get('errors', []) if not match_result['match'] else [])
        print(f"[CHECKPOINT 15] PAN validation failed: {errors}")
        
        if session['pan_attempts'] >= 2:
            return jsonify({
                'success': False,
                'errors': errors,
                'final_failure': True,
                'message': 'PAN validation failed after 2 attempts. Please restart with correct documents.'
            })
        else:
            return jsonify({
                'success': False,
                'errors': errors,
                'retry': True,
                'attempts': session['pan_attempts'],
                'message': f'PAN validation failed. You have {2 - session["pan_attempts"]} attempt remaining.'
            })
    
    print("[CHECKPOINT 16] PAN validation passed")
    return jsonify({'success': True})

@app.route('/api/verify-otp', methods=['POST'])
def verify_otp():
    data = request.json
    
    # Generate OTP if not in session
    if 'otp' not in session:
        gate = IdentityGate()
        otp = gate.otp_verifier.generate_otp()
        session['otp'] = otp
    else:
        otp = session['otp']
    
    # If no OTP provided in request, just return the generated OTP (for display)
    if not data.get('otp'):
        return jsonify({'success': True, 'otp': otp})
    
    # If OTP provided, verify it
    user_otp = str(data.get('otp')).strip()
    stored_otp = str(otp).strip()
    print(f"[OTP DEBUG] User OTP: '{user_otp}' | Stored OTP: '{stored_otp}' | Match: {user_otp == stored_otp}")
    
    if user_otp == stored_otp:
        return jsonify({'success': True, 'otp': otp})
    return jsonify({'success': False, 'otp': otp})

@app.route('/api/verify-face', methods=['POST'])
def verify_face():
    print("\n[CHECKPOINT 17] Starting face verification...")
    
    # Initialize face attempt counter
    if 'face_attempts' not in session:
        session['face_attempts'] = 0
    
    session['face_attempts'] += 1
    print(f"[CHECKPOINT 17.1] Face attempt: {session['face_attempts']}/3")
    
    try:
        selfie = request.files['selfie']
        session_id = session['session_id']
        
        selfie_path = f"temp_files/temp_selfie_{session_id}_{session['face_attempts']}.jpg"
        selfie.save(selfie_path)
        print(f"[CHECKPOINT 17.2] Selfie saved: {selfie_path}")
        
        aadhar_path = f"temp_files/temp_aadhar_front_{session_id}.png"
        aadhar_face_path = f"temp_files/temp_aadhar_face_{session_id}.jpg"
        selfie_face_path = f"temp_files/temp_selfie_face_{session_id}_{session['face_attempts']}.jpg"
        
        print("[CHECKPOINT 18] Extracting face from Aadhaar...")
        aadhar_result = extract_face(aadhar_path, aadhar_face_path, is_id_card=True)
        if not aadhar_result:
            print("[CHECKPOINT 18] ERROR: No face found in Aadhaar")
            return jsonify({'match': False, 'error': 'No face detected in Aadhaar card'})
        print(f"[CHECKPOINT 18] Aadhaar face extracted: {aadhar_face_path}")
        
        print("[CHECKPOINT 19] Extracting face from selfie...")
        selfie_result = extract_face(selfie_path, selfie_face_path, is_id_card=False)
        if not selfie_result:
            print("[CHECKPOINT 19] ERROR: No face found in selfie")
            return jsonify({'match': False, 'error': 'No face detected in selfie'})
        print(f"[CHECKPOINT 19] Selfie face extracted: {selfie_face_path}")
        
        print("[CHECKPOINT 20] Verifying face (may take 30-60 seconds)...")
        result = compare_faces(aadhar_face_path, selfie_face_path)
        
        # Enhanced logging for face match debugging
        print(f"[FACE DEBUG] Raw DeepFace result: {result}")
        print(f"[FACE DEBUG] Match status: {result.get('match', False)}")
        print(f"[FACE DEBUG] Distance: {result.get('distance', 'N/A')}")
        print(f"[FACE DEBUG] Threshold: {result.get('tolerance', 'N/A')}")
        
        # Convert numpy types to Python native types for JSON serialization
        if result:
            result = {
                'match': bool(result.get('match', False)),
                'distance': float(result.get('distance', 1.0)),
                'confidence': float(result.get('confidence', 0.0)) if 'confidence' in result else None,
                'tolerance': float(result.get('tolerance', 0.0)) if 'tolerance' in result else None,
                'model': str(result.get('model', 'unknown')),
                'attempts': session['face_attempts'],
                'max_attempts': 3
            }
        
        # Check if face match failed and attempts remaining
        if not result.get('match', False) and session['face_attempts'] < 3:
            result['retry'] = True
            result['message'] = f"Face verification failed. You have {3 - session['face_attempts']} attempts remaining."
            print(f"[CHECKPOINT 21] Face match failed, {3 - session['face_attempts']} attempts remaining")
        elif not result.get('match', False) and session['face_attempts'] >= 3:
            result['retry'] = False
            result['final_failure'] = True
            result['message'] = "Face verification failed after 3 attempts."
            session['face_final_result'] = 'FAILED_3_ATTEMPTS'
            print("[CHECKPOINT 21] Face match failed after 3 attempts - FINAL FAILURE")
        else:
            result['retry'] = False
            result['message'] = "Face verification successful."
            session['face_final_result'] = 'SUCCESS'
            print("[CHECKPOINT 21] Face match successful")
        
        session['face_result'] = result
        print(f"[CHECKPOINT 21] Face verification completed - Match: {result.get('match')}, Distance: {result.get('distance')}")
        
        return jsonify(result)
    except Exception as e:
        print(f"[CHECKPOINT ERROR] Face verification failed: {str(e)}")
        return jsonify({'match': False, 'error': str(e), 'attempts': session.get('face_attempts', 0), 'max_attempts': 3})

@app.route('/api/verify-kba', methods=['POST'])
def verify_kba():
    print("\n[CHECKPOINT KBA] Starting KBA verification...")
    data = request.json
    gate = IdentityGate()
    
    # Set correct answers from session data
    aadhar_data = session.get('aadhar_front', {})
    pan_data = session.get('pan', {})
    
    print(f"[CHECKPOINT KBA] Setting answers from session - DOB: {aadhar_data.get('dob')}, Aadhaar: {aadhar_data.get('number_12_digit')}, PAN: {pan_data.get('pan_number_10_digit')}")
    
    gate.kba_verifier.set_correct_answers(
        aadhar_data.get('dob', ''),
        aadhar_data.get('number_12_digit', ''),
        pan_data.get('pan_number_10_digit', '')
    )
    
    result = gate.verify_kba(data)
    print(f"[CHECKPOINT KBA] KBA result: {result}")
    
    # Store KBA status in session
    session['kba_passed'] = result.get('passed', False)
    session['kba_score'] = result.get('correct', 0)
    print(f"[CHECKPOINT KBA] Stored in session - Passed: {session['kba_passed']}, Score: {session['kba_score']}")
    
    return jsonify(result)

@app.route('/api/generate-report', methods=['POST'])
def generate_report():
    print("\n[CHECKPOINT 22] Starting report generation...")
    
    # Get skipped steps
    skipped_steps = session.get('skipped_steps', {})
    print(f"[CHECKPOINT 22.1] Skipped steps: {skipped_steps}")
    print(f"[DEBUG] OTP skipped: {skipped_steps.get('otp', False)}")
    print(f"[DEBUG] PAN skipped: {skipped_steps.get('pan', False)}")
    print(f"[DEBUG] Aadhar skipped: {skipped_steps.get('aadhar', False)}")
    
    # Get KBA status from session - 0 if skipped
    kba_passed = session.get('kba_passed', False) if not skipped_steps.get('kba') else False
    print(f"[CHECKPOINT 23] KBA status: {kba_passed}")
    
    # Calculate face distance - 1.0 (worst) if skipped
    face_distance = 1.0 if skipped_steps.get('face') else session.get('face_result', {}).get('distance', 1.0)
    
    print("[CHECKPOINT 24] Calculating risk score...")
    risk_engine = RiskScoringEngine()
    
    otp_verified = not skipped_steps.get('otp', False)
    pan_valid = not skipped_steps.get('pan', False)
    name_match = not skipped_steps.get('aadhar', False)
    
    print(f"[DEBUG] otp_verified: {otp_verified}")
    print(f"[DEBUG] pan_valid: {pan_valid}")
    print(f"[DEBUG] name_match: {name_match}")
    
    risk_result = risk_engine.calculate_score({
        "otp_verified": otp_verified,
        "pan_valid": pan_valid,
        "name_match": name_match,
        "kba_correct": kba_passed
    }, face_distance=face_distance)
    print(f"[CHECKPOINT 25] Risk score: {risk_result['total_score']}/100")
    
    print("[CHECKPOINT 26] Making decision...")
    decision_engine = DecisionEngine()
    decision = decision_engine.make_decision(
        risk_result['total_score'],
        face_distance,
        kba_passed
    )
    print(f"[CHECKPOINT 27] Decision: {decision['decision']}")
    
    print("[CHECKPOINT 28] Saving to database...")
    db = KYCDatabase()
    save_result = db.insert_record({
        "name": session.get('user_name', 'Unknown'),
        "aadhar_number": session.get('aadhar_front', {}).get('number_12_digit', 'N/A') if not skipped_steps.get('aadhar') else 'SKIPPED',
        "pan_number": session.get('pan', {}).get('pan_number_10_digit', 'N/A') if not skipped_steps.get('pan') else 'SKIPPED',
        "face_match_score": face_distance,
        "risk_score": risk_result['total_score'],
        "decision": decision['decision'],
        "decision_reasons": decision['reasons']
    })
    print(f"[CHECKPOINT 29] Saved with Ticket ID: {save_result['ticket_id']}")
    print("[CHECKPOINT 30] Report generation completed\n")
    
    return jsonify({
        'ticket_id': save_result['ticket_id'],
        'risk_result': risk_result,
        'decision': decision
    })

@app.route('/api/search-record', methods=['POST'])
def search_record():
    try:
        data = request.json
        ticket_id = data.get('ticket_id', '').strip().upper()
        
        if not ticket_id:
            return jsonify({'error': 'Ticket ID required'})
        
        db = KYCDatabase()
        record = db.get_record(ticket_id)
        
        if record and 'error' not in record:
            # Convert decision_reasons from string to list
            if 'decision_reasons' in record and isinstance(record['decision_reasons'], str):
                record['decision_reasons'] = record['decision_reasons'].split(', ')
            return jsonify(record)
        else:
            return jsonify({'error': 'Not found'})
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/skip-step', methods=['POST'])
def skip_step():
    data = request.json
    step = data.get('step')
    
    if 'skipped_steps' not in session:
        session['skipped_steps'] = {}
    
    # Modify the dict and reassign to trigger session save
    skipped = session['skipped_steps']
    skipped[step] = True
    session['skipped_steps'] = skipped
    session.modified = True
    
    print(f"[SKIP] Step {step} marked as skipped")
    print(f"[SKIP DEBUG] Current skipped_steps: {session['skipped_steps']}")
    
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
