import urllib.request
import urllib.error
import json
import numpy as np
import sys
import time

class Colors:
    GREEN = '\033[92m'
    BLUE = '\033[94m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def bipolar_to_string(bipolar):
    s = ""
    bits = ['1' if b > 0 else '0' for b in bipolar]
    for i in range(0, len(bits)-7, 8):
        byte = ''.join(bits[i:i+8])
        s += chr(int(byte, 2))
    return s

def main():
    if len(sys.argv) < 2:
        print(f"{Colors.FAIL}Usage: python bob_4g_interceptor.py <VOID_ID>{Colors.ENDC}")
        sys.exit(1)
        
    blob_id = sys.argv[1]
    
    print(f"\n{Colors.BOLD}{Colors.GREEN}=== BOB (4G INTERCEPTOR): SNIFFING THE LIVE GLOBAL STREAM ==={Colors.ENDC}\n")
    
    OCEAN_SIZE = 10000
    N_BITS_MAX = 256
    
    url = f"https://jsonblob.com/api/jsonBlob/{blob_id}"
    print(f"[{Colors.GREEN}BOB{Colors.ENDC}] Attempting to intercept the reflection point at ID: {blob_id}...")
    
    req = urllib.request.Request(url, headers={'Accept': 'application/json'})
    
    try:
        response = urllib.request.urlopen(req)
        response_data = response.read()
        print(f"[{Colors.GREEN}BOB{Colors.ENDC}] INTERCEPTED! Caught a live packet of bouncing noise!")
    except Exception as e:
        print(f"{Colors.FAIL}Failed to catch the signal. Make sure Alice's Eternal Engine is still running! Error: {e}{Colors.ENDC}")
        return

    try:
        echoed_json = json.loads(response_data)
        returned_ocean_data = echoed_json.get("ocean_wave", [])
    except Exception as e:
        print(f"{Colors.FAIL}Error parsing the data stream: {e}{Colors.ENDC}")
        return
        
    if len(returned_ocean_data) != OCEAN_SIZE:
        print(f"[{Colors.FAIL}BOB{Colors.ENDC}] Ocean data is empty or corrupted. The Engine might be stopped.")
        return
        
    # Check if Alice is just sending zeros (engine hasn't fully started)
    ocean_recovered = np.array(returned_ocean_data)
    if np.sum(np.abs(ocean_recovered)) == 0:
        print(f"[{Colors.FAIL}BOB{Colors.ENDC}] Intercepted pure silence. The Engine is initializing. Try again.")
        return
    
    print(f"[{Colors.GREEN}BOB{Colors.ENDC}] Applying Resonance Key (Matched Filter)...")
    np.random.seed(999) # Secret key seed
    K = np.random.normal(0, 1.0, (OCEAN_SIZE, N_BITS_MAX))
    
    extracted_signal = K.T @ ocean_recovered
    extracted_signal = np.nan_to_num(extracted_signal)
    
    decoded_message = bipolar_to_string(extracted_signal)
    
    clean_msg = ""
    for char in decoded_message:
        if 32 <= ord(char) <= 126:
            clean_msg += char
        else:
            break
            
    print(f"\n{Colors.BOLD}{Colors.BLUE}========================================={Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.GREEN}DECODED MESSAGE: '{clean_msg}'{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.BLUE}========================================={Colors.ENDC}\n")

if __name__ == "__main__":
    main()
