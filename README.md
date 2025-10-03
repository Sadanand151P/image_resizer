# Image Resizer (Pillow)

This is a small Python CLI utility that resizes images using Pillow.

Files:
- `new.py` - the main CLI script
- `resizer.py` - an older sample script (kept for reference)
- `requirements.txt` - Python dependencies

Features
- Resize a single image or all images in a directory
- Preserve aspect ratio (fit inside target width/height) or force exact dimensions
- Choose output format and quality
- Overwrite existing files option

Install

1. Create and activate a virtual environment (recommended):

```pwsh
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```pwsh
pip install -r requirements.txt
```

Usage examples

- Resize a single image to 800x600 (may change aspect ratio):

```pwsh
python new.py -i 1.jpeg.jpg -W 800 -H 600 -o resized
```

- Resize all supported images in the current directory, keeping aspect ratio, output PNGs:

```pwsh
python new.py -I . -W 300 -H 300 -k -f PNG -o resized
```

- Resize and overwrite existing files with high quality:

```pwsh
python new.py -I input_folder -W 1920 -H 1080 -k -q 95 -o resized -f JPEG --overwrite
```

Notes & Troubleshooting
- Supported extensions: .jpg, .jpeg, .png, .bmp, .gif, .tiff, .webp
- If you get errors opening images, ensure the files are valid images and you have read permissions.
- For PNGs with transparency saved as JPEG, transparency will be lost because JPEG doesn't support alpha.

License: MIT
