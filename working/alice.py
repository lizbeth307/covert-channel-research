"""
alice.py — ПЕРЕДАВАЧ через публічне дзеркало (як оригінальний eternal_engine).
Створює точку віддзеркалення на jsonblob і в циклі перезаписує її свіжим океаном
шуму з розчиненим повідомленням. Bob із будь-якої мережі забирає її за ID.

Запуск:
    python alice.py "SECRET TEXT" [--password PW] [--cycles N] [--relay URL]
Виводить REFLECTION ID — передай його Bob. Текст — до 29 байт UTF-8.
"""
import argparse
import sys
import time

import numpy as np

import covert
import relay


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("message")
    ap.add_argument("--password", default="GLOBAL_RESONANCE_KEY")
    ap.add_argument("--cycles", type=int, default=0, help="0 = нескінченно; N = стільки републішів")
    ap.add_argument("--interval", type=float, default=2.0, help="пауза між циклами, с (не банити API)")
    ap.add_argument("--relay", default=relay.DEFAULT_RELAY)
    args = ap.parse_args()

    if len(args.message.encode("utf-8")) > covert.MAX_PAYLOAD:
        print(f"[ALICE] Повідомлення задовге: макс {covert.MAX_PAYLOAD} байт.")
        return 1

    print(f"[ALICE] Секретне повідомлення: '{args.message}'")
    print(f"[ALICE] Генерую резонансний ключ ({covert.OCEAN_SIZE}x{covert.N_BITS}) з пароля...")
    K = covert.derive_key(args.password)
    M = covert.frame_message(args.message)
    eve_snr = covert.ALPHA * np.sqrt(covert.N_BITS)

    # 1. Створити точку віддзеркалення (порожній океан для отримання ID)
    print(f"[ALICE] Створюю точку віддзеркалення на {args.relay} ...")
    blob_id = relay.create({"ocean_wave": np.zeros(covert.OCEAN_SIZE).tolist()}, args.relay)
    print("=" * 54)
    print(f"  REFLECTION ID: {blob_id}")
    print("  Передай цей ID Bob. Він може запустити перехоплювач ЗАРАЗ.")
    print("=" * 54)
    print(f"[ALICE] Eve-SNR ~ {eve_snr:.3f} (сигнал ~{1/eve_snr:.0f}x під шумом). "
          f"Ctrl+C щоб зупинити.\n")

    # 2. Вічний цикл: щоразу свіжий шум із тим самим прихованим сигналом
    cycle = 0
    try:
        while args.cycles == 0 or cycle < args.cycles:
            ocean = covert.dissolve(K, M)
            relay.put(blob_id, {"ocean_wave": ocean.tolist()}, args.relay)
            cycle += 1
            print(f"[ALICE] Цикл {cycle}: океан оновлено на дзеркалі.")
            if args.cycles == 0 or cycle < args.cycles:
                time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n[ALICE] Двигун зупинено. Сигнал розчинився з дзеркала.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
