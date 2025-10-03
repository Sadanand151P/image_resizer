"""Image Resizer CLI using Pillow

Features:
- Resize a single image or all images in a folder
- Preserve aspect ratio (fit within width/height) or force exact dimensions
- Output directory, output format, and quality options
- Safe filename handling and informative logs

Usage examples (see README.md for more):
  python new.py --input 1.jpeg.jpg --width 800 --height 600 --out resized/
  python new.py --input-dir . --width 300 --keep-aspect --out resized/ --format PNG

"""

from PIL import Image
import argparse
from pathlib import Path
import sys


SUPPORTED_EXT = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'}


def parse_args():
	p = argparse.ArgumentParser(description="Resize images using Pillow.")
	group = p.add_mutually_exclusive_group(required=True)
	group.add_argument('--input', '-i', type=str, help='Path to input image file')
	group.add_argument('--input-dir', '-I', type=str, help='Path to input directory (processes all supported images)')

	p.add_argument('--width', '-W', type=int, help='Target width (pixels)', required=True)
	p.add_argument('--height', '-H', type=int, help='Target height (pixels)', required=True)
	p.add_argument('--keep-aspect', '-k', action='store_true', help='Keep aspect ratio and fit inside width/height')
	p.add_argument('--out', '-o', type=str, default='resized', help='Output directory')
	p.add_argument('--format', '-f', type=str, choices=['JPEG', 'PNG', 'WEBP', 'BMP', 'GIF', 'TIFF'], help='Output image format (default: keep original)', default=None)
	p.add_argument('--quality', '-q', type=int, default=85, help='Quality for JPEG/WebP (1-100)')
	p.add_argument('--overwrite', action='store_true', help='Overwrite existing files in output folder')
	return p.parse_args()


def ensure_out_dir(path: Path):
	path.mkdir(parents=True, exist_ok=True)


def is_image_file(path: Path):
	return path.is_file() and path.suffix.lower() in SUPPORTED_EXT


def compute_target_size(orig_size, target_w, target_h, keep_aspect):
	ow, oh = orig_size
	if not keep_aspect:
		return (target_w, target_h)

	# Fit inside target_w x target_h preserving aspect ratio
	ratio = min(target_w / ow, target_h / oh)
	nw = max(1, int(ow * ratio))
	nh = max(1, int(oh * ratio))
	return (nw, nh)


def resize_image(in_path: Path, out_path: Path, width: int, height: int, keep_aspect: bool, out_format: str | None, quality: int, overwrite: bool):
	if out_path.exists() and not overwrite:
		print(f"Skipping (exists): {out_path}")
		return False

	try:
		with Image.open(in_path) as img:
			orig_mode = img.mode
			target_size = compute_target_size(img.size, width, height, keep_aspect)

			# Use high-quality resampling
			resized = img.resize(target_size, Image.LANCZOS)

			save_kwargs = {}
			fmt = out_format or (img.format if img.format else None)
			if fmt:
				fmt = fmt.upper()

			if fmt == 'JPEG':
				# JPEG must be RGB
				if resized.mode in ('RGBA', 'LA'):
					resized = resized.convert('RGB')
				save_kwargs['quality'] = max(1, min(100, quality))
				save_kwargs['optimize'] = True
			elif fmt == 'WEBP':
				save_kwargs['quality'] = max(1, min(100, quality))

			# Ensure parent exists
			out_path.parent.mkdir(parents=True, exist_ok=True)

			# Determine extension from format if not provided
			if out_path.suffix == '':
				if fmt:
					out_path = out_path.with_suffix('.' + fmt.lower())

			resized.save(out_path, format=fmt, **save_kwargs)
			print(f"Saved: {out_path} ({img.size} -> {target_size})")
			return True
	except Exception as e:
		print(f"Error processing {in_path}: {e}")
		return False


def main():
	args = parse_args()
	out_dir = Path(args.out)
	ensure_out_dir(out_dir)

	tasks = []
	if args.input:
		in_path = Path(args.input)
		if not is_image_file(in_path):
			print(f"Input is not a supported image: {in_path}")
			sys.exit(2)

		out_name = in_path.stem + ('.' + (args.format.lower() if args.format else in_path.suffix.lstrip('.')))
		out_path = out_dir / out_name
		tasks.append((in_path, out_path))
	else:
		in_dir = Path(args.input_dir)
		if not in_dir.is_dir():
			print(f"Input directory does not exist: {in_dir}")
			sys.exit(2)

		for p in sorted(in_dir.iterdir()):
			if is_image_file(p):
				out_name = p.stem + ('.' + (args.format.lower() if args.format else p.suffix.lstrip('.')))
				out_path = out_dir / out_name
				tasks.append((p, out_path))

	if not tasks:
		print("No images found to process.")
		sys.exit(0)

	successes = 0
	for inp, outp in tasks:
		if resize_image(inp, outp, args.width, args.height, args.keep_aspect, args.format, args.quality, args.overwrite):
			successes += 1

	print(f"Done. {successes}/{len(tasks)} images resized.")


if __name__ == '__main__':
	main()
