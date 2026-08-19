import socket
import numpy as np
import time
import sys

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
    UDP_IP = "0.0.0.0"
    UDP_PORT = 5005
    
    OCEAN_SIZE = 2000
    N_BITS_MAX = 256
    
    print(f"\n{Colors.BOLD}{Colors.GREEN}=== BOB: COVERT TIMING CHANNEL DECODER ==={Colors.ENDC}\n")
    print(f"[{Colors.GREEN}BOB{Colors.ENDC}] Binding to UDP port {UDP_PORT}...")
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((UDP_IP, UDP_PORT))
    
    print(f"[{Colors.WARNING}THE INTERNET{Colors.ENDC}] Waiting for the heartbeat sync signal...")
    
    # Wait for SYNC packet
    while True:
        data, _ = sock.recvfrom(1024)
        if data == b'SYNC':
            print(f"[{Colors.GREEN}BOB{Colors.ENDC}] SYNC caught! Starting microsecond precision recording...")
            break
            
    # Record arrival times with extreme precision
    arrival_times = np.zeros(OCEAN_SIZE)
    
    for i in range(OCEAN_SIZE):
        # recvfrom blocks until the network card interrupts the CPU with a new packet
        data, _ = sock.recvfrom(1024)
        arrival_times[i] = time.perf_counter()
        
        if (i+1) % 500 == 0:
            print(f"  -> Recorded {i+1}/{OCEAN_SIZE} pulses...")
            
    print(f"\n[{Colors.GREEN}BOB{Colors.ENDC}] Stream recorded. Analyzing the temporal rhythm...")
    
    # Mathematical magic: Detrending the carrier wave.
    # The packets arrived roughly every 10ms. We use Linear Regression to find the EXACT
    # average carrier frequency and starting time.
    indices = np.arange(OCEAN_SIZE)
    slope, intercept = np.polyfit(indices, arrival_times, 1)
    
    # Calculate the theoretical "perfect" arrival times (if there was no noise or hidden signal)
    perfect_times = slope * indices + intercept
    
    # The residual noise (Ocean) is the difference between real arrival and perfect arrival
    # This array contains: [Alice's Quantum Shifts] + [ISP Cable Jitter] + [OS CPU Jitter]
    ocean_recovered = arrival_times - perfect_times
    
    print(f"[{Colors.GREEN}BOB{Colors.ENDC}] Applying Resonance Key to the time fluctuations...")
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
