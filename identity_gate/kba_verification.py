class KnowledgeBasedAuth:
    def __init__(self):
        self.questions = [
            "What is your Date of Birth (DD/MM/YYYY)?",
            "What are the middle 4 digits of your Aadhaar number?",
            "What are the 4 numeric digits of your PAN number?"
        ]
        self.correct_answers = {}
        
    def set_correct_answers(self, dob, aadhar_number, pan_number):
        # Clean and extract answers
        aadhar_clean = str(aadhar_number).replace(" ", "").replace("-", "")
        middle_4_aadhar = aadhar_clean[4:8] if len(aadhar_clean) >= 8 else ""
        pan_digits = str(pan_number)[5:9] if len(str(pan_number)) >= 9 else ""
        
        self.correct_answers = {
            "dob": str(dob).strip().lower(),
            "aadhar_middle_4": middle_4_aadhar,
            "pan_digits": pan_digits
        }
        
        print(f"[KBA DEBUG] Set answers - DOB: {self.correct_answers['dob']}, Aadhaar middle: {middle_4_aadhar}, PAN digits: {pan_digits}")
    
    def verify_answers(self, user_answers):
        correct = 0
        total = 3
        details = {}
        
        # DOB check (case insensitive)
        user_dob = str(user_answers.get("dob", "")).strip().lower()
        if user_dob == self.correct_answers.get("dob", ""):
            correct += 1
            details["dob"] = "correct"
        else:
            details["dob"] = "incorrect"
            print(f"[KBA DEBUG] DOB mismatch - User: '{user_dob}' vs Correct: '{self.correct_answers.get('dob', '')}'")
        
        # Aadhaar middle 4 digits check
        user_aadhar = str(user_answers.get("aadhar_middle_4", "")).strip()
        if user_aadhar == self.correct_answers.get("aadhar_middle_4", ""):
            correct += 1
            details["aadhar_middle_4"] = "correct"
        else:
            details["aadhar_middle_4"] = "incorrect"
            print(f"[KBA DEBUG] Aadhaar mismatch - User: '{user_aadhar}' vs Correct: '{self.correct_answers.get('aadhar_middle_4', '')}'")
        
        # PAN digits check
        user_pan = str(user_answers.get("pan_digits", "")).strip()
        if user_pan == self.correct_answers.get("pan_digits", ""):
            correct += 1
            details["pan_digits"] = "correct"
        else:
            details["pan_digits"] = "incorrect"
            print(f"[KBA DEBUG] PAN mismatch - User: '{user_pan}' vs Correct: '{self.correct_answers.get('pan_digits', '')}'")
        
        passed = correct >= 2
        print(f"[KBA DEBUG] Final result - Correct: {correct}/{total}, Passed: {passed}")
        return {"passed": passed, "correct": correct, "total": total, "score": (correct / total) * 100, "details": details}
