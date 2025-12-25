import re

def parse_script_segments(text, default_break=0.5):
    text = text.strip()
    if not text: return []

    # Regex bắt tất cả các thẻ [break...]
    # Group 1: Bắt toàn bộ thẻ để dùng làm delimiter cho re.split
    pattern = r'(\[break(?:=[\d\.,]+)?\])'
    
    # Cắt chuỗi dựa trên pattern (giữ lại cả delimiter)
    raw_parts = re.split(pattern, text, flags=re.IGNORECASE)
    
    segments = []
    
    for part in raw_parts:
        part = part.strip()
        if not part: continue # Bỏ qua chuỗi rỗng do split

        # Kiểm tra xem có phải là thẻ break không
        lower_part = part.lower()
        if lower_part.startswith("[break"):
            duration = default_break # Mặc định
            
            # Thử parse giá trị cụ thể: [break=...]
            value_match = re.search(r'=([\d\.,]+)', lower_part)
            if value_match:
                try:
                    # Thay dấu phẩy thành chấm để ép kiểu float
                    val_str = value_match.group(1).replace(',', '.')
                    duration = float(val_str)
                except ValueError:
                    print(f"⚠️ Lỗi parse time break: {part}")
            
            segments.append({"type": "break", "duration": duration})
        else:
            # Là văn bản thường
            segments.append({"type": "text", "content": part})
            
    return segments