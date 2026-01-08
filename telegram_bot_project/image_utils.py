from PIL import Image, ImageDraw, ImageFont
import io

def add_watermark(image_bytes, text="Created by Bozorchi AI"):
    """
    Adds a watermark to the bottom-right corner of the image.
    """
    try:
        # Load image from bytes
        original_image = Image.open(io.BytesIO(image_bytes))
        
        # Convert to RGBA for transparency handling if needed
        image = original_image.convert("RGBA")
        width, height = image.size
        
        # Drawing context
        draw = ImageDraw.Draw(image)
        
        # Font setup (using default if custom not available)
        # We'll try to calculate a reasonable size based on image width
        font_size = int(width / 30)
        if font_size < 15: font_size = 15
        
        try:
            # Try to load a standard font if available (e.g., arial on Windows)
            font = ImageFont.truetype("arial.ttf", font_size)
        except IOError:
            font = ImageFont.load_default()
            
        # Text size
        if hasattr(font, 'getbbox'):
            bbox = font.getbbox(text)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
        else:
             # Fallback for older Pillow versions
            text_width, text_height = draw.textsize(text, font)

        # Position: Bottom right with some padding
        x = width - text_width - 20
        y = height - text_height - 20
        
        # Draw semi-transparent background for text
        # draw.rectangle((x - 5, y - 5, x + text_width + 5, y + text_height + 5), fill=(0, 0, 0, 100))
        
        # Draw text (White with shadow for visibility)
        shadow_color = (0, 0, 0, 200)
        draw.text((x+2, y+2), text, font=font, fill=shadow_color)
        draw.text((x, y), text, font=font, fill=(255, 255, 255, 220))
        
        # Convert back to RGB to save as JPEG
        rgb_image = image.convert("RGB")
        
        # Save to bytes
        output = io.BytesIO()
        rgb_image.save(output, format="JPEG", quality=85)
        output.seek(0)
        
        return output.getvalue()
        
    except Exception as e:
        print(f"Watermark Error: {e}")
        return image_bytes # Return original if checking fails
