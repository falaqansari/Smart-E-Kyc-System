import mysql.connector
import random
import string
from datetime import datetime

class KYCDatabase:
    def __init__(self, host='localhost', user='root', password='your_password', database='kyc_system'):
        self.config = {'host': host, 'user': user, 'password': password, 'database': database}
        self.create_database()
        self.create_tables()
    
    def generate_ticket_id(self):
        letters = ''.join(random.choices(string.ascii_uppercase, k=4))
        digits = ''.join(random.choices(string.digits, k=4))
        return letters + digits
    
    def create_database(self):
        try:
            conn = mysql.connector.connect(host=self.config['host'], user=self.config['user'], password=self.config['password'])
            cursor = conn.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.config['database']}")
            conn.commit()
            cursor.close()
            conn.close()
        except Exception as e:
            print(f"Error: {e}")
    
    def create_tables(self):
        try:
            conn = mysql.connector.connect(**self.config)
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS kyc_records (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    ticket_id VARCHAR(8) UNIQUE NOT NULL,
                    user_name VARCHAR(255),
                    aadhar_number VARCHAR(12),
                    pan_number VARCHAR(10),
                    face_match_score FLOAT,
                    risk_score INT,
                    decision VARCHAR(20),
                    decision_reasons TEXT,
                    timestamp VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
            cursor.close()
            conn.close()
            print("✓ Database and table created successfully")
        except Exception as e:
            print(f"Error: {e}")
    
    def insert_record(self, kyc_data):
        try:
            conn = mysql.connector.connect(**self.config)
            cursor = conn.cursor()
            ticket_id = self.generate_ticket_id()
            timestamp = datetime.now().isoformat()
            cursor.execute('''
                INSERT INTO kyc_records (
                    ticket_id, user_name, aadhar_number, pan_number,
                    face_match_score, risk_score, decision, decision_reasons, timestamp
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (
                ticket_id,
                kyc_data.get("name"),
                kyc_data.get("aadhar_number"),
                kyc_data.get("pan_number"),
                kyc_data.get("face_match_score", 0.0),
                kyc_data.get("risk_score", 0),
                kyc_data.get("decision"),
                ", ".join(kyc_data.get("decision_reasons", [])),
                timestamp
            ))
            conn.commit()
            cursor.close()
            conn.close()
            return {"ticket_id": ticket_id, "timestamp": timestamp, "saved": True}
        except Exception as e:
            return {"saved": False, "error": str(e)}
    
    def get_record(self, ticket_id):
        try:
            conn = mysql.connector.connect(**self.config)
            cursor = conn.cursor(dictionary=True)
            cursor.execute('SELECT * FROM kyc_records WHERE ticket_id = %s', (ticket_id,))
            record = cursor.fetchone()
            cursor.close()
            conn.close()
            return record
        except Exception as e:
            return {"error": str(e)}
    
    def get_all_records(self, limit=100):
        try:
            conn = mysql.connector.connect(**self.config)
            cursor = conn.cursor(dictionary=True)
            cursor.execute('SELECT * FROM kyc_records ORDER BY created_at DESC LIMIT %s', (limit,))
            records = cursor.fetchall()
            cursor.close()
            conn.close()
            return records
        except Exception as e:
            return {"error": str(e)}
