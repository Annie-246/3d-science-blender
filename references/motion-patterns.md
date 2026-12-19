# Motion Patterns & PBR Studio Recipes

## 1. Bốn mẫu chuyển động chuẩn (chọn 1–2 mẫu kết hợp cho mỗi video)

### A. Exploded View (Tách lớp bung ra)
- **Hợp với:** Hộp sọ + não, cột sống, khớp (gối/vai/háng), răng, động cơ, thiết bị nhiều chi tiết.
- **Cách làm:** Tính vector hướng tâm `dir = normalize(part_center - group_center)` cho từng mảnh vỏ ngoài; keyframe dịch chuyển theo `dir * distance` với `smoothstep` (giây 3–6), sau đó đẩy tiếp ra ngoài frustum camera (giây 6–9).
- **Mẹo tránh lỗi:** Loại bỏ các mảnh có hướng đẩy thẳng về phía camera (tránh bay chắn ống kính) bằng cách kẹp thành phần hướng về camera.

### B. Cutaway / X-Ray Fade (Trong suốt / Ẩn lớp ngoài)
- **Hợp với:** Tim (lộ van tim/buồng tim), phổi (lộ phế quản), gan, thận, mạch máu bên trong cơ.
- **Cách làm:** Pha `Principled BSDF` với `Transparent BSDF` qua `Mix Shader`, keyframe `Fac` từ `0.0 → 0.85 → 1.0` (nhớ tăng `scene.cycles.transparent_max_bounces >= 8` để không bị mảng đen).

### C. Isolate & Orbit (Cô lập & xoay cận cảnh)
- **Hợp với:** Đoạn kết (12–17s) giới thiệu tên và chức năng cấu trúc trọng tâm.
- **Cách làm:** Ẩn toàn bộ cấu trúc phụ, đưa camera về vị trí trung tâm sao cho vật thể nằm ở **nửa trên khung hình** (`y = 20%..58%` đối với 9:16), dành trọn **nửa dưới** (`y = 62%..92%`) sạch đen cho tiêu đề + 2–3 dòng giải thích + dòng bản quyền.

### D. Fly-through / Tracking Path (Bay dọc đường dẫn)
- **Hợp với:** Dây thần kinh, hệ mạch máu, ống tiêu hóa, thoát vị đĩa đệm chèn rễ thần kinh.
- **Cách làm:** Đặt camera và Empty target di chuyển dọc theo spline/đoạn thẳng mượt, kết hợp phát sáng nhẹ (`Emission` strength 0.3–1.0) trên vùng tổn thương hoặc đường dẫn xung thần kinh.

---

## 2. Công thức vật liệu PBR y khoa (nền đen studio)

| Cấu trúc | Base Color (sRGB) | Roughness | Subsurface | Ghi chú |
| :--- | :--- | :---: | :---: | :--- |
| **Xương (Ivory bone)** | `#DFD5C2` | `0.42` | `0.08` | Thêm noise bump cực nhẹ (`scale=60`, `strength=0.04`) để giống bề mặt xương thật |
| **Mô não / Tiểu não** | `#D89A94` | `0.38` | `0.15` | Dùng AO hoặc crevice darken rãnh não (`#9A5652`) để nổi rõ các nếp nhăn/folia |
| **Cơ / Tim** | `#A83B3B` | `0.40` | `0.12` | Có thể thêm sọc thớ cơ tinh tế |
| **Dây thần kinh (Golden)** | `#E2B242` | `0.28` | `0.05` | Thêm `Emission` rất nhẹ (`0.12–0.25`) để sợi mảnh nổi bật trên nền đen |
| **Động mạch / Tĩnh mạch** | `#B8292F` / `#2E5A88` | `0.32` | `0.08` | Glossy vừa phải để bắt rim light |
| **Sụn / Đĩa đệm** | `#B8C8D4` | `0.30` | `0.20` | Hơi trong mờ xanh xám |
| **Điểm nhấn tổn thương** | `#FF4D3D` | `0.30` | `0.10` | `Emission` 0.6–1.5 (nhấp nháy nhẹ nếu cần) |

---

## 3. Hệ đèn Studio 3 điểm (tỉ lệ theo kích thước vật thể `R`)

- **Key Light (Area):** vị trí `(1.8R, -2.2R, 1.8R)`, màu trắng ấm `#FFF4E8`, size `1.5R`, năng lượng đủ làm nổi khối nhưng không cháy highlight.
- **Rim Light (Area):** vị trí `(-1.6R, 2.0R, 1.5R)`, màu trắng lạnh `#DCEBFF`, size `1.2R`, công suất ~70% Key → tạo viền sáng tách vật thể khỏi nền đen tuyền.
- **Fill Light (Area):** vị trí `(-2.0R, -1.5R, -0.5R)`, màu trung tính `#EEF2F8`, size `2.5R`, công suất ~20–25% Key → giữ chi tiết vùng tối.
- **World Background:** `#000000`, Strength `0.0` (tuyền đen, không xám đục).
- **Color Management:** `AgX` (Blender 4.x) hoặc `Filmic` (Blender 2.93/3.x), Look `Medium High Contrast`.
