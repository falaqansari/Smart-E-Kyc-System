import re

def validate_pan_front(data):
    errors = []
    
    # Check GOVT. OF INDIA text
    if 'government_text' not in data:
        errors.append("Government text not found")
    else:
        gov_text = data['government_text'].upper().replace('.', '')
        if 'GOVT OF INDIA' not in gov_text and 'GOVERNMENT OF INDIA' not in gov_text:
            errors.append("GOVT. OF INDIA text not found")
    
    # Check PAN number
    if 'pan_number_10_digit' in data:
        pan = data['pan_number_10_digit'].replace('-', '').replace(' ', '').upper()
        
        if len(pan) != 10:
            errors.append("PAN must be 10 characters")
        elif not re.match(r'^[A-Z]{5}[0-9]{4}[A-Z]$', pan):
            errors.append("Invalid PAN format (AAAAA9999A)")
        elif pan[3] not in 'PCFHATBLJG':
            errors.append("Invalid 4th character (holder type)")
        elif pan == pan[0]*10:
            errors.append("Invalid repeated pattern")
        else:
            # Validate 5th character matches surname first letter
            if 'name' in data:
                name = data['name'].strip().upper()
                if name:
                    # Get last word as surname
                    surname = name.split()[-1] if ' ' in name else name
                    if pan[4] != surname[0]:
                        errors.append(f"5th character '{pan[4]}' doesn't match surname first letter '{surname[0]}'")
    else:
        errors.append("PAN number not found")
    
    return {"valid": len(errors) == 0, "errors": errors}
