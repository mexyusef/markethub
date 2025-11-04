"""
Image processing utilities
"""
import os
import hashlib
from io import BytesIO
from typing import Tuple, Optional, Dict, Any
from PIL import Image, ImageOps, ImageFilter
from PIL.ExifTags import ORIENTATION
import pillow_heif

# Register HEIF opener
pillow_heif.register_heif_opener()


class ImageProcessor:
    """
    Advanced image processing class
    """
    
    def __init__(self):
        self.supported_formats = ['JPEG', 'PNG', 'WEBP', 'HEIF', 'HEIC', 'BMP', 'TIFF']
        self.output_format = 'WEBP'
        self.quality = 85
        self.progressive = True
        
    def process_image(self, image_data: bytes, sizes: Dict[str, Tuple[int, int]], 
                     options: Optional[Dict[str, Any]] = None) -> Dict[str, bytes]:
        """
        Process image with multiple sizes and optimizations
        """
        options = options or {}
        
        # Open and validate image
        image = self._open_and_validate_image(image_data)
        
        # Apply preprocessing
        image = self._preprocess_image(image, options)
        
        # Generate different sizes
        processed_images = {}
        for size_name, (width, height) in sizes.items():
            processed_image = self._resize_image(image, width, height, options)
            
            # Apply post-processing
            processed_image = self._postprocess_image(processed_image, options)
            
            # Convert to bytes
            image_bytes = self._image_to_bytes(processed_image, options)
            processed_images[size_name] = image_bytes
            
        return processed_images
    
    def _open_and_validate_image(self, image_data: bytes) -> Image.Image:
        """
        Open and validate image data
        """
        try:
            image = Image.open(BytesIO(image_data))
            
            # Validate format
            if image.format not in self.supported_formats:
                raise ValueError(f"Unsupported format: {image.format}")
            
            # Validate size
            if image.width > 10000 or image.height > 10000:
                raise ValueError("Image too large")
            
            if image.width < 50 or image.height < 50:
                raise ValueError("Image too small")
            
            return image
            
        except Exception as e:
            raise ValueError(f"Invalid image: {str(e)}")
    
    def _preprocess_image(self, image: Image.Image, options: Dict[str, Any]) -> Image.Image:
        """
        Apply preprocessing to image
        """
        # Fix orientation
        image = self._fix_orientation(image)
        
        # Convert color mode
        image = self._convert_color_mode(image)
        
        # Apply auto-enhancement if requested
        if options.get('auto_enhance', False):
            image = self._auto_enhance(image)
        
        return image
    
    def _fix_orientation(self, image: Image.Image) -> Image.Image:
        """
        Fix image orientation based on EXIF data
        """
        try:
            exif = image._getexif()
            if exif is not None:
                orientation = exif.get(ORIENTATION)
                if orientation == 3:
                    image = image.rotate(180, expand=True)
                elif orientation == 6:
                    image = image.rotate(270, expand=True)
                elif orientation == 8:
                    image = image.rotate(90, expand=True)
        except (AttributeError, KeyError, TypeError):
            pass
        
        return image
    
    def _convert_color_mode(self, image: Image.Image) -> Image.Image:
        """
        Convert image to RGB mode
        """
        if image.mode in ('RGBA', 'LA', 'P'):
            # Create white background for transparency
            background = Image.new('RGB', image.size, (255, 255, 255))
            if image.mode == 'P':
                image = image.convert('RGBA')
            if image.mode in ('RGBA', 'LA'):
                background.paste(image, mask=image.split()[-1])
            else:
                background.paste(image)
            image = background
        elif image.mode != 'RGB':
            image = image.convert('RGB')
        
        return image
    
    def _auto_enhance(self, image: Image.Image) -> Image.Image:
        """
        Apply automatic image enhancement
        """
        # Auto contrast
        image = ImageOps.autocontrast(image, cutoff=1)
        
        # Slight sharpening
        image = image.filter(ImageFilter.UnsharpMask(radius=0.5, percent=50, threshold=3))
        
        return image
    
    def _resize_image(self, image: Image.Image, max_width: int, max_height: int, 
                     options: Dict[str, Any]) -> Image.Image:
        """
        Resize image maintaining aspect ratio
        """
        # Calculate aspect ratio
        aspect_ratio = image.width / image.height
        
        # Determine resize method
        resize_method = options.get('resize_method', 'fit')
        
        if resize_method == 'fit':
            # Fit within dimensions maintaining aspect ratio
            if aspect_ratio > max_width / max_height:
                new_width = max_width
                new_height = int(max_width / aspect_ratio)
            else:
                new_height = max_height
                new_width = int(max_height * aspect_ratio)
            
            resized_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
        elif resize_method == 'fill':
            # Fill dimensions, cropping if necessary
            resized_image = ImageOps.fit(image, (max_width, max_height), Image.Resampling.LANCZOS)
            
        elif resize_method == 'stretch':
            # Stretch to exact dimensions
            resized_image = image.resize((max_width, max_height), Image.Resampling.LANCZOS)
            
        else:
            raise ValueError(f"Unknown resize method: {resize_method}")
        
        return resized_image
    
    def _postprocess_image(self, image: Image.Image, options: Dict[str, Any]) -> Image.Image:
        """
        Apply post-processing to image
        """
        # Apply watermark if requested
        if options.get('watermark'):
            image = self._apply_watermark(image, options['watermark'])
        
        # Apply filters if requested
        filters = options.get('filters', [])
        for filter_name in filters:
            image = self._apply_filter(image, filter_name)
        
        return image
    
    def _apply_watermark(self, image: Image.Image, watermark_options: Dict[str, Any]) -> Image.Image:
        """
        Apply watermark to image
        """
        # This is a placeholder for watermark functionality
        # In a real implementation, you would load a watermark image and composite it
        return image
    
    def _apply_filter(self, image: Image.Image, filter_name: str) -> Image.Image:
        """
        Apply filter to image
        """
        filters_map = {
            'blur': ImageFilter.BLUR,
            'sharpen': ImageFilter.SHARPEN,
            'smooth': ImageFilter.SMOOTH,
            'edge_enhance': ImageFilter.EDGE_ENHANCE,
        }
        
        if filter_name in filters_map:
            image = image.filter(filters_map[filter_name])
        
        return image
    
    def _image_to_bytes(self, image: Image.Image, options: Dict[str, Any]) -> bytes:
        """
        Convert image to bytes
        """
        output = BytesIO()
        
        # Get format and quality settings
        output_format = options.get('format', self.output_format)
        quality = options.get('quality', self.quality)
        progressive = options.get('progressive', self.progressive)
        
        # Save image
        save_kwargs = {
            'format': output_format,
            'quality': quality,
            'optimize': True,
        }
        
        if output_format == 'JPEG':
            save_kwargs['progressive'] = progressive
        
        image.save(output, **save_kwargs)
        
        return output.getvalue()
    
    def get_image_info(self, image_data: bytes) -> Dict[str, Any]:
        """
        Get image information
        """
        image = Image.open(BytesIO(image_data))
        
        return {
            'format': image.format,
            'mode': image.mode,
            'size': image.size,
            'width': image.width,
            'height': image.height,
            'has_transparency': image.mode in ('RGBA', 'LA', 'P'),
        }
    
    def calculate_image_hash(self, image_data: bytes) -> str:
        """
        Calculate hash of image data for duplicate detection
        """
        return hashlib.md5(image_data).hexdigest()


# Global processor instance
image_processor = ImageProcessor()
