"""One-time pre-experiment allocation. Never overwrite an existing manifest."""
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "artifacts/duplicates"
SEED = 20261223


def allocate():
    groups = json.loads((META / "final_groups.json").read_text())
    inventory = json.loads((META / "inventory.json").read_text())
    ids = (ROOT / "data/invoice-ids.txt").read_text(encoding="utf-8-sig").split()
    if (len(groups) != 350 or any(len(g) != 1 for g in groups)
            or sorted(g[0] for g in groups) != sorted(ids)
            or sorted(ids) != sorted(inventory)):
        raise ValueError("Expected exactly 350 reviewed singleton groups matching the inventory")

    # Larger screened families proxy frequently recurring layouts.
    families = json.loads((META / "proposed_groups.json").read_text())
    layout = {name: group[0] for group in families if len(group) >= 5 for name in group}
    strata = defaultdict(list)
    for (name,) in groups:
        pages = inventory[name]["pages"]
        key = layout.get(name, f"pages-{min(pages, 3)}")
        strata[key].append(name)

    # Largest remainder allocation using integer arithmetic.
    quotas = {key: len(names) * 200 // 350 for key, names in strata.items()}
    order = sorted(strata, key=lambda k: (-(len(strata[k]) * 200 % 350), k))
    for key in order[:200 - sum(quotas.values())]:
        quotas[key] += 1

    def rank(name):
        return hashlib.sha256(f"{SEED}:{name}".encode()).digest()

    dev = []
    for key in sorted(strata):
        names = sorted(strata[key], key=rank)
        dev.extend(names[:quotas[key]])
        print(key, quotas[key], len(names) - quotas[key])
    return {"seed": SEED, "dev": sorted(dev), "test": sorted(set(ids) - set(dev))}


if __name__ == "__main__":
    result = allocate()
    with (ROOT / "data/split.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
