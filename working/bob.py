"""
bob.py — ПРИЙМАЧ. Слухає UDP, збирає 500k-океан(и), деспредингом за спільним
резонансним ключем відновлює повідомлення й перевіряє CRC.

Запуск (спершу запусти Bob, потім Alice):
    python bob.py [--host 0.0.0.0] [--port 5005] [--password PW] [--expect N]
--expect N: усереднити N океанів (Alice має слати з --repeat N) — глибший стелс.
"""
import argparse
import socket
import struct
import sys

import numpy as np

import covert

CHUNK = 1000
MAGIC_HDR, MAGIC_DAT, MAGIC_FIN = b"CVRH", b"CVRD", b"CVRF"


def receive_one_ocean(sock: socket.socket) -> np.ndarray | None:
    """Зібрати рівно один океан: чекає HDR, потім DAT-пакети, завершує на FIN/повноті."""
    ocean = None
    num_chunks = ocean_size = None
    got = set()
    while True:
        try:
            data, _ = sock.recvfrom(1 << 16)
        except socket.timeout:
            return ocean if (ocean is not None and num_chunks and len(got) == num_chunks) else None
        tag = data[:4]
        if tag == MAGIC_HDR:
            num_chunks, ocean_size = struct.unpack("!II", data[4:12])
            if ocean is None:
                ocean = np.zeros(ocean_size, dtype=float)
                print(f"[BOB] Заголовок: {num_chunks} пакетів, океан {ocean_size}. Ловлю...")
        elif tag == MAGIC_DAT and ocean is not None:
            cid = struct.unpack("!I", data[4:8])[0]
            floats = struct.unpack(f"!{(len(data)-8)//8}d", data[8:])
            ocean[cid * CHUNK:cid * CHUNK + len(floats)] = floats
            got.add(cid)
            if len(got) % 100 == 0:
                print(f"    <- {len(got)}/{num_chunks}")
        elif tag == MAGIC_FIN and ocean is not None:
            if num_chunks and len(got) >= num_chunks:
                return ocean
            # інакше — чекаємо на добір втрачених пакетів до таймауту


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=5005)
    ap.add_argument("--password", default="MY_SECRET_PASSWORD")
    ap.add_argument("--expect", type=int, default=1)
    args = ap.parse_args()

    print(f"[BOB] Генерую резонансний ключ з пароля...")
    K = covert.derive_key(args.password)

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1 << 22)
    sock.bind((args.host, args.port))
    sock.settimeout(10.0)
    print(f"[BOB] Слухаю {args.host}:{args.port}. Чекаю на океан(и)...")

    oceans = []
    while len(oceans) < args.expect:
        o = receive_one_ocean(sock)
        if o is None:
            if oceans:
                break
            print("[BOB] Таймаут без даних. Спробуй ще раз.")
            return 1
        oceans.append(o)
        print(f"[BOB] Океан {len(oceans)}/{args.expect} зібрано.")

    msg = covert.recover(K, oceans if len(oceans) > 1 else oceans[0])
    print("\n=========================================")
    if msg is None:
        print("[BOB] CRC НЕ ЗБІГСЯ — декод брудний (невірний пароль або втрати пакетів).")
    else:
        print(f"[BOB] ВІДНОВЛЕНО (CRC OK): '{msg}'")
    print("=========================================")
    return 0 if msg is not None else 2


if __name__ == "__main__":
    sys.exit(main())
