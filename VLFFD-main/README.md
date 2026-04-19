# Visual-Linguistic Face Forgery Detection (VLFFD)

This repository contains the code implementation used in the paper "Towards General Visual-Linguistic Face Forgery Detection". VLFFD is a face forgery detection framework that combines visual and linguistic modalities, utilizing the Face Forgery Text Generator (FFTG) to produce high-quality text annotations for improved generalization and interpretability.
![avatar](./image.png)
## Project Structure

```
VLFFD/
├── data/
│   ├── FFTG_Deepfakes.json     # FFTG annotations for Deepfakes dataset
│   ├── FFTG_Face2Face.json     # FFTG annotations for Face2Face dataset
│   ├── FFTG_FaceSwap.json      # FFTG annotations for FaceSwap dataset
│   ├── FFTG_NeuralTextures.json# FFTG annotations for NeuralTextures dataset
├── fftg_apt.py                 # Main script for FFTG text generation
├── raw_annotation.py           # Script for raw annotation generation
```

## Main Components

### FFTG Pipeline (Face Forgery Text Generator)

FFTG is a novel annotation pipeline consisting of two main parts:

1. **Raw Annotation Generation (RAG)**
   - Generates forgery masks by comparing real and forged images
   - Assesses the forgery degree of each facial component (eyes, nose, mouth, whole face)
   - Uses handcrafted features to estimate forgery types
   - Combines these elements into a raw annotation

2. **Annotation Refinement**
   - Further refines annotations using multimodal large language models (e.g., GPT-4o)
   - Employs four types of prompting strategies: visual prompts, guide prompts, task description prompts, and pre-defined prompts

### Data Processing Tools

- **raw_annotation.py**: Implements the processing pipeline for generating raw text annotations.
- **fftg_apt.py**: Handles the FFTG pipeline and stores results in JSON format.

## How to Use

### Install Dependencies

```bash
pip install opencv-python numpy dlib scikit-image tqdm
```

### Generate Raw Annotations

```bash
python raw_annotation.py
```

### Generate Refined Annotations with FFTG

```bash
python fftg_gpt.py
```

## Dataset Format

The JSON data is stored in the `data/` directory, with each file corresponding to a forgery method (Deepfakes, Face2Face, etc.). Each JSON entry has the following format:

```json
{
  "/path/to/image.jpg": {
    "fake_path": "/path/to/fake/image.jpg",
    "real_path": "/path/to/real/image.jpg",
    "description": "This image appears to be manipulated. The eyes region shows...",
    "gpt_result": "..."
  }
}
```

## Citation

If you use VLFFD in your research, please cite our paper:

```
@inproceedings{vlffd2025,
  title={Towards General Visual-Linguistic Face Forgery Detection},
  author={},
  booktitle={CVPR},
  year={2025}
}
```
