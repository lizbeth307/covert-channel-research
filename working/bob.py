"""
bob.py — ПРИЙМАЧ через публічне дзеркало (пара до alice.py / eternal_engine).
Забирає океан шуму з jsonblob за REFLECTION ID, деспредингом за спільним
резонансним ключем відновлює повідомлення й перевіряє CRC.

Запуск (Alice вже крутиться і видала REFLECTION ID):
    python bob.py <REFLECTION_ID> [--password PW] [--expect N] [--relay URL]
--expect N: усереднити N океанів (Alice має крутитися >=N циклів) — глибший стелс.
"""
import argparse
import sys
import time

import numpy as np

import covert
import relay


def fetch_ocean(blob_id, base):
    """Забрати один океан з дзеркала. None, якщо дані порожні/невалідні."""
    try:
        data = relay.get(blob_id, base)
    except Exception as e:
        print(f"[BOB] Помилка завантаження: {e}")
        return None
    wave = data.get("ocean_wave")
    if not wave:
        return None
    return np.array(wave, dtype=float)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("blob_id", help="REFLECTION ID від Alice")
    ap.add_argument("--password", default="GLOBAL_RESONANCE_KEY")
    ap.add_argument("--expect", type=int, default=1,
                    help="скільки океанів усереднити (Alice має крутитися >=N циклів)")
    ap.add_argument("--interval", type=float, default=3.0,
                    help="пауза між забірками, с (дати Alice час оновити дзеркало)")
    ap.add_argument("--relay", default=relay.DEFAULT_RELAY)
    args = ap.parse_args()

    print(f"[BOB] Генерую резонансний ключ ({covert.OCEAN_SIZE}x{covert.N_BITS}) з пароля...")
    K = covert.derive_key(args.password)

    print(f"[BOB] Забираю океан(и) з дзеркала {args.blob_id}...")

    oceans = []
    prev_hash = None
    retries = 0
    max_retries = 30

    while len(oceans) < args.expect:
        ocean = fetch_ocean(args.blob_id, args.relay)
        if ocean is None:
            retries += 1
            if retries >= max_retries:
                print("[BOB] Забагато спроб без даних. Перевір ID і чи Alice працює.")
                return 1
            time.sleep(args.interval)
            continue

        cur_hash = hash(ocean.tobytes())
        if cur_hash == prev_hash:
            retries += 1
            if retries >= max_retries:
                break
            time.sleep(args.interval)
            continue

        prev_hash = cur_hash
        retries = 0
        oceans.append(ocean)
        print(f"[BOB] Океан {len(oceans)}/{args.expect} забрано ({len(ocean)} float).")

        if len(oceans) < args.expect:
            time.sleep(args.interval)

    if not oceans:
        print("[BOB] Жодного океану не отримано.")
        return 1

    msg = covert.recover(K, oceans if len(oceans) > 1 else oceans[0])
    print("\n=========================================")
    if msg is None:
        print("[BOB] CRC НЕ ЗБІГСЯ — декод брудний (невірний пароль або пошкоджені дані).")
    else:
        print(f"[BOB] ВІДНОВЛЕНО (CRC OK): '{msg}'")
    print("=========================================")
    return 0 if msg is not None else 2


if __name__ == "__main__":
    sys.exit(main())
