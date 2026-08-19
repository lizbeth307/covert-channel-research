import time
import socket
import numpy as np
import sys
import hashlib
import multiprocessing
import threading

class Colors:
    HEADER = '\033[95m'
    CYAN = '\033[96m'
    BLUE = '\033[94m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

OCEAN_SIZE = 256
N_BITS_MAX = 64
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

def encode_message(text, K):
    full_msg = SYNC_PREFIX + text
    bits = []
    for c in full_msg:
        bin_str = bin(ord(c))[2:].zfill(8)
        bits.extend([1.0 if b == '1' else -1.0 for b in bin_str])
        
    M = np.array(bits, dtype=float)
    if len(M) < N_BITS_MAX:
        M = np.pad(M, (0, N_BITS_MAX - len(M)), 'constant', constant_values=-1.0)
    else:
        M = M[:N_BITS_MAX]
        
    signal = K @ M
    
    sig_min = np.min(signal)
    sig_max = np.max(signal)
    if sig_max > sig_min:
        signal = (signal - sig_min) / (sig_max - sig_min)
    else:
        signal = np.zeros_like(signal)
        
    return signal

# Global barrier to perfectly sync thread starts
thread_ready_barrier = threading.Barrier(21) # 20 workers + 1 main

def storm_worker_thread(signal, global_start_event):
    thread_ready_barrier.wait()
    global_start_event.wait()
    global_start = time.perf_counter()
    
    epoch = 0
    while epoch < len(signal):
        target_end = global_start + (epoch + 1) * EPOCH_DURATION
        intensity = signal[epoch]
        
        # 20 threads generating up to 100,000 ctx switches per epoch (5,000 per thread)
        # PWM approach: blast ctx switches for a proportional fraction of the epoch
        active_time = intensity * EPOCH_DURATION
        active_end = global_start + epoch * EPOCH_DURATION + active_time
        
        while time.perf_counter() < active_end:
            try:
                time.sleep(0)
            except:
                pass
                
        # For the rest of the epoch, just sleep. It's fine if we oversleep slightly,
        # because the next epoch uses absolute time.
        time_left = target_end - time.perf_counter()
        if time_left > 0:
            time.sleep(time_left)
                
        if time.perf_counter() > target_end + 0.05:
            print(f"WARNING: Worker heavily fell behind in epoch {epoch}!")
            
        epoch += 1

def main():
    message = "HI"
    if len(sys.argv) > 1:
        message = sys.argv[1]
        
    print(f"\n{Colors.BOLD}{Colors.HEADER}=== ALICE: PLANETARY RESONANCE ENCODER ==={Colors.ENDC}\n")
    print(f"[{Colors.CYAN}ALICE{Colors.ENDC}] Dissolving message: '{Colors.BOLD}{message}{Colors.ENDC}' into the global OS.")
    
    K = get_resonance_key()
    signal = encode_message(message, K)
    
    print(f"[{Colors.BLUE}ALICE{Colors.ENDC}] Signal generated. Expected transmission time: {OCEAN_SIZE * EPOCH_DURATION:.1f} seconds.")
    print(f"[{Colors.WARNING}THE KERNEL{Colors.ENDC}] Modulating global OS ctx switches using precise sleep storms...")
    
    global_start_event = threading.Event()
    
    for _ in range(20):
        threading.Thread(target=storm_worker_thread, args=(signal, global_start_event), daemon=True).start()
        
    thread_ready_barrier.wait()
    
    global_start = time.perf_counter()
    global_start_event.set()
    
    for i in range(OCEAN_SIZE):
        time.sleep(EPOCH_DURATION)
            
        if (i + 1) % 50 == 0:
            print(f"  -> Processed {i+1}/{OCEAN_SIZE} global epochs...")
            
    print(f"\n[{Colors.BLUE}ALICE{Colors.ENDC}] Transmission complete. Data dissolved.\n")

if __name__ == '__main__':
    main()
