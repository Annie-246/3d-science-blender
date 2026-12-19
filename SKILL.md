---
name: 3d-science-blender
description: >-
  Dựng video hoạt hình 3D khoa học & giải phẫu y khoa chuẩn xác bằng Blender + Python (Cycles GPU)
  từ mô tả ngắn, ý tưởng thô hoặc kịch bản chi tiết. Tự brainstorm shotlist theo mốc giây (khi đầu vào đơn giản),
  dùng mesh 3D thật (ưu tiên Z-Anatomy cho giải phẫu người, mở rộng tìm model 3D CC0/CC-BY từ NIH 3D, Sketchfab, NASA 3D
  cho chủ đề khoa học/kỹ thuật), tự soi ảnh preview bằng thị giác để sửa lỗi trước khi render GPU, ghép nhãn tracking
  (tiếng Việt/Anh) và dòng bản quyền, xuất MP4 hoàn chỉnh. Dùng khi người dùng nói "làm video 3D giải phẫu",
  "video 3D khoa học", "mô phỏng 3D bằng Blender", hoặc gọi /3d-science-blender.
---

# 3D Science & Medical Animation (Blender + Python)

Tạo video 3D khoa học/y khoa chuẩn xác bằng **Blender chạy không giao diện (`blender -b`) + Python (`bpy`) + Cycles GPU + Pillow + FFmpeg**. Không dùng AI diffusion vẽ pixel nên cấu trúc giải phẫu, chuyển động camera và chữ luôn chính xác tuyệt đối.

---

## Khi nào dừng hỏi người dùng? (Chế độ 1 nhịp duyệt)

1. **Đầu vào là mô tả ngắn / ý tưởng thô** (vd: *"làm video 3D giải thích van tim 2 lá"*, *"thoát vị đĩa đệm gây đau chân thế nào?"*):
   - Tự kiểm tra nhanh tài nguyên 3D (Bước 1) → Brainstorm **Shotlist chi tiết theo mốc giây** (Bước 2).
   - **DỪNG 1 NHỊP** gửi bảng Shotlist ngắn gọn cho người dùng duyệt (kèm: độ dài, tỉ lệ khung hình, ngôn ngữ nhãn, kiểu chuyển động).
   - Sau khi người dùng duyệt (hoặc ngay từ đầu đã nói *"chạy luôn"* / đưa sẵn kịch bản chi tiết theo mốc giây) → **chạy tự động 1 mạch** từ dựng cảnh, soi preview, sửa lỗi, render GPU đến xuất MP4 cuối cùng.
2. **Đầu vào đã có kịch bản / prompt chi tiết theo mốc giây:**
   - Bỏ qua bước dừng duyệt, kiểm tra tài nguyên 3D rồi vào dựng thẳng.

---

## Tài nguyên cục bộ & Môi trường (Kiểm tra trước, tránh tải lại)

Trước khi tải bất cứ thứ gì, kiểm tra theo thứ tự:

1. **Blender binary:**
   - Biến môi trường `BLENDER`, lệnh `blender` trên `PATH`, hoặc `C:\Program Files\Blender Foundation\Blender *\blender.exe` (Windows) / `/Applications/Blender.app/Contents/MacOS/Blender` (macOS).
   - **Lưu ý GPU cực quan trọng:**
     - Nếu máy có NVIDIA RTX/GTX, AMD RDNA, Intel Arc: ưu tiên Blender 3.6–4.x với `OPTIX` / `CUDA` / `HIP` / `ONEAPI`.
     - Nếu máy chỉ có GPU OpenCL đời cũ (Blender 3.0+ đã bỏ OpenCL): dùng **Blender 2.93 LTS** với `compute_device_type = 'OPENCL'` và `debug_opencl_mem_limit = 1500` — render Cycles GPU nhanh hơn CPU 5–10 lần.
     - Script `scripts/render_cycles.py` đi kèm skill đã tự động dò theo thứ tự `OPTIX → CUDA → HIP → ONEAPI → OPENCL → CPU + OIDN`.
2. **Kho giải phẫu người Z-Anatomy (CC BY-SA 4.0 / BodyParts3D):**
   - Kiểm tra biến môi trường `Z_ANATOMY_BLEND` hoặc tìm `Startup.blend` đã có sẵn trong workspace trước khi tải lại từ `github.com/Z-Anatomy/Models-of-human-anatomy`.
3. **Chủ đề khoa học / kỹ thuật NGOÀI giải phẫu người** (tế bào, virus, động cơ, hành tinh, phân tử…):
   - Tìm & tải model 3D thật (`.blend`, `.glb`, `.gltf`, `.obj`) có giấy phép rõ ràng (CC0 / CC-BY / Public Domain) từ:
     - **NIH 3D** (`3d.nih.gov`) — sinh học, phân tử, tế bào, giải phẫu chuyên sâu.
     - **NASA 3D Resources** (`science.nasa.gov/3d-resources`) — vũ trụ, hành tinh, tàu vũ trụ.
     - **Sketchfab** (lọc Downloadable + CC0 / CC-BY) hoặc **Poly Haven** (CC0).
   - Chỉ tự tạo hình procedural bằng `bpy` cho cấu trúc đơn giản (sóng, quỹ đạo, mạch điện, hạt chuyển động), **không** tự nặn cơ quan phức tạp bằng code.

---

## Quy trình chuẩn 6 bước

### Bước 1 — Tiếp nhận yêu cầu & Kiểm tra tài nguyên 3D
- Xác định:
  - **Chủ đề & bộ phận trọng tâm** (target structure) + bối cảnh bao quanh (context structures).
  - **Thông số mặc định** (nếu người dùng không chỉ định): dọc `1080×1920` (9:16), `30 fps`, thời lượng `15–20 giây`, nền đen studio (`#000000`), nhãn cùng ngôn ngữ với người dùng.
- **Bắt buộc soi mesh thật trước khi hứa kịch bản:** chạy `scripts/inspect_blend.py` để xác nhận bộ phận cần tách lớp thực sự tồn tại dưới dạng mesh rời trong file `.blend`/`.glb`.
  ```bash
  blender -b "$BLEND_FILE" --python "$SKILL_DIR/scripts/inspect_blend.py" -- --query "heart,valve,aorta"
  ```

### Bước 2 — Brainstorm & Chốt Shotlist (Dừng 1 nhịp nếu đầu vào ngắn)
- Tham khảo 4 mẫu chuyển động đã kiểm chứng trong [references/motion-patterns.md](references/motion-patterns.md):
  1. **Exploded View (Tách lớp bung ra)** — tốt nhất cho hộp sọ/não, khớp, động cơ nhiều mảnh.
  2. **Cutaway / Fade-away (Xuyên thấu / ẩn lớp ngoài)** — tốt nhất cho tim, phổi, mạch máu, nội tạng.
  3. **Isolate & Orbit (Cô lập & xoay cận cảnh)** — tốt nhất cho đoạn kết giải thích chức năng.
  4. **Fly-through / Path Track (Bay dọc đường dẫn)** — tốt nhất cho dây thần kinh, mạch máu, cột sống.
- Lập **Shotlist chuẩn 4–5 phân đoạn** (tổng 15–20s):
  - *Đoạn 1 (0–3s):* Thiết lập tổng quan (Establishing) + camera xoay chậm.
  - *Đoạn 2 (3–6s):* Tách lớp / làm trong suốt lớp ngoài lộ cấu trúc bên trong.
  - *Đoạn 3 (6–9s):* Dọn lớp ngoài khỏi khung hình, zoom mượt vào vùng mục tiêu + **nhãn tracking bám theo điểm 3D**.
  - *Đoạn 4 (9–12s):* Cô lập hoàn toàn bộ phận trọng tâm, zoom cận cảnh.
  - *Đoạn 5 (12–17s):* Xoay chậm bộ phận đã cô lập + hiện **Tên + 1–2 câu giải thích khoa học chính xác** + **dòng bản quyền**.
- **Nếu đầu vào là mô tả ngắn:** trình bày bảng Shotlist gọn gàng (tối đa 10 dòng) và hỏi người dùng duyệt trước khi dựng.

### Bước 3 — Dựng cảnh 3D (`build_scene.py`)
Tạo thư mục dự án riêng (vd: `YY.MM.DD - <Ten-Chu-De>-3D/`) và viết script `build_scene.py` tuân thủ nguyên tắc:
- **Tách file sạch (`clean_scene.blend`):** chỉ append/giữ đúng các mesh cần dùng (xóa hàng nghìn mesh ẩn thừa để scene nhẹ và render GPU không tràn VRAM).
- **Gán vật liệu PBR thực tế** (xem bảng công thức màu & roughness trong `references/motion-patterns.md`):
  - Xương: màu ngà ấm (`#DFD5C2`), roughness ~0.42, nhẹ subsurface.
  - Mô mềm / não / cơ: hồng giải phẫu tự nhiên, bump/fissure tinh tế, roughness ~0.35–0.45.
  - Dây thần kinh: vàng kim dịu (`#D9A436`), hơi bóng để nổi trên nền đen.
  - Mạch máu: đỏ thẫm (động mạch) / xanh lam sẫm (tĩnh mạch).
- **Hệ đèn Studio 3 điểm + Nền đen tuyền:** Key light ấm nhẹ (45° trên-trước), Rim light lạnh nhẹ (tách khối khỏi nền đen), Fill light dịu (15–25% công suất Key).
- **Camera 1 đường liên tục (`one continuous camera movement`):** dùng 1 camera chính track theo 1 Empty target, nội suy Bezier / smoothstep mượt, không cắt giật đột ngột.
- **Xuất `tracking.json`:** ghi lại tọa độ pixel `(x, y)` chiếu từ điểm neo 3D trên bộ phận trọng tâm sang khung hình 2D cho từng frame (`bpy_extras.object_utils.world_to_camera_view`).

### Bước 4 — Render Preview & Tự kiểm tra bằng thị giác (BẮT BUỘC)
- Render 5–6 khung hình đại diện ở độ phân giải 50% (hoặc 100%, 8–12 samples) tại các mốc chính: **1s, 4.5s, 7.5s, 10.5s, 14s**.
- **Mở trực tiếp từng ảnh bằng công cụ đọc ảnh để soi bằng mắt** theo checklist:
  - [ ] Đối tượng nằm trọn trong khung hình, không bị cắt mất đỉnh/mép?
  - [ ] Ánh sáng đủ khối, không bị cháy trắng hoặc tối đen mất chi tiết?
  - [ ] Mảnh tách lớp ở đoạn 3–6s bung đều, không che khuất bộ phận chính ở đoạn 6–9s?
  - [ ] Nhãn tracking & đoạn text cuối nằm ở vùng trống đen, không đè lên vật thể 3D?
  - [ ] Dấu tiếng Việt (nếu dùng tiếng Việt) hiển thị đầy đủ, không lỗi font?
- Nếu phát hiện lỗi → sửa `build_scene.py` và render lại preview cho đến khi sạch lỗi. **Tuyệt đối không render 500 frame khi chưa soi preview.**

### Bước 5 — Render GPU toàn bộ khung hình
- Dùng `scripts/render_cycles.py` để render resumable (bỏ qua frame đã xong, ghi atomic `.tmp.png → .png` tránh hỏng file nếu gián đoạn):
  ```bash
  blender -b clean_scene.blend --python "$SKILL_DIR/scripts/render_cycles.py" -- frames_raw 100 24 1-510
  ```
- Mức samples khuyến nghị với Denoiser (OIDN): `16–32 samples` (đủ mịn, sắc nét và render nhanh).

### Bước 6 — Ghép Overlay chữ/nhãn & Xuất MP4
- Dùng Pillow (render 2× supersampling rồi thu nhỏ Lanczos, xem mẫu `scripts/overlay_callout.py`) để ghép:
  - Đường dẫn + chấm neo tracking đọc từ `tracking.json` (có fade-in/fade-out mượt).
  - Thẻ tên & giải thích khoa học ngắn ở đoạn cuối.
  - Dòng bản quyền nhỏ gọn ở mép dưới (vd: `3D Anatomy: Z-Anatomy (CC BY-SA 4.0) · Derived from BodyParts3D`).
- Nén MP4 chuẩn đăng mạng xã hội bằng FFmpeg:
  ```bash
  ffmpeg -y -framerate 30 -i frames_final/%04d.png -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -movflags +faststart out_final.mp4
  ```
- Trích 2–3 frame từ `out_final.mp4` và soi lại lần cuối + kiểm tra `ffprobe` (đúng độ phân giải, 30fps, đúng thời lượng) trước khi bàn giao kèm file `ATTRIBUTION.txt`.

---

## Bàn giao cho người dùng
- Link clickable tới file MP4 cuối cùng (`file:///...`).
- Thông số kỹ thuật ngắn gọn (độ phân giải, fps, thời lượng, dung lượng).
- File `ATTRIBUTION.txt` ghi rõ nguồn model 3D và giấy phép (bắt buộc khi dùng Z-Anatomy / CC-BY / CC BY-SA).
