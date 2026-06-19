from google import genai
from PIL import Image

def extract_aadhar_back(image_path, api_key):
    client = genai.Client(api_key=api_key)
    
    prompt = """Analyze this Aadhaar card back image and extract:
    - number_12_digit: 12-digit Aadhaar number (remove all spaces and dashes)
    - address: complete address if visible
    - city: city name
    - state: state name
    - pincode: 6-digit pincode
    
    Return ONLY a valid JSON object with these exact keys. No markdown, no explanations."""
    
    img = Image.open(image_path)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[prompt, img]
    )
    return response.text
