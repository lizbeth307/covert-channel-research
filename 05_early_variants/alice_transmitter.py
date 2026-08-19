import socket
import numpy as np
import struct
import sys
import time

class Colors:
    HEADER = '\033[95m'
    CYAN = '\033[96m'
    WARNING = '\033[93m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def string_to_bipolar(s):
    bits = []
    for c in s:
        bin_str = bin(ord(c))[2:].zfill(8)
        bits.extend([1 if b == '1' else -1 for b in bin_str])
    return np.array(bits, dtype=float)

def main():
    UDP_IP = "127.0.0.1" 
    UDP_PORT = 5005
    OCEAN_SIZE = 500000
    N_BITS_MAX = 200
    
    message = "QUANTUM GRAVITY WINS"
    if len(sys.argv) > 1:
        message = sys.argv[1]
        
    print(f"\n{Colors.BOLD}{Colors.HEADER}=== ALICE (TRANSMITTER): SPREAD SPECTRUM BROADCASTER ==={Colors.ENDC}\n")
    print(f"[{Colors.CYAN}ALICE{Colors.ENDC}] Secret Message: '{Colors.BOLD}{message}{Colors.ENDC}'")
    
    if len(sys.argv) > 2:
        UDP_IP = sys.argv[2]
        
    print(f"[{Colors.CYAN}ALICE{Colors.ENDC}] Target IP: {UDP_IP}:{UDP_PORT}")
    
    M = string_to_bipolar(message)
    if len(M) < N_BITS_MAX:
        M = np.pad(M, (0, N_BITS_MAX - len(M)), 'constant', constant_values=-1)
    elif len(M) > N_BITS_MAX:
        print(f"[{Colors.WARNING}WARNING{Colors.ENDC}] Message too long! Truncating.")
        M = M[:N_BITS_MAX]
        
    print(f"[{Colors.CYAN}ALICE{Colors.ENDC}] Generating Ocean and Dissolving Signal...")
    np.random.seed(999)
    K = np.random.normal(0, 1.0, (OCEAN_SIZE, N_BITS_MAX))
    
    ocean_pure = np.random.normal(0, 1.0, OCEAN_SIZE)
    
    alpha = 0.005
    signal = K @ (M * alpha)
    ocean_infected = ocean_pure + signal
    
    print(f"[{Colors.CYAN}ALICE{Colors.ENDC}] Opening UDP Socket. Broadcasting 500,000 float values in packets...")
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    chunk_size = 1000 
    num_chunks = OCEAN_SIZE // chunk_size
    
    start_time = time.time()
    
    for i in range(num_chunks):
        start_idx = i * chunk_size
        end_idx = start_idx + chunk_size
        chunk_data = ocean_infected[start_idx:end_idx]
        
        packed_data = struct.pack(f'i{chunk_size}d', i, *chunk_data)
        
        # Increase delay to ensure local UDP buffer doesn't drop packets during localhost test
        sock.sendto(packed_data, (UDP_IP, UDP_PORT))
        time.sleep(0.005) 
        
        if (i+1) % 100 == 0:
            print(f"  -> Sent {i+1}/{num_chunks} packets...")
            
    print(f"\n[{Colors.CYAN}ALICE{Colors.ENDC}] Broadcast Complete! Time: {time.time() - start_time:.2f}s")
    print(f"[{Colors.CYAN}ALICE{Colors.ENDC}] Message successfully hidden in background network radiation.")

if __name__ == "__main__":
    main()
