import socket
import numpy as np
import time
import sys
import threading

class Colors:
    HEADER = '\033[95m'
    CYAN = '\033[96m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

# NOTE (public release): the original research prototype sprayed UDP bursts at
# 8 public anycast DNS resolvers (8.8.8.8, 1.1.1.1, 9.9.9.9, ...). Sending
# unsolicited traffic to third-party infrastructure is not acceptable, so this
# public version targets loopback ONLY and the actual send is disabled. It
# therefore does NOT implement a working network covert channel; it is kept only
# to document the modulation idea. See the README section on Version 2.
GLOBAL_TARGETS = [
    "127.0.0.1"
]

def string_to_bipolar(s):
    bits = []
    for c in s:
        bin_str = bin(ord(c))[2:].zfill(8)
        bits.extend([1 if b == '1' else -1 for b in bin_str])
    return np.array(bits, dtype=float)

def spray_target(ip, bursts):
    # DISABLED IN PUBLIC RELEASE.
    # The original prototype sent `bursts` UDP datagrams to (ip, 53) to modulate
    # queue congestion on third-party resolvers. That is unauthorized traffic and
    # has been removed. This is now a no-op so the script runs but sends nothing.
    _ = (ip, bursts)
    return

def main():
    message = "WE ARE IN THE CABLES"
    if len(sys.argv) > 1:
        message = sys.argv[1]

    OCEAN_SIZE = 1500
    N_BITS_MAX = 160

    print(f"\n{Colors.BOLD}{Colors.HEADER}=== ALICE: GLOBAL STORM RESONATOR (demo, send disabled) ==={Colors.ENDC}\n")
    print(f"[{Colors.CYAN}ALICE{Colors.ENDC}] Secret Message: '{Colors.BOLD}{message}{Colors.ENDC}'")

    M = string_to_bipolar(message)
    if len(M) < N_BITS_MAX:
        M = np.pad(M, (0, N_BITS_MAX - len(M)), 'constant', constant_values=-1)
    elif len(M) > N_BITS_MAX:
        M = M[:N_BITS_MAX]

    print(f"[{Colors.CYAN}ALICE{Colors.ENDC}] Generating spreading map...")
    np.random.seed(999)
    K = np.random.normal(0, 1.0, (OCEAN_SIZE, N_BITS_MAX))

    # Positive means "would blast traffic", negative means silence.
    alpha = 0.5
    storm_intensities = K @ (M * alpha)

    print(f"\n{Colors.WARNING}[DEMO] Network sending is DISABLED in this public release.{Colors.ENDC}")
    print(f"{Colors.WARNING}Original prototype targeted public anycast DNS nodes; removed for ethics.{Colors.ENDC}\n")

    time.sleep(1)

    for i in range(OCEAN_SIZE):
        intensity = storm_intensities[i]
        if intensity > 0:
            bursts = int(intensity * 20)  # would-be packet count (not sent)
            threads = []
            for ip in GLOBAL_TARGETS:
                t = threading.Thread(target=spray_target, args=(ip, bursts))
                t.start()
                threads.append(t)
            for t in threads:
                t.join()
        else:
            time.sleep(0.001)

        if (i + 1) % 300 == 0:
            print(f"  -> Modulated pulse {i+1}/{OCEAN_SIZE} (no traffic sent)...")

    print(f"\n[{Colors.CYAN}ALICE{Colors.ENDC}] Demo complete. No packets were transmitted.")

if __name__ == "__main__":
    main()
