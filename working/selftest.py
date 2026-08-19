"""
selftest.py — офлайн-доказ коректності (без мережі).
Проганяє encode->decode на випадкових повідомленнях і на ролі Єви, друкує статистику.

    python selftest.py            # 200 повідомлень
    python selftest.py 1000       # більше
"""
import sys
import numpy as np
import covert


def main() -> int:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    print(f"[SELFTEST] Профіль: OCEAN={covert.OCEAN_SIZE}, N_BITS={covert.N_BITS}, "
          f"alpha={covert.ALPHA}, ємність={covert.MAX_PAYLOAD} байт")
    print("[SELFTEST] Генерую ключ...")
    K = covert.derive_key("MY_SECRET_PASSWORD")
    K_wrong = covert.derive_key("WRONG_PASSWORD")

    rng = np.random.default_rng(0)
    BINS = np.linspace(-6, 6, 257)          # фіксовані біни — чесне порівняння ентропії
    perfect = 0
    eve_crude_detects = 0                    # груба Єва з оригіналу (поріг ентропії/дисперсії)
    var_zscores = []                         # витончена Єва: z-тест дисперсії
    eve_snr = covert.ALPHA * np.sqrt(covert.N_BITS)
    wrong_key_reads = 0

    for _ in range(n):
        L = rng.integers(1, covert.MAX_PAYLOAD + 1)
        msg = "".join(chr(rng.integers(32, 127)) for _ in range(int(L)))
        M = covert.frame_message(msg)
        ocean = covert.dissolve(K, M, rng=rng)

        # Bob (правильний ключ) — має відновити точно й пройти CRC
        if covert.recover(K, ocean) == msg:
            perfect += 1

        # Груба Єва (як в оригіналі): ентропія/дисперсія проти чистого еталона, фіксовані біни
        pure = rng.standard_normal(covert.OCEAN_SIZE)
        d_ent = abs(_entropy(ocean, BINS) - _entropy(pure, BINS))
        d_var = abs(np.var(ocean) - np.var(pure))
        if d_ent > 0.5 or d_var > 0.1:
            eve_crude_detects += 1
        # Витончена Єва: наскільки дисперсія відхилена від 1 у сигмах (std_var = sqrt(2/OCEAN))
        var_zscores.append((np.var(ocean) - 1.0) / np.sqrt(2.0 / covert.OCEAN_SIZE))

        # Bob із НЕПРАВИЛЬНИМ паролем — CRC має відсікти (жодного витоку)
        if covert.recover(K_wrong, ocean) is not None:
            wrong_key_reads += 1

    print(f"\n[SELFTEST] Правильний ключ: чистих повідомлень {perfect}/{n} "
          f"({perfect/n*100:.2f}%)")
    print(f"[SELFTEST] Неправильний ключ пройшов CRC: {wrong_key_reads}/{n} (має бути 0)")
    print(f"[SELFTEST] Eve-SNR = {eve_snr:.3f}  (сигнал ~{1/eve_snr:.0f}x під рівнем шуму)")
    print(f"[SELFTEST] Груба Єва (ентропія/дисперсія) виявила: {eve_crude_detects}/{n} (має бути 0)")
    print(f"[SELFTEST] Витончена Єва (z-тест дисперсії): середнє |z| ~ {np.mean(np.abs(var_zscores)):.1f} sigma")
    print("           ^ чесно: точний вимір дисперсії по всьому океану бачить надлишок ~1.6%.")
    print("             Щоб сховатися й від цього — знизь alpha і збери кілька океанів (--expect N).")
    ok = (perfect == n and eve_crude_detects == 0 and wrong_key_reads == 0)
    print(f"\n[SELFTEST] РЕЗУЛЬТАТ: {'PASS' if ok else 'див. цифри вище'}")
    return 0 if ok else 1


def _entropy(x: np.ndarray, bins) -> float:
    hist, _ = np.histogram(x, bins=bins, density=True)
    hist = hist[hist > 0]
    return float(-np.sum(hist * np.log2(hist)))


if __name__ == "__main__":
    sys.exit(main())
