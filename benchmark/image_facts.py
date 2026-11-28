"""Compute visible extent and look up shooting angle from CarDD."""

from collections import Counter, defaultdict
from dataclasses import dataclass
import json
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

from paths import repo_path


EXPECTED_EXTENTS = {"localized": 544, "moderate": 738, "extensive": 1806, "ambiguous": 912}


@dataclass(frozen=True)
class ImageFacts:
    path: Path
    extent: str
    angle: str
    area: float
    n_instances: int
    damage_types: list[str]


def extent_bucket(rules, area, n_instances, damage_types):
    if (damage_types <= set(rules["surface_types"])
            and area <= rules["localized_max_area"]
            and n_instances <= rules["localized_max_instances"]):
        return "localized"
    if (area >= rules["extensive_min_area"]
            or (damage_types.intersection(rules["structural_types"])
                and area >= rules["extensive_min_area_with_structural_type"])):
        return "extensive"
    if rules["moderate_min_area"] <= area <= rules["moderate_max_area"]:
        return "moderate"
    return "ambiguous"


def load_images(config):
    paths = config["paths"]
    coco = repo_path(paths["cardd_coco_dir"])
    info = pd.read_excel(repo_path(paths["image_info_xlsx"])).set_index("file_name")
    facts = []
    pool_counts = defaultdict(Counter)
    for subset in ("train2017", "val2017", "test2017"):
        data = json.loads((coco / "annotations" / f"instances_{subset}.json").read_text())
        categories = {cat["id"]: cat["name"] for cat in data["categories"]}
        by_image = defaultdict(list)
        for ann in data["annotations"]:
            by_image[ann["image_id"]].append(ann)
        for image in sorted(data["images"], key=lambda item: item["file_name"]):
            annotations = by_image[image["id"]]
            canvas = Image.new("1", (image["width"], image["height"]), 0)
            draw = ImageDraw.Draw(canvas)
            for ann in annotations:
                segmentation = ann["segmentation"]
                if isinstance(segmentation, list):
                    for polygon in segmentation:
                        if len(polygon) >= 6:
                            draw.polygon(polygon, fill=1)
            area = float(np.asarray(canvas).mean())
            types = {categories[ann["category_id"]] for ann in annotations}
            extent = extent_bucket(config["extent"], area, len(annotations), types)
            name = image["file_name"]
            raw_angle = info.at[name, "shooting angle"]
            angle = "missing" if pd.isna(raw_angle) else str(raw_angle).strip()
            pool_counts[extent][angle] += 1
            if extent != "ambiguous" and angle in config["photo_angles_allowed"]:
                facts.append(ImageFacts(
                    coco / subset / name, extent, angle, area, len(annotations), sorted(types)
                ))

    totals = {extent: pool_counts[extent].total() for extent in EXPECTED_EXTENTS}
    if totals != EXPECTED_EXTENTS:
        raise RuntimeError(f"CarDD extent pools differ from the spec. Got {totals}.")
    return facts, {
        "by_extent": totals,
        "by_extent_and_angle": {
            extent: dict(sorted(pool_counts[extent].items())) for extent in totals
        },
    }
