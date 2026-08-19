import time
import socket
import numpy as np
import hashlib
import sys

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

OCEAN_SIZE = 256
N_BITS_MAX = 64
# --- Configuration ---
TARGET_IP = '127.0.0.1'
TARGET_PORT = 53535
EPOCH_DURATION = 0.1
PASSWORD = "GLOBAL_RESONANCE_KEY"
SYNC_PREFIX = "[S]"

def get_resonance_key():
    seed_hash = int(hashlib.sha256(PASSWORD.encode()).hexdigest(), 16) % (2**32 - 1)
    np.random.seed(seed_hash)
    K_raw = np.random.normal(0, 1.0, (OCEAN_SIZE, N_BITS_MAX))
    K_raw = K_raw - np.mean(K_raw, axis=0)
    Q, _ = np.linalg.qr(K_raw)
    return Q * np.sqrt(OCEAN_SIZE)

def decode_message(ocean_window, K):
    norm_ocean = ocean_window - np.mean(ocean_window)
    if np.std(norm_ocean) > 0:
        norm_ocean = norm_ocean / np.std(norm_ocean)
        
    extracted = K.T @ norm_ocean
    extracted = np.nan_to_num(extracted)
    
    s = ""
    bits = ['1' if b > 0 else '0' for b in extracted]
    sync_score = 0
    for i in range(0, len(bits)-7, 8):
        byte = ''.join(bits[i:i+8])
        char = chr(int(byte, 2))
        if 32 <= ord(char) <= 126:
            s += char
        else:
            break
            
    if s.startswith(SYNC_PREFIX):
        return s[len(SYNC_PREFIX):], True, np.mean(np.abs(extracted))
    return s, False, np.mean(np.abs(extracted))

import psutil

def measure_epoch_rtt_strict(ip, port, target_end):
    start_ctx = psutil.cpu_stats().ctx_switches
    while time.perf_counter() < target_end:
        pass # Precise absolute synchronization with Alice's epochs
    end_ctx = psutil.cpu_stats().ctx_switches
    
    # We measure the exact amount of "macroscopic noise" added to the OS Kernel
    return float(end_ctx - start_ctx)

def main():
    print(f"\n{Colors.BOLD}{Colors.HEADER}=== BOB: PLANETARY RESONANCE DECODER ==={Colors.ENDC}\n")
    print(f"[{Colors.GREEN}BOB{Colors.ENDC}] Listening to the global macroscopic jitter on {TARGET_IP}...")
    
    K = get_resonance_key()
    
    # We capture extra epochs to allow for human reaction time (sliding window)
    EXTRA_EPOCHS = 150 # 15 seconds of extra window
    TOTAL_EPOCHS = OCEAN_SIZE + EXTRA_EPOCHS
    
    print(f"[{Colors.GREEN}BOB{Colors.ENDC}] Auto-starting capture of the global ocean wave ({TOTAL_EPOCHS * EPOCH_DURATION:.1f} seconds).")
    
    ocean_data = []
    global_start = time.perf_counter()
    
    for i in range(TOTAL_EPOCHS):
        target_end = global_start + (i + 1) * EPOCH_DURATION
        rtt = measure_epoch_rtt_strict(TARGET_IP, TARGET_PORT, target_end)
        ocean_data.append(rtt)
        if (i + 1) % 50 == 0:
            print(f"  -> Captured {i+1}/{TOTAL_EPOCHS} global epochs...")
            
    ocean_data = np.array(ocean_data)
    
    print(f"\n[{Colors.WARNING}BOB{Colors.ENDC}] Applying Stochastic Resonance Match Filter (Sliding Window)...")
    
    best_score = -1.0
    best_extracted_str = ""
    best_shift = 0
    
    for shift in range(150):
        ocean_window = ocean_data[shift : shift + 256]
        if len(ocean_window) < 256:
            break
            
        decoded, is_sync, score = decode_message(ocean_window, K)
        
        if is_sync:
            best_extracted_str = decoded
            best_is_sync = is_sync
            best_shift = shift
            print(f"[{Colors.GREEN}BOB{Colors.ENDC}] PERFECT SYNC FOUND at shift {shift * EPOCH_DURATION:.1f}s!")
            break
            
        if score > best_score:
            best_score = score
            best_extracted_str = decoded
            best_is_sync = is_sync
            best_shift = shift
            
    print(f"[{Colors.BLUE}BOB{Colors.ENDC}] Best Correlation Score: {best_score:.2f} at shift {best_shift * EPOCH_DURATION:.1f}s")

    if best_is_sync:
        final_msg = best_extracted_str
        print(f"[{Colors.BLUE}BOB{Colors.ENDC}] Sync Prefix Found!")
    else:
        final_msg = best_extracted_str
        print(f"[{Colors.WARNING}BOB{Colors.ENDC}] Sync Prefix missing, but showing best effort decode...")

    print(f"\n{Colors.BOLD}{Colors.GREEN}========================================={Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.GREEN}RECONSTRUCTED MESSAGE:{Colors.ENDC} {final_msg}")
    print(f"{Colors.BOLD}{Colors.GREEN}========================================={Colors.ENDC}\n")
    import json
    with open('ocean_data.json', 'w') as f:
        json.dump(ocean_data.tolist(), f)

if __name__ == '__main__':
    main()
