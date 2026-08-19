import socket
import numpy as np
import struct
import time

class Colors:
    GREEN = '\033[92m'
    BLUE = '\033[94m'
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
    UDP_IP = "127.0.0.1" 
    UDP_PORT = 5005
    OCEAN_SIZE = 500000
    EXPECTED_CHUNKS = OCEAN_SIZE // 1000
    
    N_BITS_MAX = 200
    
    print(f"\n{Colors.BOLD}{Colors.GREEN}=== BOB (RECEIVER): LISTENING TO THE NETWORK OCEAN ==={Colors.ENDC}\n")
    print(f"[{Colors.GREEN}BOB{Colors.ENDC}] Binding UDP socket on port {UDP_PORT}...")
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((UDP_IP, UDP_PORT))
    
    print(f"[{Colors.GREEN}BOB{Colors.ENDC}] Awaiting incoming ocean traffic...\n")
    
    ocean_received = np.zeros(OCEAN_SIZE, dtype=float)
    chunks_received = 0
    start_time = None
    
    while chunks_received < EXPECTED_CHUNKS:
        data, addr = sock.recvfrom(8192)
        if start_time is None:
            start_time = time.time()
            print(f"[{Colors.GREEN}BOB{Colors.ENDC}] Incoming connection from {addr}! Receiving data...")
            
        chunk_id = struct.unpack('i', data[:4])[0]
        
        if len(data) == 8004:
            floats = struct.unpack(f'1000d', data[4:8004])
            start_idx = chunk_id * 1000
            end_idx = start_idx + 1000
            ocean_received[start_idx:end_idx] = floats
            chunks_received += 1
        
        if chunks_received % 100 == 0:
            print(f"  -> Collected {chunks_received}/{EXPECTED_CHUNKS} packets of noise...")
            
    print(f"\n[{Colors.GREEN}BOB{Colors.ENDC}] Ocean collection complete. Time: {time.time() - start_time:.2f}s")
    print(f"[{Colors.GREEN}BOB{Colors.ENDC}] Applying Resonance Key (Matched Filter)...")
    
    np.random.seed(999)
    K = np.random.normal(0, 1.0, (OCEAN_SIZE, N_BITS_MAX))
    
    extracted_signal = K.T @ ocean_received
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
