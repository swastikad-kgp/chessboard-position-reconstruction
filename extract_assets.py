import json
import base64
from pathlib import Path

notebook = json.loads(
    Path("chessboard_scanner.ipynb").read_text(encoding="utf-8")
)

assets = Path("assets")
assets.mkdir(exist_ok=True)

names = [
    "input_board",
    "detected_edges",
    "detected_corners",
    "rectified_board",
    "reconstructed_board",
    "stress_test",
    "ideal_crop",
    "detected_crop"
]

i = 0

for cell in notebook["cells"]:
    for output in cell.get("outputs", []):
        data = output.get("data", {})

        if "image/png" in data:
            image = data["image/png"]

            if isinstance(image, list):
                image = "".join(image)

            path = assets / f"{names[i]}.png"
            path.write_bytes(base64.b64decode(image))
            print(f"Saved {path}")
            i += 1

print(f"Extracted {i} images")