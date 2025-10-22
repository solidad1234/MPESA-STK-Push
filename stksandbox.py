import requests
import base64
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()



class DarajaTest:
    def __init__(self):
        def get_env(key):
            val = os.getenv(key, "").strip()
            if not val:
                raise ValueError(f"Missing required environment variable: {key}")
            return val

        self.consumer_key = get_env("SANDBOX_CONSUMER_KEY").strip().strip("'").strip('"')
        self.consumer_secret = get_env("SANDBOX_CONSUMER_SECRET").strip().strip("'").strip('"')
        self.business_shortcode = get_env("SANDBOX_SHORTCODE").strip()
        self.passkey = get_env("SANDBOX_PASSKEY").strip()
        self.base_url = 'https://sandbox.safaricom.co.ke'

        print(f"🔍 consumer_key: {repr(self.consumer_key)}")
        print(f"🔍 consumer_secret: {repr(self.consumer_secret)}")

    
    def get_access_token(self):
        """Generate access token"""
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
                print(f"✅ Access token generated successfully!")
                print(f"Token: {token_data['access_token'][:30]}...")
                print(f"Expires in: {token_data['expires_in']} seconds")
                return token_data['access_token']
            else:
                print(f"❌ Error getting token: {response.status_code}")
                print(f"Response: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Exception: {e}")
            return None
    
    def generate_password(self):
        """Generate password for STK push"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        password_string = f"{self.business_shortcode}{self.passkey}{timestamp}"
        password = base64.b64encode(password_string.encode()).decode('utf-8')
        return password, timestamp
    
    def stk_push_test(self, phone_number, amount=1):
        """Test STK Push"""
        print(f"\n🔄 Testing STK Push to {phone_number} for KES {amount}...")
        
        token = self.get_access_token()
        if not token:
            print("❌ Cannot proceed without access token")
            return
        
        # Debug: Let's see the token details
        print(f"🔍 Debug - Token length: {len(token)}")
        print(f"🔍 Debug - Token sample: {token[:50]}...")
        
        password, timestamp = self.generate_password()
        print(f"🔍 Debug - Timestamp: {timestamp}")
        print(f"🔍 Debug - Password length: {len(password)}")
        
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
            "CallBackURL": "https://webhook.site/unique-id",  # Replace with your callback URL
            "AccountReference": "Test123",
            "TransactionDesc": "Test Payment"
        }
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}"
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers)
            
            # Debug: Show raw response details
            print(f"🔍 Debug - Response Status: {response.status_code}")
            print(f"🔍 Debug - Response Headers: {dict(response.headers)}")
            print(f"🔍 Debug - Raw Response: {response.text[:500]}...")
            
            # Try to parse JSON
            if response.text.strip():
                try:
                    result = response.json()
                except ValueError as json_error:
                    print(f"❌ JSON Parse Error: {json_error}")
                    print(f"❌ Raw response (first 200 chars): {response.text[:200]}")
                    return None
            else:
                print("❌ Empty response received!")
                return None
            
            if response.status_code == 200 and result.get('ResponseCode') == '0':
                print("✅ STK Push initiated successfully!")
                print(f"Merchant Request ID: {result.get('MerchantRequestID')}")
                print(f"Checkout Request ID: {result.get('CheckoutRequestID')}")
                print("📱 Check your phone for M-Pesa prompt!")
            else:
                print("❌ STK Push failed!")
                print(f"Response Code: {result.get('ResponseCode')}")
                print(f"Response Description: {result.get('ResponseDescription')}")
                print(f"Error Code: {result.get('errorCode')}")
                print(f"Error Message: {result.get('errorMessage')}")
            
            print(f"\nFull Response: {result}")
            return result
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Request Exception: {e}")
            return None
        except Exception as e:
            print(f"❌ Exception during STK Push: {e}")
            return None

def main():
    # Initialize the test class
    test = DarajaTest()
    
    print("🚀 Starting Daraja API Tests...")
    print("=" * 50)
    
    # Test 1: Get access token
    print("TEST 1: Access Token Generation")
    print("-" * 30)
    token = test.get_access_token()
    
    if not token:
        print("❌ Access token test failed. Check your credentials!")
        return
    
    print("\n" + "=" * 50)
    
    # Test 2: STK Push
    print("TEST 2: STK Push")
    print("-" * 30)
    
    phone_number = "254712560024"  
    amount = 1  
    
    print(f" Make sure to change the phone number to your actual number!")
    print(f"Current phone number: {phone_number}")
    
    test.stk_push_test(phone_number, amount)
    
    print("\n" + "=" * 50)
    print(" Next Steps:")
    print("1. Replace YOUR_CONSUMER_KEY_HERE with your actual Consumer Key")
    print("2. Replace YOUR_CONSUMER_SECRET_HERE with your actual Consumer Secret")
    print("3. Replace the phone_number with your actual phone number (254XXXXXXXXX)")
    print("4. Uncomment the test.stk_push_test() line")
    print("5. Run the script and check your phone for M-Pesa prompt!")

if __name__ == "__main__":
    print(f"🔍 Loaded consumer key: {os.getenv('SANDBOX_CONSUMER_KEY')}")
    print(f"🔍 Loaded consumer secret: {os.getenv('SANDBOX_CONSUMER_SECRET')}")
    print(f"🔍 Loaded shortcode: {os.getenv('SANDBOX_SHORTCODE')}")
    print(f"🔍 Loaded PASS key: {os.getenv('SANDBOX_PASSKEY')}")
    main()