# Chessboard Position Reconstruction

An end-to-end computer vision pipeline for recovering chess positions from perspective-distorted images of printed chess diagrams. The system combines classical image processing, projective geometry and convolutional neural networks to reconstruct board configurations in Forsythâ€“Edwards Notation (FEN).

Developed during the Winter School of AI & Robotics 2026, Technology Robotix Society, IIT Kharagpur.

## Overview

The pipeline localizes a chessboard within a simulated photograph, corrects perspective distortion, extracts individual squares and classifies their contents using a lightweight CNN.

![Input chessboard](assets/input_board.png)

## Pipeline

```mermaid
flowchart TD
    A[Input Image] --> B[Edge Detection]
    B --> C[Hough Line Detection]
    C --> D[Corner Estimation]
    D --> E[Perspective Rectification]
    E --> F[Square Extraction]
    F --> G[CNN Classification]
    G --> H[Board Reconstruction]
    H --> I[FEN Encoding]
```

## Methodology

### 1. Edge Detection

Gaussian smoothing reduces image noise before Sobel derivatives are used to estimate spatial gradients. Non-maximum suppression and hysteresis thresholding produce a thin binary edge map.

![Edge detection](assets/detected_edges.png)

### 2. Board Localization

Hough voting identifies the four outer boundary lines using the normal representation of a line. Pairwise intersections determine the board corners.

Restricting the search to outer image regions reduces interference from internal grid lines and chess pieces.

![Board localization](assets/detected_corners.png)

### 3. Perspective Rectification

A homography maps the detected quadrilateral to a canonical 256 Ã— 256 board. The rectified image is divided into 64 square crops of size 32 Ã— 32 pixels.

![Rectified board](assets/rectified_board.png)

### 4. Chess Piece Classification

Each crop is normalized using local background intensity and downsampled to 16 Ã— 16 pixels.

The classifier distinguishes 13 classes: an empty square and the six chess piece types for each colour.

The convolution operation is implemented explicitly using PyTorch's `Tensor.unfold` and matrix multiplication rather than a predefined convolutional layer.

| Layer | Output dimensions |
|---|---|
| Preprocessed input | 16 Ã— 16 |
| Convolution (6 filters, 3 Ã— 3) | 14 Ã— 14 Ã— 6 |
| ReLU | 14 Ã— 14 Ã— 6 |
| Average pooling (2 Ã— 2) | 7 Ã— 7 Ã— 6 |
| Flatten | 294 |
| Linear classifier | 13 |

The model is trained on synthetically generated labelled crops with variations in piece position, scale, background intensity and ink intensity.

Training uses cross-entropy loss and the Adam optimizer.

| Training parameter | Value |
|---|---|
| Training samples | 1,300 |
| Validation samples | 208 |
| Epochs | 16 |
| Batch size | 40 |
| Learning rate | 0.004 |

### 5. Position Reconstruction

All 64 squares are classified in a single batch. The predictions are arranged into an 8 Ã— 8 grid and converted into the piece-placement field of FEN.

![Reconstructed position](assets/reconstructed_board.png)

## Experimental Results

### Classifier Validation

| Epoch | Validation accuracy |
|---|---:|
| 4 | 94.2% |
| 8 | 97.6% |
| 12 | 98.6% |
| 16 | 98.6% |

### End-to-End Evaluation

| Evaluation scenario | Correct squares | Square accuracy |
|---|---:|---:|
| Ideal board crops | 64/64 | 100.00% |
| Perspective-distorted board (seed 17) | 61/64 | 95.31% |
| Stress test (seed 25) | 57/64 | 89.06% |

The results were reproduced locally on Windows using Python 3.12.

The difference between ideal-crop and detected-crop accuracy indicates that geometric localization and perspective rectification contribute to reconstruction errors.

## Failure Analysis

The pipeline was evaluated on a second simulated photograph without retraining the classifier.

![Stress test](assets/stress_test.png)

In one failure case, a black rook was classified as a white rook despite being correctly recognized from its ideal crop.

| Ideal crop | Detected crop |
|---|---|
| ![Ideal crop](assets/ideal_crop.png) | ![Detected crop](assets/detected_crop.png) |

Visual inspection revealed blurring, imperfect centering and interference from neighbouring squares. These observations suggest that localization and resampling errors affect downstream classification.

## Repository Structure

```text
chessboard-position-reconstruction/
â”œâ”€â”€ assets/
â”œâ”€â”€ chessboard_scanner.ipynb
â”œâ”€â”€ extract_assets.py
â”œâ”€â”€ requirements.txt
â”œâ”€â”€ .gitignore
â””â”€â”€ README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/swastikad-kgp/chessboard-position-reconstruction.git
cd chessboard-position-reconstruction
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Open `chessboard_scanner.ipynb` in VS Code or a compatible Jupyter environment, select the virtual environment as the kernel and execute all cells sequentially.

No external dataset or pretrained model weights are required.

To regenerate the documentation images from the saved notebook outputs:

```bash
python extract_assets.py
```

## Limitations

- Evaluation is limited to simulated photographs of printed chess diagrams.
- Board localization assumes a visible, high-contrast outer boundary and a roughly upright orientation.
- Classification performance is sensitive to geometric distortion, crop alignment and image resampling.
- Only the piece-placement field of FEN is reconstructed. Move counters, castling rights and the side to move cannot be inferred from the board image alone.

## Potential Improvements

- More robust corner estimation under severe perspective distortion.
- Training augmentation incorporating blur, translation and neighbouring-square interference.
- Evaluation across a wider range of board positions, piece styles and real photographs.

## Technologies

Python Â· NumPy Â· SciPy Â· PyTorch Â· Pillow Â· Matplotlib Â· Jupyter

## Author

Swastika Dash

Indian Institute of Technology Kharagpur

A technical learning project exploring classical computer vision, geometric image transformations and neural network-based visual recognition.
