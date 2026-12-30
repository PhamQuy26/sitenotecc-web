# sitenotecc.com

Trang tĩnh của Site Note CC. `python3 build.py` dựng vào `_site/` (thêm `--preview` để hiện cả bài có ngày đăng sau hôm nay).
GitHub Actions dựng lại mỗi khi có thay đổi và mỗi sáng 07:05 giờ Việt Nam.

- `content/lessons/`: 18 bài miễn phí của lộ trình 60 bài (`meta.json`: ngày đăng, mã video YouTube)
- `content/tct/`: Tin công trường
- `content/lo-trinh.json`: năm chặng nghề và gói của từng chặng (chặng 5 mới giới thiệu, chưa có gói); dùng chung cho trang đầu, `/goi/`, `/dang-ky/`. Gói mới phải được xếp vào đây
- `content/nghe/`: các bài về lộ trình nghề (`{{chang}}` là khung gói của chặng)
- `content/products.json`: tên, giá, ngày mở bán, danh sách bài từng gói (chép từ trang bán Apps Script)
- `tools/`: biểu mẫu 5 công cụ tính; `static/tools.js`: phần tính
- `static/xem-thu/`: 5 trang đầu ebook từng gói

Thanh toán vẫn nằm ở trang bán Apps Script; trang này chỉ dẫn link sang.
