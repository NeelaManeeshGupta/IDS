import numpy as np
import pandas as pd

ATTACK_PROFILES = {
    "normal": {
        "duration": (10, 8),
        "src_bytes": (200, 150),
        "dst_bytes": (180, 120),
        "count": (50, 20),
        "srv_count": (40, 15),
        "same_srv_rate": (0.85, 0.08),
        "diff_srv_rate": (0.05, 0.05),
    },
    "dos": {
        "duration": (0.5, 0.6),
        "src_bytes": (30, 20),
        "dst_bytes": (5, 8),
        "count": (200, 50),
        "srv_count": (180, 35),
        "same_srv_rate": (0.95, 0.04),
        "diff_srv_rate": (0.01, 0.02),
    },
    "probe": {
        "duration": (15, 9),
        "src_bytes": (30, 25),
        "dst_bytes": (120, 90),
        "count": (90, 30),
        "srv_count": (85, 28),
        "same_srv_rate": (0.4, 0.2),
        "diff_srv_rate": (0.5, 0.2),
    },
    "r2l": {
        "duration": (2.5, 2.1),
        "src_bytes": (1.5, 2.5),
        "dst_bytes": (1.8, 2.7),
        "count": (20, 10),
        "srv_count": (18, 8),
        "same_srv_rate": (0.25, 0.14),
        "diff_srv_rate": (0.55, 0.12),
    },
    "u2r": {
        "duration": (0.08, 0.12),
        "src_bytes": (0.4, 0.7),
        "dst_bytes": (0.3, 0.6),
        "count": (18, 10),
        "srv_count": (15, 8),
        "same_srv_rate": (0.12, 0.1),
        "diff_srv_rate": (0.65, 0.1),
    },
}

FEATURE_NAMES = [
    "duration",
    "src_bytes",
    "dst_bytes",
    "wrong_fragment",
    "urgent",
    "hot",
    "num_failed_logins",
    "count",
    "srv_count",
    "same_srv_rate",
    "diff_srv_rate",
    "dst_host_count",
    "dst_host_srv_count",
]


def _clamp(value, minimum, maximum):
    return max(min(value, maximum), minimum)


def _generate_profile(profile):
    values = {
        "duration": abs(np.random.normal(*profile["duration"])),
        "src_bytes": abs(np.random.normal(*profile["src_bytes"])),
        "dst_bytes": abs(np.random.normal(*profile["dst_bytes"])),
        "wrong_fragment": np.random.poisson(0.03 if profile is ATTACK_PROFILES["normal"] else 0.2),
        "urgent": np.random.binomial(1, 0.005 if profile is ATTACK_PROFILES["normal"] else 0.04),
        "hot": np.random.randint(0, 5 if profile is ATTACK_PROFILES["normal"] else 10),
        "num_failed_logins": np.random.poisson(0.1 if profile is ATTACK_PROFILES["normal"] else 0.9),
        "count": abs(np.random.normal(*profile["count"])),
        "srv_count": abs(np.random.normal(*profile["srv_count"])),
        "same_srv_rate": _clamp(np.random.normal(*profile["same_srv_rate"]), 0, 1),
        "diff_srv_rate": _clamp(np.random.normal(*profile["diff_srv_rate"]), 0, 1),
        "dst_host_count": abs(np.random.normal(70, 30) if profile is ATTACK_PROFILES["normal"] else np.random.normal(30, 20)),
        "dst_host_srv_count": abs(np.random.normal(50, 20) if profile is ATTACK_PROFILES["normal"] else np.random.normal(18, 15)),
    }
    values["count"] = _clamp(values["count"], 1, 255)
    values["srv_count"] = _clamp(values["srv_count"], 1, 255)
    return values


def build_synthetic_dataset(sample_count: int = 500, random_seed: int = 42) -> pd.DataFrame:
    np.random.seed(random_seed)
    rows = []
    labels = []
    attack_types = list(ATTACK_PROFILES.keys())
    weights = [0.55, 0.2, 0.15, 0.06, 0.04]

    for _ in range(sample_count):
        attack = np.random.choice(attack_types, p=weights)
        profile = ATTACK_PROFILES[attack]
        rows.append(_generate_profile(profile))
        labels.append(attack)

    df = pd.DataFrame(rows)
    df["attack_type"] = labels
    df["binary_label"] = df["attack_type"].apply(lambda x: 0 if x == "normal" else 1)
    return df


def build_live_event(base_df: pd.DataFrame, random_seed: int = None) -> pd.DataFrame:
    if random_seed is not None:
        np.random.seed(random_seed)
    new_type = np.random.choice(list(ATTACK_PROFILES.keys()), p=[0.6, 0.15, 0.12, 0.08, 0.05])
    event = _generate_profile(ATTACK_PROFILES[new_type])
    event["attack_type"] = new_type
    event["binary_label"] = 0 if new_type == "normal" else 1
    return pd.DataFrame([event])
