from math import radians, sin, cos, asin, sqrt, isfinite


def distance_km(a, b, c, d):
    a, b, c, d = map(radians, (a, b, c, d))
    h = sin((c - a) / 2) ** 2 + cos(a) * cos(c) * sin((d - b) / 2) ** 2
    return 6371 * 2 * asin(sqrt(min(1, max(0, h))))


def rank(stores, basket, lat, lon):
    if not basket or any(type(q) is not int or q <= 0 for q in basket.values()):
        raise ValueError("Invalid basket")
    if (
        not isfinite(lat)
        or not isfinite(lon)
        or not -90 <= lat <= 90
        or not -180 <= lon <= 180
    ):
        raise ValueError("Invalid coordinates")
    candidates = []
    for store in stores:
        if not store["approved"] or any(
            store["stock"].get(p, 0) < q for p, q in basket.items()
        ):
            continue
        d = distance_km(lat, lon, store["lat"], store["lon"])
        score = 0.4 / (1 + d) + 0.3 + 0.3 * store["reliability"] / 5
        candidates.append(
            {
                "id": store["id"],
                "name": store["name"],
                "distance": d,
                "score": score,
                "reliability": store["reliability"],
            }
        )
    candidates.sort(key=lambda c: (-c["score"], c["distance"], c["id"]))
    for candidate in candidates:
        candidate["score"] = round(candidate["score"], 4)
        candidate["distance"] = round(candidate["distance"], 2)
    return candidates
