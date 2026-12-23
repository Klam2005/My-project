# Direction 3 – Graph Neural Network (GNN)

Dự án triển khai thử nghiệm GNN trên Knowledge Graph cho bài toán gợi ý sản phẩm.

## Cấu trúc thư mục

```text
Direction3_GNN/
├── data/
│   ├── All_Beauty_Cleaned_Merged_GitHub.xlsx
│   └── Direction2_KG_Predictions.csv
├── notebooks/
│   └── Direction3_GNN.ipynb
├── src/
│   └── __init__.py
├── results/
│   └── GHI_CHU_PHUONG_PHAP.txt
├── requirements.txt
└── README.md
```

## Quy trình thực hiện

1. Đọc dữ liệu sản phẩm và kết quả Knowledge Graph từ Hướng 2.
2. Xây dựng đồ thị gồm sản phẩm, thương hiệu, danh mục và các quan hệ.
3. Huấn luyện mô hình R-GCN kết hợp DistMult.
4. Đánh giá Link Prediction bằng MRR và Hits@10.
5. Sinh danh sách Top-K thử nghiệm và lưu kết quả.

## Chạy trên Google Colab bằng iPhone

1. Mở notebook trong thư mục `notebooks` bằng Google Colab.
2. Chạy lần lượt các cell từ trên xuống.
3. Khi được yêu cầu, tải lên hai tệp trong thư mục `data`.
4. Tải các tệp kết quả được notebook tạo ra.

## Lưu ý về dữ liệu và đánh giá

Bộ dữ liệu hiện có gồm thông tin sản phẩm và các dự đoán từ Hướng 2, chưa có lịch sử tương tác User–Item thực tế. Vì vậy, MRR và Hits@10 hiện đánh giá **Link Prediction trên Knowledge Graph**, không phải chất lượng gợi ý Top-K có ground truth.

Các hồ sơ sở thích người dùng được suy ra từ metadata của Hướng 2 chỉ phục vụ thử nghiệm minh họa. Không kết luận mô hình cải thiện Precision, Recall, NDCG, Catalog Coverage hoặc Fallback khi chưa có tập tương tác thực tế và phép chia train/test phù hợp.

## Công nghệ

- Python
- PyTorch
- PyTorch Geometric
- Pandas
- Google Colab
