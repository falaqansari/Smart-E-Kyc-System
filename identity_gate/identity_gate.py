from identity_gate.otp_verification import OTPVerification
from identity_gate.kba_verification import KnowledgeBasedAuth

class IdentityGate:
    def __init__(self):
        self.otp_verifier = OTPVerification()
        self.kba_verifier = KnowledgeBasedAuth()
        self.gate_status = {"otp_verified": False, "kba_passed": False, "gate_passed": False}
    
    def verify_otp(self, user_otp):
        result = self.otp_verifier.verify_otp(user_otp)
        self.gate_status["otp_verified"] = result.get("verified", False)
        return result
    
    def verify_kba(self, user_answers):
        result = self.kba_verifier.verify_answers(user_answers)
        self.gate_status["kba_passed"] = result.get("passed", False)
        return result
    
    def check_gate(self):
        self.gate_status["gate_passed"] = self.gate_status["otp_verified"] and self.gate_status["kba_passed"]
        return {
            "passed": self.gate_status["gate_passed"],
            "otp_verified": self.gate_status["otp_verified"],
            "kba_passed": self.gate_status["kba_passed"],
            "message": "Identity Gate Passed" if self.gate_status["gate_passed"] else "Identity Gate Failed"
        }
