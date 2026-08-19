"""
selftest.py — офлайн-доказ коректності (без мережі).
Проганяє encode->decode на випадкових повідомленнях і на ролі Єви, друкує статистику.

    python selftest.py            # 200 повідомлень
    python selftest.py 1000       # більше
"""
import sys
import numpy as np
import covert


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    print(f"[SELFTEST] Профіль: OCEAN={covert.OCEAN_SIZE}, N_BITS={covert.N_BITS}, "
          f"alpha={covert.ALPHA}, ємність={covert.MAX_PAYLOAD} байт")
    print("[SELFTEST] Генерую ключ...")
    K = covert.derive_key("MY_SECRET_PASSWORD")
    K_wrong = covert.derive_key("WRONG_PASSWORD")

    rng = np.random.default_rng(0)
    perfect = 0
    eve_snr = covert.ALPHA * np.sqrt(covert.N_BITS)
    wrong_key_reads = 0
    var_zscores = []

    for _ in range(n):
        L = rng.integers(1, covert.MAX_PAYLOAD + 1)
        msg = "".join(chr(rng.integers(32, 127)) for _ in range(int(L)))
        M = covert.frame_message(msg)
        ocean = covert.dissolve(K, M, rng=rng)

        if covert.recover(K, ocean) == msg:
            perfect += 1

        var_zscores.append((np.var(ocean) - 1.0) / np.sqrt(2.0 / covert.OCEAN_SIZE))

        if covert.recover(K_wrong, ocean) is not None:
            wrong_key_reads += 1

    mean_abs_z = np.mean(np.abs(var_zscores))

    print(f"\n[SELFTEST] Правильний ключ: чистих повідомлень {perfect}/{n} "
          f"({perfect / n * 100:.2f}%)")
    print(f"[SELFTEST] Неправильний ключ пройшов CRC: {wrong_key_reads}/{n} (має бути 0)")
    print(f"[SELFTEST] Eve-SNR = {eve_snr:.3f}  (сигнал ~{1 / eve_snr:.0f}x під рівнем шуму)")
    print(f"[SELFTEST] Витончена Єва (z-тест дисперсії): середнє |z| ~ {mean_abs_z:.1f} sigma")
    if mean_abs_z > 3:
        print("           ^ Єва може помітити надлишок дисперсії з цим alpha/ocean.")
        print("             Лік: менший alpha + усереднення (--expect N) ховає сигнал глибше.")
    else:
        print("           ^ сигнал під порогом детекції навіть для точного z-тесту.")

    ok = (perfect == n and wrong_key_reads == 0)
    print(f"\n[SELFTEST] РЕЗУЛЬТАТ: {'PASS' if ok else 'FAIL — див. цифри вище'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
