import csv
from collections import Counter
from pathlib import Path

INVENTARIO = Path("inventario_cartas.csv")

VALID_LANGS = {"es", "en", "pt", "fr", "de", "it", "ja", "ko", "ru", "zhs", "zht"}
VALID_CONDITIONS = {"NM", "M", "EX", "SP", "VG", "MP", "PL", "HP"}


def main() -> int:
    if not INVENTARIO.exists():
        print(f"[ERROR] No existe {INVENTARIO}")
        return 2

    rows = list(csv.DictReader(INVENTARIO.open(encoding="utf-8", newline="")))
    if not rows:
        print("[ERROR] El inventario está vacío.")
        return 2

    errors: list[str] = []
    warnings: list[str] = []

    ids = [r.get("id", "").strip() for r in rows]
    img_urls = [r.get("image_url", "").strip() for r in rows]

    duplicate_ids = [k for k, v in Counter(ids).items() if k and v > 1]
    duplicate_images = [k for k, v in Counter(img_urls).items() if k and v > 1]

    if duplicate_ids:
        errors.append(f"IDs duplicados: {len(duplicate_ids)}")
    if duplicate_images:
        errors.append(f"image_url duplicadas: {len(duplicate_images)}")

    invalid_lang = Counter((r.get("lang") or "").lower().strip() for r in rows if (r.get("lang") or "").lower().strip() not in VALID_LANGS)
    if invalid_lang:
        warnings.append(f"Idiomas fuera de catálogo: {dict(invalid_lang)}")

    invalid_cond = Counter((r.get("condition") or "").upper().strip() for r in rows if (r.get("condition") or "").upper().strip() not in VALID_CONDITIONS)
    if invalid_cond:
        warnings.append(f"Condiciones fuera de catálogo: {dict(invalid_cond)}")

    missing_prices = sum(not (r.get("price_clp") or "").strip() for r in rows)
    if missing_prices:
        warnings.append(f"Cartas sin price_clp: {missing_prices}")

    invalid_qty = 0
    for r in rows:
        qty = (r.get("quantity") or "").strip()
        try:
            if int(qty) <= 0:
                invalid_qty += 1
        except Exception:
            invalid_qty += 1
    if invalid_qty:
        errors.append(f"Filas con quantity inválida: {invalid_qty}")

    sold_rows = sum((r.get("status") or "").strip().lower() == "sold" for r in rows)

    print("=== RESUMEN INVENTARIO ===")
    print(f"Total filas: {len(rows)}")
    print(f"Cartas sold: {sold_rows}")
    print(f"Cartas sin precio: {missing_prices}")

    if errors:
        print("\n[ERRORES]")
        for e in errors:
            print(f" - {e}")

    if warnings:
        print("\n[ADVERTENCIAS]")
        for w in warnings:
            print(f" - {w}")

    if errors:
        print("\n[FAIL] Validación con errores.")
        return 1

    print("\n[OK] Validación finalizada sin errores críticos.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
