"""Frozen CLIP ViT-B/32 image embeddings for the 1,000 dataset images (as stored, including degradations)."""
import numpy as np
import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

from common import CACHE, DATA, load_cases


def main():
    df = load_cases()
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32").to(dev).eval()
    proc = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
    embs = []
    with torch.no_grad():
        for i in range(0, len(df), 32):
            ims = [Image.open(DATA / p).convert("RGB") for p in df.image_path.iloc[i:i + 32]]
            x = proc(images=ims, return_tensors="pt").to(dev)
            out = model.get_image_features(**x)
            e = out if isinstance(out, torch.Tensor) else out.pooler_output
            e = torch.nn.functional.normalize(e, dim=-1)
            embs.append(e.cpu().numpy())
    E = np.vstack(embs).astype(np.float32)
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE / "clip_v2.npz", case_id=df.case_id.values, emb=E)
    print("saved", E.shape, "device", dev)


if __name__ == "__main__":
    main()
