def match_aadhar_pan(aadhar_data, pan_data):
    errors = []
    
    # Match name
    aadhar_name = aadhar_data.get('name', '').strip().lower()
    pan_name = pan_data.get('name', '').strip().lower()
    
    if aadhar_name != pan_name:
        errors.append(f"Name mismatch: Aadhaar={aadhar_name}, PAN={pan_name}")
    
    # Match DOB
    aadhar_dob = aadhar_data.get('dob', '').strip()
    pan_dob = pan_data.get('dob', '').strip()
    
    if aadhar_dob != pan_dob:
        errors.append(f"DOB mismatch: Aadhaar={aadhar_dob}, PAN={pan_dob}")
    
    return {"match": len(errors) == 0, "errors": errors}
