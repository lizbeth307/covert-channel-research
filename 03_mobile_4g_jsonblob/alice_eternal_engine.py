import urllib.request
import urllib.error
import json
import numpy as np
import time
import sys
import datetime

class Colors:
    HEADER = '\033[95m'
    CYAN = '\033[96m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def string_to_bipolar(s):
    bits = []
    for c in s:
        bin_str = bin(ord(c))[2:].zfill(8)
        bits.extend([1 if b == '1' else -1 for b in bin_str])
    return np.array(bits, dtype=float)

def main():
    message = "PROJECT ANTIGRAVITY IS REAL"
    if len(sys.argv) > 1:
        message = sys.argv[1]
        
    print(f"\n{Colors.BOLD}{Colors.HEADER}=== ALICE: ETERNAL GLOBAL ENGINE ==={Colors.ENDC}\n")
    
    OCEAN_SIZE = 10000 
    N_BITS_MAX = 256
    
    print(f"[{Colors.CYAN}ALICE{Colors.ENDC}] Secret Message: '{Colors.BOLD}{message}{Colors.ENDC}'")
    M = string_to_bipolar(message)
    if len(M) < N_BITS_MAX:
        M = np.pad(M, (0, N_BITS_MAX - len(M)), 'constant', constant_values=-1)
    elif len(M) > N_BITS_MAX:
        M = M[:N_BITS_MAX]
        
    print(f"[{Colors.CYAN}ALICE{Colors.ENDC}] Generating Quantum Resonance Key...")
    np.random.seed(999) # Secret key seed for Bob
    K = np.random.normal(0, 1.0, (OCEAN_SIZE, N_BITS_MAX))
    
    # 1. INITIALIZE THE GLOBAL REFLECTION POINT
    print(f"\n{Colors.WARNING}[THE INTERNET] Initializing Global Reflection Point...{Colors.ENDC}")
    url_post = "https://jsonblob.com/api/jsonBlob"
    
    # Send empty initial noise to get the ID
    initial_payload = json.dumps({"ocean_wave": np.zeros(OCEAN_SIZE).tolist()}).encode('utf-8')
    req = urllib.request.Request(url_post, data=initial_payload, headers={
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    })
    
    try:
        response = urllib.request.urlopen(req)
        location = response.getheader('Location')
        blob_id = location.split('/')[-1]
        print(f"{Colors.BOLD}{Colors.CYAN}======================================================{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.CYAN}ETERNAL ENGINE STARTED.{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.CYAN}GLOBAL REFLECTION ID: {blob_id}{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.CYAN}======================================================{Colors.ENDC}\n")
        print(f"Give this ID to Bob on 4G. He can run the interceptor NOW.")
    except Exception as e:
        print(f"{Colors.FAIL}Failed to initialize the void: {e}{Colors.ENDC}")
        return

    # 2. THE ETERNAL LOOP
    url_put = f"https://jsonblob.com/api/jsonBlob/{blob_id}"
    cycle = 1
    alpha = 0.05
    
    try:
        while True:
            # Generate a completely NEW random ocean every cycle! The signal lives in a shifting sea.
            ocean_pure = np.random.normal(0, 1.0, OCEAN_SIZE)
            signal = K @ (M * alpha)
            ocean_infected = ocean_pure + signal
            
            payload_data = ocean_infected.tolist()
            payload = json.dumps({"ocean_wave": payload_data}).encode('utf-8')
            
            req = urllib.request.Request(url_put, data=payload, headers={
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            }, method='PUT')
            
            try:
                urllib.request.urlopen(req)
                now = datetime.datetime.now().strftime("%H:%M:%S")
                print(f"[{now}] {Colors.CYAN}Cycle {cycle}{Colors.ENDC}: Data bounced off global reflection point.")
            except Exception as e:
                print(f"[{Colors.FAIL}Cycle {cycle}{Colors.ENDC}] Bounce failed, trying again next cycle: {e}")
                
            cycle += 1
            # Wait 2 seconds to not get banned by jsonblob API, simulating physical travel time
            time.sleep(2)
            
    except KeyboardInterrupt:
        print(f"\n{Colors.WARNING}ETERNAL ENGINE STOPPED. The signal has dissipated from the global network.{Colors.ENDC}")

if __name__ == "__main__":
    main()
