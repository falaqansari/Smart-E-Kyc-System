import ollama

def extract_pan_front(ocr_text):
    prompt = f"""From this OCR text, extract and create JSON:
    - name: person's name
    - father_or_husband_name: father's/husband's name
    - dob: date of birth (DD/MM/YYYY format)
    - pan_number_10_digit: 10-character PAN number
    - government_text: "Government of India" or "GOVT. OF INDIA" if present
    
    OCR Text: {ocr_text}
    
    Return JSON only."""
    
    response = ollama.chat(
        model='llama3.2-vision:11b',
        messages=[{'role': 'user', 'content': prompt}]
    )
    
    return response['message']['content']
