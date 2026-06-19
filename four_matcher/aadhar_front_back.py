import re

def match_aadhar_front_back(front_data, back_data):
    errors = []
    
    # Extract and clean Aadhaar numbers
    front_num = re.sub(r'[\s\-]', '', front_data.get('number_12_digit', ''))
    back_num = re.sub(r'[\s\-]', '', back_data.get('number_12_digit', ''))
    
    if front_num != back_num:
        errors.append(f"Aadhaar number mismatch: Front={front_num}, Back={back_num}")
    
    return {"match": len(errors) == 0, "errors": errors}
