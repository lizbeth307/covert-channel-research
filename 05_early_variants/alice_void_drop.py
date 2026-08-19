import urllib.request
import urllib.error
import json
import numpy as np
import time
import sys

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
        
    print(f"\n{Colors.BOLD}{Colors.HEADER}=== ALICE: DROPPING MESSAGE INTO THE PUBLIC VOID ==={Colors.ENDC}\n")
    
    # We use 10,000 floats so it fits comfortably within jsonblob limits (~200KB)
    OCEAN_SIZE = 10000 
    N_BITS_MAX = 200
    
    print(f"[{Colors.CYAN}ALICE{Colors.ENDC}] Secret Message: '{Colors.BOLD}{message}{Colors.ENDC}'")
    M = string_to_bipolar(message)
    if len(M) < N_BITS_MAX:
        M = np.pad(M, (0, N_BITS_MAX - len(M)), 'constant', constant_values=-1)
    elif len(M) > N_BITS_MAX:
        M = M[:N_BITS_MAX]
        
    print(f"[{Colors.CYAN}ALICE{Colors.ENDC}] Generating Quantum Resonance Key & Ocean...")
    np.random.seed(999) # Secret key seed
    K = np.random.normal(0, 1.0, (OCEAN_SIZE, N_BITS_MAX))
    ocean_pure = np.random.normal(0, 1.0, OCEAN_SIZE)
    
    alpha = 0.05
    signal = K @ (M * alpha)
    ocean_infected = ocean_pure + signal
    
    payload_data = ocean_infected.tolist()
    
    # We will use jsonblob.com to host our public void
    url = "https://jsonblob.com/api/jsonBlob"
    print(f"\n{Colors.WARNING}[THE INTERNET] Uploading ocean of noise to public cloud...{Colors.ENDC}")
    
    payload = json.dumps({"ocean_wave": payload_data}).encode('utf-8')
    req = urllib.request.Request(url, data=payload, headers={
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    })
    
    try:
        response = urllib.request.urlopen(req)
        # jsonblob returns the URL of the created blob in the 'Location' header
        location = response.getheader('Location')
        blob_id = location.split('/')[-1]
        print(f"{Colors.WARNING}[THE INTERNET] Upload Complete!{Colors.ENDC}")
        print(f"\n{Colors.BOLD}{Colors.CYAN}======================================================{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.CYAN}THE MESSAGE IS NOW DISSOLVED IN THE PUBLIC INTERNET.{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.CYAN}VOID ID: {blob_id}{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.CYAN}======================================================{Colors.ENDC}\n")
        print(f"Give this VOID ID to Bob. He can run his sniffer from ANY device in the world.")
    except Exception as e:
        print(f"{Colors.FAIL}Global Network Error: {e}{Colors.ENDC}")

if __name__ == "__main__":
    main()
