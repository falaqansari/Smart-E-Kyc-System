import re

def validate_aadhar_front(data):
    errors = []
    
    # Check Government of India text
    if 'government_text' not in data:
        errors.append("Government text not found")
    elif 'government of india' not in data['government_text'].lower():
        errors.append("Government of India text not found")
    
    # Check Aadhaar number
    if 'number_12_digit' in data:
        num = re.sub(r'[\s\-]', '', data['number_12_digit'])
        
        if len(num) != 12:
            errors.append("Aadhaar number must be 12 digits")
        elif not num.isdigit():
            errors.append("Aadhaar number must be numeric only")
        elif num[0] in ['0', '1']:
            errors.append("First digit cannot be 0 or 1")
        elif num == '123456789012' or num == num[0]*12:
            errors.append("Invalid sequential/repeated pattern")
    else:
        errors.append("Aadhaar number not found")
    
    return {"valid": len(errors) == 0, "errors": errors}
