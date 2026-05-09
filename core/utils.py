import os
import time
from PIL import Image, ImageDraw, ImageFont
from django.conf import settings

def generate_certificate(student_name, event_title):
    # 1. Path Setup
    template_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'cert_template.jpg')
    font_path = os.path.join(settings.BASE_DIR, 'static', 'fonts', 'PlusJakartaSans-Bold.ttf')
    
    if not os.path.exists(font_path):
        font_path = "arial.ttf"

    output_dir = os.path.join(settings.MEDIA_ROOT, 'certificates')
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 2. Open Template
    img = Image.open(template_path)
    draw = ImageDraw.Draw(img)
    W, H = img.size

    # 3. Define Colors & Font Sizes
    # Using the exact Navy Blue from your template logo
    text_color = (15, 23, 42) 
    
    # Larger sizes for high-resolution impact
    name_font = ImageFont.truetype(font_path, 120) 
    event_font = ImageFont.truetype(font_path, 80)

    # 4. Draw Student Name
    # Calibrated Y=480: This should put ATUL right on the first line
    name_text = student_name.upper()
    bbox = draw.textbbox((0, 0), name_text, font=name_font)
    w = bbox[2] - bbox[0]
    draw.text(((W - w) / 2, 480), name_text, font=name_font, fill=text_color)

    # 5. Draw Event Name
    # Calibrated Y=630: This should put CRICKET right on the second line
    event_text = event_title.upper()
    bbox_e = draw.textbbox((0, 0), event_text, font=event_font)
    w_e = bbox_e[2] - bbox_e[0]
    draw.text(((W - w_e) / 2, 630), event_text, font=event_font, fill=text_color)

    # 6. Save
    filename = f"cert_{int(time.time())}.jpg"
    final_path = os.path.join(output_dir, filename)
    img.save(final_path, "JPEG", quality=100) # Max quality
    
    return os.path.join(settings.MEDIA_URL, 'certificates', filename)