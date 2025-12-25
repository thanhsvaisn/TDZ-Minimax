import re

def smart_split_text(text: str, limit: int = 10000) -> list:
    
    if not text:
        return []
        
    text = text.strip()
    
    # Nếu văn bản ngắn hơn giới hạn thì trả về luôn, khỏi tính toán
    if len(text) <= limit:
        return [text]
    
    chunks = []
    
    # Các nhóm ký tự để ưu tiên cắt (Theo thứ tự giảm dần độ ưu tiên)
    # Nhóm 1: Kết thúc câu (Tuyệt vời nhất)
    priority_1 = ['.', '!', '?', '”', '"', '\n']
    # Nhóm 2: Ngắt mệnh đề (Tạm chấp nhận)
    priority_2 = [';', ',', ':', ')']
    # Nhóm 3: Khoảng trắng (Bắt buộc phải cắt ở đây nếu không tìm thấy dấu câu)
    priority_3 = [' ']

    while len(text) > limit:
        # Lấy vùng an toàn để soi (từ đầu đến limit)
        zone = text[:limit]
        
        cut_index = -1
        
        # --- CHIẾN THUẬT 1: Tìm dấu kết câu ---
        for char in priority_1:
            # rfind: Tìm vị trí xuất hiện cuối cùng của ký tự
            idx = zone.rfind(char)
            # Logic: Tìm cái nào xuất hiện xa nhất (gần limit nhất)
            if idx > cut_index:
                cut_index = idx

        # --- CHIẾN THUẬT 2: Nếu không có dấu kết câu, tìm dấu phẩy/chấm phẩy ---
        if cut_index == -1:
            for char in priority_2:
                idx = zone.rfind(char)
                if idx > cut_index:
                    cut_index = idx
        
        # --- CHIẾN THUẬT 3: Cắt tại khoảng trắng ---
        if cut_index == -1:
            for char in priority_3:
                idx = zone.rfind(char)
                if idx > cut_index:
                    cut_index = idx

        # --- XỬ LÝ CẮT ---
        if cut_index != -1:
            # Cắt bao gồm cả ký tự dấu câu (+1)
            # Ví dụ: "Alo." -> Cắt tại sau dấu chấm
            split_point = cut_index + 1
            
            # Cẩn thận: Nếu dấu câu nằm sát giới hạn, check xem phía sau có phải là dấu " hoặc ) không
            # (Tránh trường hợp cắt: "Câu nói." ) -> Cắt thành "Câu nói." và dấu ) bị rớt sang đoạn sau
            if split_point < len(zone) and zone[split_point] in ['"', '”', ')']:
                split_point += 1
                
        else:
            # CHIẾN THUẬT 4 (ĐƯỜNG CÙNG): Cắt cứng tại limit
            # Trường hợp này xảy ra khi gặp 1 từ dài ngoằng không có khoảng cách (VD: Mã Hex, Base64...)
            split_point = limit

        # Thêm đoạn vừa cắt vào danh sách
        chunk = text[:split_point].strip()
        if chunk:
            chunks.append(chunk)
        
        # Cập nhật lại text gốc (Bỏ đoạn vừa cắt đi)
        text = text[split_point:].strip()

    # Đừng quên thêm đoạn thừa còn lại cuối cùng
    if text:
        chunks.append(text)

    return chunks
