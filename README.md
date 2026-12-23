# BeautyRec Lab

## Mở web trên Windows

1. Giải nén toàn bộ ZIP vào một thư mục mới.
2. Nhấp đúp **MO_WEB.cmd**. Máy cần Python 3.11 trở lên và kết nối mạng cho lần cài thư viện đầu tiên.
3. Giữ cửa sổ lệnh mở trong khi dùng web. Trình duyệt tự mở đúng địa chỉ. Nếu một bản Streamlit khác đang chạy, bản này chọn cổng trống kế tiếp. Nhấn Ctrl+C trong cửa sổ lệnh để dừng.

Trên macOS hoặc Linux có thể dùng `python3 mo_web.py`. Nếu đã dùng môi trường Python riêng, mở Terminal tại thư mục chứa `app.py`, chạy `python -m pip install -r requirements.txt`, rồi `python -m streamlit run app.py`.

## Dùng khi thuyết trình

- **Khám phá → Hướng 1.** Chọn hồ sơ A, B hoặc C, khách mới, hoặc nhập một mã người dùng. Đổi mô hình hoặc chọn Top-5/10/20. Mở **Chi tiết gợi ý** để xem ASIN, tên gốc, nguồn và cơ sở xếp hạng. Có thể đối chiếu ItemCF với Time-decay cho cùng người ở cuối danh sách.
- **Khám phá → Hướng 2 và Hướng 3.** Chọn một trong hai hồ sơ mẫu. Hướng 2 hiển thị tối đa hai dòng mẫu. Hướng 3 hiển thị tối đa mười sản phẩm xếp hạng bằng cosine từ nguyên mẫu R-GCN.
- **Kết quả.** Hướng 1 cho lọc theo nhóm người dùng và K. Khoảng tin cậy 95% áp dụng cho NDCG@10. Trang riêng của Hướng 3 hiển thị MRR và Hits@10 cho dự đoán liên kết KG.
- **Phương pháp.** Có quy tắc xếp hạng, bảng quan hệ mẫu và liên kết tới nguồn. Có thể tải CSV của danh sách đang hiển thị từ trang Khám phá.

## Dữ liệu đi kèm

Hướng 1 dùng ma trận lịch sử, ma trận trọng số thời gian và độ tương tự sản phẩm đã huấn luyện. Bản phục vụ dùng SQLite để tra lịch sử đã xem theo đúng người dùng. Việc xếp hạng dùng điểm CF giảm dần, sau đó chỉ số sản phẩm tăng dần khi bằng điểm, loại sản phẩm đã xem và bổ sung theo độ phổ biến. Metadata và ảnh chỉ phục vụ hiển thị. Điểm sao trên thẻ là điểm tổng hợp trong danh mục. Điểm xếp hạng riêng của mô hình được ghi ở phần chi tiết.

Gói có **174 ảnh thu nhỏ** dùng cho các hồ sơ mẫu và các sản phẩm phổ biến. Với các hồ sơ khác, ứng dụng tải ảnh từ URL gắn với đúng ASIN khi có mạng. Nếu nguồn ảnh tạm thời không truy cập được, thẻ vẫn hiển thị tên và kết quả gợi ý. Trang Hướng 2 và Hướng 3 dùng mã sản phẩm của nguyên mẫu và hiển thị các thuộc tính có trong nguồn.

| Thành phần | Nguồn |
| --- | --- |
| H1 và mô hình đã bàn giao | [Temporal Recommendation Baseline](https://github.com/CuongQuoc-speed/recommender-system-huong1) |
| H2, bảng điểm và bộ ba mẫu | [Knowledge Graph](https://github.com/nhathuyle230805-ui/Knowledge-Graph) |
| H3, bảng xếp hạng và chỉ số liên kết | [R-GCN](https://github.com/ngnguyen10a6-dotcom/super-duper-octo-waddle/blob/main/README_Direction3_GNN.md) |
| Ảnh và thông tin sản phẩm | [Amazon Reviews 2023, McAuley Lab](https://amazon-reviews-2023.github.io/) · [Meta All Beauty](https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023/raw/meta_categories/meta_All_Beauty.jsonl.gz) |
| Ảnh bìa trang Khám phá | [Alesia Kozik / Pexels](https://www.pexels.com/photo/photo-of-a-brown-bottle-7797741/) |
| Phông chữ | Inter và Playfair Display, SIL Open Font License trong `static/fonts` |
