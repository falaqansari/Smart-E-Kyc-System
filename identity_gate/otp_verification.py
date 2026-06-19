import random

class OTPVerification:
    def __init__(self, max_attempts=3):
        self.max_attempts = max_attempts
        self.otp = None
        self.attempts = 0
        
    def generate_otp(self):
        self.otp = str(random.randint(100000, 999999))
        self.attempts = 0
        return self.otp
    
    def verify_otp(self, user_otp):
        self.attempts += 1
        if self.attempts > self.max_attempts:
            return {"verified": False, "error": "Maximum attempts exceeded", "attempts_left": 0}
        if user_otp == self.otp:
            return {"verified": True, "attempts_used": self.attempts}
        else:
            return {"verified": False, "error": "Invalid OTP", "attempts_left": self.max_attempts - self.attempts}
