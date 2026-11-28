"""Assign photo quality and write clear or degraded JPEGs."""

from collections import defaultdict
import io
from math import sqrt
from shutil import copyfile

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

from allocate import candidate_buckets


def assign_mild(config, cases, rng):
    label_for = config["reason_to_label"]
    share = config["degradation"]["mild_share_per_label"]
    for label in config["labels"]:
        eligible = [case for case in cases if case.quality != "severe" and label_for[case.reason] == label]
        for index in rng.permutation(len(eligible))[:round(share * len(eligible))]:
            eligible[index].quality = "mild"


def reserve_photos(cases, images, rng):
    used = {case.image.path for case in cases}
    unused = [image for image in images if image.path not in used]
    pools = defaultdict(list)
    for index in reversed(rng.permutation(len(unused))):
        image = unused[index]
        pools[image.extent, image.angle].append(image)
    return pools


def open_rgb(path):
    with Image.open(path) as original:
        image = original.convert("RGB")
    return image


def edge_variance(image):
    edges = image.convert("L").filter(ImageFilter.FIND_EDGES)
    return float(np.asarray(edges, dtype=np.float64).var())


def save_blurred(config, case, row, destination, radius, reserves):
    # The verifier measures the effect after JPEG encoding. Keep the original
    # uniform operation and radius draws when trying another compatible source.
    limit = 0.6 if case.quality == "mild" else 0.1
    original = case.image
    original_bucket = (original.extent, original.angle)

    def passes(photo):
        image = open_rgb(photo.path)
        modified = image.filter(ImageFilter.GaussianBlur(radius))
        modified.save(destination, format="JPEG", quality=config["degradation"]["output_jpeg_quality"])
        ratio = edge_variance(open_rgb(destination)) / max(1e-6, edge_variance(image))
        return ratio <= limit

    if passes(original):
        return
    options = candidate_buckets(config, row, case.base_reason or case.reason, sorted(reserves))
    for bucket in sorted(options, key=lambda key: key != original_bucket):
        pool = reserves[bucket]
        for index in reversed(range(len(pool))):
            if passes(pool[index]):
                case.image = pool.pop(index)
                reserves[original_bucket].append(original)
                return
    raise RuntimeError(
        f"Quota {case.reason}: no unused compatible source produced a {case.quality} blur "
        f"at the sampled radius {radius} that met the verifier's edge-variance threshold."
    )


def write_image(config, case, row, destination, reserves, rng):
    if case.quality == "clear":
        copyfile(case.image.path, destination)
        return "none", {}

    rules = config["degradation"]
    operations = rules[f"{case.quality}_ops"]
    op = list(operations)[rng.integers(len(operations))]
    limits = operations[op]
    if op == "blur":
        radius = float(rng.uniform(*limits["radius"]))
        save_blurred(config, case, row, destination, radius, reserves)
        return op, {"radius": radius}

    image = open_rgb(case.image.path)
    if op == "low_light":
        factor = float(rng.uniform(*limits["factor"]))
        modified = ImageEnhance.Brightness(image).enhance(factor)
        params = {"factor": factor}
    elif op == "jpeg":
        low, high = limits["quality"]
        jpeg_quality = int(rng.integers(low, high + 1))
        with io.BytesIO() as buffer:
            image.save(buffer, format="JPEG", quality=jpeg_quality)
            buffer.seek(0)
            with Image.open(buffer) as recompressed:
                modified = recompressed.convert("RGB")
        params = {"quality": jpeg_quality}
    else:
        fraction = float(rng.uniform(*limits["keep_area_fraction"]))
        corners = limits["corners"]
        corner = corners[rng.integers(len(corners))]
        width = round(image.width * sqrt(fraction))
        height = round(image.height * sqrt(fraction))
        x = 0 if corner.endswith("left") else image.width - width
        y = 0 if corner.startswith("top") else image.height - height
        modified = image.crop((x, y, x + width, y + height))
        params = {"keep_area_fraction": fraction, "corner": corner}

    modified.save(destination, format="JPEG", quality=rules["output_jpeg_quality"])
    return op, params
