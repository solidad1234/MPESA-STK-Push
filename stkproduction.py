import requests
import base64
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()





class DarajaProduction:
    def __init__(self):
        self.consumer_key = os.getenv("PROD_CONSUMER_KEY")
        self.consumer_secret = os.getenv("PROD_CONSUMER_SECRET")
        self.business_shortcode = os.getenv("PROD_SHORTCODE")
        self.passkey = os.getenv("PROD_PASSKEY")
        
        # PRODUCTION URL - Different from sandbox
        self.base_url = 'https://api.safaricom.co.ke'  # Note: NO 'sandbox'
        
        # PRODUCTION CALLBACK URLs - Must be HTTPS and publicly accessible
        self.callback_url = os.getenv("PROD_CALLBACK")  
    
    def get_access_token(self):
        """Generate production access token"""
        credentials = f"{self.consumer_key}:{self.consumer_secret}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        url = f"{self.base_url}/oauth/v1/generate?grant_type=client_credentials"
        headers = {
            'Authorization': f'Basic {encoded_credentials}',
            'Content-Type': 'application/json'
        }
        
        try:
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                token_data = response.json()
                print(f"✅ Production access token generated!")
                return token_data['access_token']
            else:
                print(f"❌ Error getting production token: {response.status_code}")
                print(f"Response: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Exception: {e}")
            return None
    
    def generate_password(self):
        """Generate password for production STK push"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        password_string = f"{self.business_shortcode}{self.passkey}{timestamp}"
        password = base64.b64encode(password_string.encode()).decode('utf-8')
        return password, timestamp
    
    def production_stk_push(self, phone_number, amount, account_reference="", transaction_desc="Payment"):
        """Production STK Push - REAL MONEY!"""
        print(f"🚨 PRODUCTION STK Push to {phone_number} for KES {amount}")
        print("⚠️  This will deduct REAL money!")
        
        token = self.get_access_token()
        if not token:
            print("❌ Cannot proceed without access token")
            return
        
        password, timestamp = self.generate_password()
        
        url = f"{self.base_url}/mpesa/stkpush/v1/processrequest"
        payload = {
            "BusinessShortCode": self.business_shortcode,
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": str(amount),
            "PartyA": phone_number,
            "PartyB": self.business_shortcode,
            "PhoneNumber": phone_number,
            "CallBackURL": self.callback_url,  # Your production callback
            "AccountReference": account_reference,
            "TransactionDesc": transaction_desc
        }
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}"
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers)
            
            if response.text.strip():
                result = response.json()
                
                if response.status_code == 200 and result.get('ResponseCode') == '0':
                    print("✅ Production STK Push successful!")
                    print(f"Merchant Request ID: {result.get('MerchantRequestID')}")
                    print(f"Checkout Request ID: {result.get('CheckoutRequestID')}")
                    print("📱 Customer will receive M-Pesa prompt!")
                    return result
                else:
                    print("❌ Production STK Push failed!")
                    print(f"Error: {result.get('errorMessage')}")
                    return result
            else:
                print("❌ Empty response from production API")
                return None
                
        except Exception as e:
            print(f"❌ Production API Exception: {e}")
            return None



def main():
    print("🚨 PRODUCTION ENVIRONMENT - REAL MONEY TRANSACTIONS!")
    print("=" * 60)
    
    # Initialize production class
    prod = DarajaProduction()
    
    print("⚠️  BEFORE GOING LIVE, ENSURE YOU HAVE:")
    print("1. ✅ Production Consumer Key & Secret")
    print("2. ✅ Production Passkey (from Safaricom email)")
    print("3. ✅ Your actual Paybill/Till number")
    print("4. ✅ HTTPS callback URL that's publicly accessible")
    print("5. ✅ Proper error handling and logging")
    print("6. ✅ Database to store transaction records")
    print("7. ✅ Customer notification system")
    print("\n" + "=" * 60)
    
    # Test production token generation
    print("Testing production access token...")
    token = prod.get_access_token()
    
    if token:
        print("✅ Production credentials working!")
        print("🚀 Ready for live transactions!")
    else:
        print("❌ Production setup incomplete")

if __name__ == "__main__":
    main()