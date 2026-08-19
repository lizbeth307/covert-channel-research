import socket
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
    message = "TIME IS AN ILLUSION"
    if len(sys.argv) > 1:
        message = sys.argv[1]
        
    UDP_IP = "127.0.0.1"
    UDP_PORT = 5005
    
    OCEAN_SIZE = 2000 # 2000 packets
    N_BITS_MAX = 256
    
    T_BASE = 0.01 # 10 ms base interval between packets
    
    print(f"\n{Colors.BOLD}{Colors.HEADER}=== ALICE: COVERT TIMING CHANNEL ENCODER ==={Colors.ENDC}\n")
    print(f"[{Colors.CYAN}ALICE{Colors.ENDC}] Secret Message: '{Colors.BOLD}{message}{Colors.ENDC}'")
    
    M = string_to_bipolar(message)
    if len(M) < N_BITS_MAX:
        M = np.pad(M, (0, N_BITS_MAX - len(M)), 'constant', constant_values=-1)
    elif len(M) > N_BITS_MAX:
        M = M[:N_BITS_MAX]
        
    print(f"[{Colors.CYAN}ALICE{Colors.ENDC}] Generating Quantum Time-Shifts...")
    np.random.seed(999)
    K = np.random.normal(0, 1.0, (OCEAN_SIZE, N_BITS_MAX))
    
    # Calculate the microscopic time shifts (alpha controls amplitude)
    alpha = 0.002 # 2 milliseconds. Stronger signal to pierce through Windows OS jitter.
    time_shifts = K @ (M * alpha)
    
    print(f"[{Colors.CYAN}ALICE{Colors.ENDC}] Opening UDP socket to {UDP_IP}:{UDP_PORT}")
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    print(f"\n{Colors.WARNING}[THE INTERNET] Initiating Time-Modulated Ping Stream ({OCEAN_SIZE} packets)...{Colors.ENDC}")
    print(f"{Colors.WARNING}[THE INTERNET] Packets contain 0 bytes of data. The message is encoded in the temporal gaps.{Colors.ENDC}")
    
    # We send one sync packet so Bob knows we are starting
    sock.sendto(b'SYNC', (UDP_IP, UDP_PORT))
    time.sleep(1) # Give Bob 1 second to get ready
    
    # To get microsecond precision on Windows, we MUST use time.perf_counter() and a busy-wait loop.
    # time.sleep() is too inaccurate (15ms resolution).
    
    start_time = time.perf_counter()
    
    for i in range(OCEAN_SIZE):
        # Calculate exactly when this packet should leave the network card
        # T_BASE is the carrier frequency. time_shifts[i] is the quantum modulation.
        target_time = start_time + (i * T_BASE) + time_shifts[i]
        
        # Busy-wait until the exact microsecond
        while time.perf_counter() < target_time:
            pass 
            
        # Send 1 byte of pure junk (or empty if OS allows). 
        # The ISP sees a tiny heartbeat ping. No payload.
        sock.sendto(b'\x00', (UDP_IP, UDP_PORT))
        
        if (i+1) % 500 == 0:
            print(f"  -> Sent {i+1}/{OCEAN_SIZE} heartbeat pulses...")
            
    print(f"\n[{Colors.CYAN}ALICE{Colors.ENDC}] Transmission complete. Time manipulation successful.")

if __name__ == "__main__":
    main()
