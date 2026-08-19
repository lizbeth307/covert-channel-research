import numpy as np
import sys
import time

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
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

def bipolar_to_string(bipolar):
    s = ""
    bits = ['1' if b > 0 else '0' for b in bipolar]
    for i in range(0, len(bits)-7, 8):
        byte = ''.join(bits[i:i+8])
        s += chr(int(byte, 2))
    return s

def calculate_entropy(data):
    # Calculate Shannon Entropy of a digitized version of the noise
    hist, _ = np.histogram(data, bins=256, density=True)
    hist = hist[hist > 0]
    return -np.sum(hist * np.log2(hist))

def main():
    message = "PROJECT ANTIGRAVITY"
    if len(sys.argv) > 1:
        message = sys.argv[1]
        
    print(f"\n{Colors.BOLD}{Colors.HEADER}=== INTERNET OCEAN: SPREAD SPECTRUM TELEPORTATION ==={Colors.ENDC}\n")
    
    # 1. SETUP THE UNIVERSE (The Internet)
    D = 500000  # Size of the Ocean (500,000 random packets/noise)
    print(f"[{Colors.CYAN}SYSTEM{Colors.ENDC}] Generating Internet Noise Ocean ({D} random noise variables)...")
    np.random.seed(42) # Fixed seed for the ocean generation so Eve can compare
    ocean_pure = np.random.normal(0, 1.0, D)
    entropy_pure = calculate_entropy(ocean_pure)
    
    # 2. ENCODING (Alice)
    print(f"\n[{Colors.BLUE}ALICE{Colors.ENDC}] Secret Message: '{Colors.BOLD}{message}{Colors.ENDC}'")
    M = string_to_bipolar(message)
    N = len(M)
    
    print(f"[{Colors.BLUE}ALICE{Colors.ENDC}] Generating Quantum Resonance Key (Orthogonal Matrix {D}x{N})...")
    # Generate random key matrix (Spread Spectrum Chip Sequences)
    np.random.seed(999) # Secret key seed known only to Alice and Bob
    K = np.random.normal(0, 1.0, (D, N))
    
    # Dissolve message into the noise. Signal amplitude is incredibly small (invisible).
    alpha = 0.005  # Signal is 200 times WEAKER than the background noise!
    signal = K @ (M * alpha)
    
    ocean_infected = ocean_pure + signal
    print(f"[{Colors.BLUE}ALICE{Colors.ENDC}] Message dissolved. Signal is {int(1/alpha)}x weaker than the background noise.")
    
    # 3. INTERCEPTION (Eve)
    print(f"\n[{Colors.FAIL}EVE (HACKER){Colors.ENDC}] Intercepting network traffic...")
    time.sleep(1)
    entropy_infected = calculate_entropy(ocean_infected)
    variance_pure = np.var(ocean_pure)
    variance_infected = np.var(ocean_infected)
    
    print(f"[{Colors.FAIL}EVE{Colors.ENDC}] Statistical Analysis of Traffic:")
    print(f"  - Original Noise Entropy : {entropy_pure:.6f} bits")
    print(f"  - Infected Noise Entropy : {entropy_infected:.6f} bits")
    print(f"  - Variance Shift         : {abs(variance_infected - variance_pure):.6f}")
    
    if abs(entropy_infected - entropy_pure) < 0.5:
        print(f"[{Colors.FAIL}EVE{Colors.ENDC}] Conclusion: PERFECT WHITE NOISE. NO DATA DETECTED.")
    else:
        print(f"[{Colors.FAIL}EVE{Colors.ENDC}] Conclusion: Anomaly detected!")
        
    # 4. DECODING (Bob)
    print(f"\n[{Colors.GREEN}BOB{Colors.ENDC}] Receiving infected internet ocean...")
    time.sleep(1)
    print(f"[{Colors.GREEN}BOB{Colors.ENDC}] Applying Resonance Key (Matched Filter)...")
    
    # Bob applies the inverse key: K^T
    # M_extracted = K^T * ocean_infected = K^T * ocean_pure + alpha * M
    extracted_signal = K.T @ ocean_infected
    
    # Decode the bipolar signal
    decoded_message = bipolar_to_string(extracted_signal)
    
    print(f"[{Colors.GREEN}BOB{Colors.ENDC}] Decoded Message: '{Colors.BOLD}{decoded_message}{Colors.ENDC}'")
    
    if decoded_message == message:
        print(f"\n{Colors.BOLD}{Colors.GREEN}RESULT: PERFECT TELEPORTATION FROM THE NOISE!{Colors.ENDC}")
    else:
        print(f"\n{Colors.BOLD}{Colors.FAIL}RESULT: DATA CORRUPTED.{Colors.ENDC}")
        
    print(f"{Colors.BOLD}====================================================================={Colors.ENDC}\n")

if __name__ == "__main__":
    main()
