import ollama

def extract_aadhar_front(ocr_text):
    prompt = f"""Extract ONLY these fields from the OCR text. Return ONLY valid JSON, no explanations:

{{
  "name": "full name",
  "dob": "DD/MM/YYYY",
  "gender": "Male or Female",
  "number_12_digit": "12 digits without spaces",
  "government_text": "Government of India if found"
}}

OCR Text:
{ocr_text}

Return ONLY the JSON object, nothing else."""
    
    response = ollama.chat(
        model='llama3.2-vision:11b',
        messages=[{'role': 'user', 'content': prompt}]
    )
    
    return response['message']['content']
