import paho.mqtt.client as mqtt
import numpy as np
import json
import threading
import time
import sys
import hashlib
from queue import Queue
from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.live import Live
from rich.text import Text
from rich.prompt import Prompt

# --- Cryptographic Constants ---
OCEAN_SIZE = 2000
N_BITS_MAX = 512  # 64 characters max
ALPHA = 0.5
SYNC_PREFIX = "[SYNC]"

class AntigravityEngine:
    def __init__(self, password):
        # The password completely defines the structure of the quantum key
        seed_hash = int(hashlib.sha256(password.encode()).hexdigest(), 16) % (2**32 - 1)
        np.random.seed(seed_hash)
        self.K = np.random.normal(0, 1.0, (OCEAN_SIZE, N_BITS_MAX))
        
    def encode(self, text):
        full_msg = SYNC_PREFIX + text
        # Convert string to bipolar (-1, 1) bits
        bits = []
        for c in full_msg:
            bin_str = bin(ord(c))[2:].zfill(8)
            bits.extend([1 if b == '1' else -1 for b in bin_str])
        
        M = np.array(bits, dtype=float)
        if len(M) < N_BITS_MAX:
            M = np.pad(M, (0, N_BITS_MAX - len(M)), 'constant', constant_values=-1)
        else:
            M = M[:N_BITS_MAX]
            
        signal = self.K @ (M * ALPHA)
        return signal

    def decode(self, ocean_wave):
        # Extract signal using Resonance Key
        extracted = self.K.T @ np.array(ocean_wave)
        extracted = np.nan_to_num(extracted)
        
        # Bipolar to string
        s = ""
        bits = ['1' if b > 0 else '0' for b in extracted]
        for i in range(0, len(bits)-7, 8):
            byte = ''.join(bits[i:i+8])
            char = chr(int(byte, 2))
            if 32 <= ord(char) <= 126:
                s += char
            else:
                break
                
        # Plausible Deniability check
        if s.startswith(SYNC_PREFIX):
            return s[len(SYNC_PREFIX):]
        return None

# --- UI & Global State ---
console = Console()
chat_history = []
ocean_log = []
outgoing_queue = Queue()

def layout_ui():
    layout = Layout()
    layout.split_column(
        Layout(name="header", size=3),
        Layout(name="main"),
        Layout(name="input", size=3)
    )
    layout["main"].split_row(
        Layout(name="chat", ratio=2),
        Layout(name="ocean", ratio=1)
    )
    
    header_text = Text("ANTIGRAVITY COVERT MESSENGER", style="bold cyan", justify="center")
    layout["header"].update(Panel(header_text, style="cyan"))
    
    chat_text = "\n".join(chat_history[-20:])
    layout["chat"].update(Panel(chat_text, title="Decrypted Channel", style="green"))
    
    ocean_text = "\n".join(ocean_log[-20:])
    layout["ocean"].update(Panel(ocean_text, title="Ambient Noise", style="dim"))
    
    layout["input"].update(Panel("Type message and press Enter in the other terminal window...", style="yellow"))
    
    return layout

def update_ui_loop(live):
    while True:
        live.update(layout_ui())
        time.sleep(0.2)

# --- Network Callbacks ---
def on_connect(client, userdata, flags, rc, properties=None):
    if rc == 0:
        topic = userdata['topic']
        client.subscribe(topic)
        ocean_log.append("[SYSTEM] Subscribed to global void.")
    else:
        ocean_log.append(f"[SYSTEM] Connection failed with code {rc}")

def on_message(client, userdata, msg):
    engine = userdata['engine']
    try:
        data = json.loads(msg.payload.decode())
        ocean_wave = data.get("wave")
        if not ocean_wave or len(ocean_wave) != OCEAN_SIZE:
            return
            
        ocean_log.append(f"[WAVE] Incoming fluctuation (size: {len(ocean_wave)})")
        
        # Try to extract a message
        decrypted = engine.decode(ocean_wave)
        if decrypted:
            chat_history.append(f"[RECV] {decrypted}")
    except:
        pass

def noise_generator_loop(client, topic, engine, username):
    # Continuously push noise to the void
    while True:
        try:
            # Check if there is a real message waiting
            if not outgoing_queue.empty():
                text = outgoing_queue.get()
                formatted_msg = f"{username}: {text}"
                signal = engine.encode(formatted_msg)
                chat_history.append(f"[ME] {formatted_msg}")
            else:
                # No message? Just send pure noise
                signal = np.zeros(OCEAN_SIZE)
                
            # Add absolute background chaos
            background_noise = np.random.normal(0, 1.0, OCEAN_SIZE)
            ocean_wave = background_noise + signal
            
            payload = json.dumps({"wave": ocean_wave.tolist()}).encode('utf-8')
            client.publish(topic, payload)
            
            ocean_log.append("[WAVE] Outgoing fluctuation published.")
        except Exception as e:
            ocean_log.append(f"[ERROR] Failed to publish: {e}")
            
        time.sleep(2) # Modulate the global network every 2 seconds

def input_loop():
    # Simple input loop in a separate thread so it doesn't block the UI
    # In a real TUI this would be integrated, but for standard terminal stdin this works.
    while True:
        try:
            msg = input()
            if msg.strip():
                outgoing_queue.put(msg.strip())
        except:
            break

def main():
    console.clear()
    console.print(Panel("ANTIGRAVITY - ABSOLUTE STEGANOGRAPHY", style="bold cyan"))
    
    username = Prompt.ask("[bold green]Enter your Agent Name")
    room_password = Prompt.ask("[bold yellow]Enter Room Password (Seed)", password=True)
    
    engine = AntigravityEngine(room_password)
    
    # Hash the password to find a unique MQTT topic
    topic_hash = hashlib.md5(room_password.encode()).hexdigest()[:8]
    topic = f"antigravity/ocean/{topic_hash}"
    
    client = mqtt.Client(client_id=f"ag_{np.random.randint(1000,9999)}", protocol=mqtt.MQTTv5)
    
    userdata = {'engine': engine, 'topic': topic}
    client.user_data_set(userdata)
    
    client.on_connect = on_connect
    client.on_message = on_message
    
    console.print(f"[dim]Connecting to global void at channel {topic_hash}...[/dim]")
    client.connect("broker.hivemq.com", 1883, 60)
    
    client.loop_start()
    
    # Start the continuous noise generator
    t_noise = threading.Thread(target=noise_generator_loop, args=(client, topic, engine, username), daemon=True)
    t_noise.start()
    
    # Start input listener (run in background, prints might mess up layout but we'll use a hack)
    t_input = threading.Thread(target=input_loop, daemon=True)
    t_input.start()
    
    # Start the Live UI
    try:
        with Live(layout_ui(), refresh_per_second=4) as live:
            update_ui_loop(live)
    except KeyboardInterrupt:
        client.loop_stop()
        console.print("\n[bold red]Connection to void terminated.[/bold red]")

if __name__ == "__main__":
    main()
