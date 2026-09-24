#!/usr/bin/env python3
"""
Image Background Removal Script
Removes background from images by sampling corner colors and making matching pixels transparent.

Usage:
    python scirpt0.py <input_image_path> [--output <output_path>] [--tolerance <tolerance>]

Arguments:
    input_image_path: Path to input image (jpg, png, or other supported formats)
    --output: Optional output path (default: input_name_transparent.png)
    --tolerance: Color matching tolerance (0-255, default: 10)
"""

import argparse
import sys
from pathlib import Path
from PIL import Image
import numpy as np


def sample_corner_colors(image, corner_size=5):
    """
    Sample colors from the four corners of the image.
    
    Args:
        image: PIL Image object
        corner_size: Size of the corner region to sample (in pixels)
    
    Returns:
        List of RGB tuples from the four corners
    """
    width, height = image.size
    corners = []
    
    # Convert to RGB if necessary
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # Sample top-left corner
    top_left = image.crop((0, 0, corner_size, corner_size))
    corners.append(np.array(top_left).mean(axis=(0, 1)).astype(int))
    
    # Sample top-right corner
    top_right = image.crop((width - corner_size, 0, width, corner_size))
    corners.append(np.array(top_right).mean(axis=(0, 1)).astype(int))
    
    # Sample bottom-left corner
    bottom_left = image.crop((0, height - corner_size, corner_size, height))
    corners.append(np.array(bottom_left).mean(axis=(0, 1)).astype(int))
    
    # Sample bottom-right corner
    bottom_right = image.crop((width - corner_size, height - corner_size, width, height))
    corners.append(np.array(bottom_right).mean(axis=(0, 1)).astype(int))
    
    return corners


def determine_background_color(corner_colors):
    """
    Determine the background color from corner samples.
    Uses the average of all corner colors.
    
    Args:
        corner_colors: List of RGB tuples from corners
    
    Returns:
        RGB tuple representing the background color
    """
    # Calculate average color from all corners
    avg_color = np.array(corner_colors).mean(axis=0).astype(int)
    return tuple(avg_color)


def make_background_transparent(image, bg_color, tolerance=10):
    """
    Make pixels matching the background color transparent.
    
    Args:
        image: PIL Image object (will be converted to RGBA)
        bg_color: RGB tuple of background color
        tolerance: Color matching tolerance (0-255)
    
    Returns:
        PIL Image with transparent background (RGBA mode)
    """
    # Convert to RGBA if not already
    if image.mode != 'RGBA':
        image = image.convert('RGBA')
    
    # Convert to numpy array for efficient processing
    img_array = np.array(image)
    
    # Create mask for background pixels
    # Check if pixel color is within tolerance of background color
    bg_mask = np.all(np.abs(img_array[:, :, :3] - bg_color) <= tolerance, axis=2)
    
    # Set alpha channel: 0 for background pixels, 255 for others
    img_array[:, :, 3] = np.where(bg_mask, 0, 255)
    
    # Convert back to PIL Image
    result = Image.fromarray(img_array, 'RGBA')
    
    return result


def process_image(input_path, output_path=None, tolerance=10):
    """
    Process an image to remove background.
    
    Args:
        input_path: Path to input image
        output_path: Optional output path (default: input_name_transparent.png)
        tolerance: Color matching tolerance (0-255)
    
    Returns:
        Path to output image
    """
    input_path = Path(input_path)
    
    if not input_path.exists():
        raise FileNotFoundError(f"Input image not found: {input_path}")
    
    # Check if it's a vector format (SVG)
    if input_path.suffix.lower() == '.svg':
        print("Warning: SVG files are not directly supported. Please convert to PNG/JPG first.")
        print("You can use tools like Inkscape or online converters.")
        return None
    
    # Load image
    try:
        image = Image.open(input_path)
        print(f"✓ Loaded image: {input_path}")
        print(f"  Size: {image.size[0]}x{image.size[1]}, Mode: {image.mode}")
    except Exception as e:
        raise ValueError(f"Failed to load image: {e}")
    
    # Sample corner colors
    print("  Sampling corner colors...")
    corner_colors = sample_corner_colors(image)
    print(f"  Corner colors sampled:")
    for i, color in enumerate(corner_colors, 1):
        print(f"    Corner {i}: RGB{color}")
    
    # Determine background color
    bg_color = determine_background_color(corner_colors)
    print(f"  Background color (average): RGB{bg_color}")
    
    # Make background transparent
    print(f"  Removing background (tolerance: {tolerance})...")
    transparent_image = make_background_transparent(image, bg_color, tolerance)
    
    # Determine output path
    if output_path is None:
        output_path = input_path.parent / f"{input_path.stem}_transparent.png"
    else:
        output_path = Path(output_path)
    
    # Save result
    transparent_image.save(output_path, 'PNG')
    print(f"✓ Saved transparent image: {output_path}")
    
    return output_path


def main():
    parser = argparse.ArgumentParser(
        description='Remove background from images by sampling corner colors',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python scirpt0.py image.jpg
  python scirpt0.py image.png --output result.png
  python scirpt0.py image.jpg --tolerance 15
        """
    )
    
    parser.add_argument(
        'input_image',
        type=str,
        help='Path to input image (jpg, png, etc.)'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default=None,
        help='Output path (default: input_name_transparent.png)'
    )
    
    parser.add_argument(
        '--tolerance', '-t',
        type=int,
        default=10,
        help='Color matching tolerance (0-255, default: 10)'
    )
    
    args = parser.parse_args()
    
    try:
        output_path = process_image(
            args.input_image,
            args.output,
            args.tolerance
        )
        
        if output_path:
            print(f"\n✓ Success! Output saved to: {output_path}")
            return 0
        else:
            return 1
            
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())

