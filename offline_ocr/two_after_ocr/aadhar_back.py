import ollama

def extract_aadhar_back(ocr_text):
    prompt = f"""From this OCR text, extract and create JSON:
    - number_12_digit: 12-digit Aadhaar number (remove spaces/dashes)
    
    OCR Text: {ocr_text}
    
    Return JSON only."""
    
    response = ollama.chat(
        model='llama3.2-vision:11b',
        messages=[{'role': 'user', 'content': prompt}]
    )
    
    return response['message']['content']
