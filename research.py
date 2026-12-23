import streamlit as st
from common import sheet, download, config, proto_sources
from presentation import bar_chart, fmt, heading, note, stat_strip, table
from recommender import POPULAR, STATIC, TEMPORAL

METHODS = {POPULAR: POPULAR, "ItemCF + Popular fallback": STATIC, "Time-decay ItemCF + Popular fallback": TEMPORAL}
GROUPS = ["Toàn bộ", "Có lịch sử tích cực", "0 sản phẩm tích cực", "1 sản phẩm tích cực", "Từ 2 sản phẩm tích cực"]


def h1_results():
    df = sheet("h1/personalization_groups.csv")
    with st.container(key="filters"):
        a,b = st.columns([1.5,1])
        group = a.selectbox("Nhóm người dùng", GROUPS, key="cohort", persist_state="session")
        k = b.selectbox("Độ dài danh sách", [10,20], format_func=lambda v:f"Top {v}", key="analysis_k", persist_state="session")
    points = df.loc[(df["group"]==group) & (df.k==k)].copy()
    ranking = sheet("h1/rank_change_by_group.csv")
    change = ranking.loc[(ranking["group"]==group) & (ranking.k==k)].iloc[0]
    static = points.loc[points.model=="ItemCF + Popular fallback"].iloc[0]
    stat_strip([("Người dùng trong tập đánh giá",fmt(change["users"])),(f"Danh sách Top-{k} thay đổi",f"{fmt(change['changed_lists'])} / {fmt(change['users'])}"),
                ("Danh sách ItemCF chỉ dùng phổ biến",fmt(static["popular_only_list_fraction"]*100,2)+"%")])
    measures = {"NDCG":("NDCG@K",1,8,""),"Recall":("Recall@K",100,4,"%"),
                "Precision":("Precision@K",100,4,"%"),"Độ phủ danh mục":("CatalogCoverage@K",100,4,"%")}
    label = st.selectbox("Chỉ số so sánh",list(measures),key="metric",persist_state="session")
    column,scale,places,suffix = measures[label]
    heading(f"{label} ở Top-{k}", group)
    bar_chart([(METHODS[r["model"]],r[column]) for _,r in points.iterrows()],scale,places,suffix)
    table(("Mô hình",f"NDCG@{k}",f"Precision@{k} (%)",f"Recall@{k} (%)","Độ phủ (%)","Vị trí CF (%)"),
          [(METHODS[r["model"]],fmt(r["NDCG@K"],8),fmt(r["Precision@K"]*100,4),fmt(r["Recall@K"]*100,4),
            fmt(r["CatalogCoverage@K"]*100,4),fmt(r["CF_slot_fraction"]*100,2)) for _,r in points.iterrows()])
    if k==10:
        data = sheet("h1/test_ndcg10_paired_bootstrap.csv")
        row = data.loc[(data["group"]==group)&(data.k==10)].iloc[0]
        lo,hi = row.CI95_low,row.CI95_high
        msg = (f"Time-decay trừ ItemCF · Chênh lệch NDCG@10 trung bình {fmt(row['mean_NDCG_delta_temporal_minus_static'],8)}. "
               f"Khoảng tin cậy bootstrap 95% từ {fmt(lo,8)} đến {fmt(hi,8)}.")
        if lo<=0<=hi:
            msg += " Khoảng này chứa 0 nên mức cải thiện còn chưa chắc chắn."
        note(msg)
    download("Tải bảng kết quả của nhóm (.csv)",points,f"huong_1_ket_qua_top{k}.csv")


def proto_results(track):
    df = proto_sources(track)
    if track == "H2":
        heading("Phạm vi dữ liệu KG", "Đầu ra hiện có của nguyên mẫu Knowledge Graph.")
        stat_strip([("Hồ sơ mẫu",fmt(df.user_id.nunique())),("Sản phẩm khác nhau",fmt(df.recommended_items.nunique())),
                    ("Dòng gợi ý mẫu",fmt(len(df)))])
        note("Điểm KG được gán sẵn trong ví dụ bàn giao. Để đo Precision, Recall và NDCG cần danh sách được tính từ đồ thị và tập kiểm thử có tương tác thực.")
        table(("Hồ sơ","Sản phẩm mẫu","Điểm KG","Thuộc tính"),
              [(r.user_id,r.recommended_items,fmt(r.score_kg,2),r.schema_metadata) for r in df.itertuples(index=False)])
    else:
        m = sheet("h3/Direction3_GNN_Metrics.csv").iloc[0]
        heading("Dự đoán liên kết trên đồ thị", "Các chỉ số đo khả năng khôi phục bộ ba bị giữ lại, với lấy mẫu âm.")
        stat_strip([("MRR của liên kết KG",fmt(m["KG_link_prediction_MRR_sampled"],4)),
                    ("Hits@10 của liên kết KG",fmt(m["KG_link_prediction_Hits@10_sampled"],4)),
                    ("Bộ ba gốc",fmt(m["num_base_triples"]))])
        table(("Thực thể","Loại quan hệ","Bộ ba train¹","Bộ ba test¹","Epoch","Số chiều embedding"),
              [[fmt(m[v]) for v in ["num_entities","num_relations","train_triples_with_inverse",
                                      "test_triples_with_inverse","epochs","embedding_dim"]]])
        st.caption("¹ Số bộ ba train và test tính cả quan hệ đảo chiều.")
        note("MRR và Hits@10 ở trang này đo dự đoán liên kết KG. Độ chính xác của danh sách gợi ý sản phẩm vẫn cần dữ liệu kiểm thử người dùng–sản phẩm.")
        download("Tải chỉ số liên kết (.csv)",[m.to_dict()],"huong_3_link_prediction.csv")


def method_page(track):
    if track=="H1":
        heading("Lọc cộng tác theo thời gian")
        params = config("h1/selected_config.json")
        stat_strip([("Ngưỡng đánh giá tích cực","≥ 4 sao"),("Số lân cận",fmt(params["selected_n_neighbors"])),
                    ("Chu kỳ bán rã",fmt(params["selected_half_life_days"])+" ngày")])
        st.markdown("**Most Popular** xếp hạng theo số người từng đánh giá tích cực. **ItemCF** lấy tổng độ tương tự cosine với các sản phẩm người dùng đã thích. **Time-decay ItemCF** giảm đóng góp của đánh giá cũ theo thời gian. Cả ba mô hình đều loại sản phẩm người dùng đã đánh giá khỏi danh sách.")
        st.latex(r"w(\Delta t) = 2^{-\Delta t / 180}")
        st.write("Tuổi đánh giá Δt được tính theo ngày tại cuối tập huấn luyện. Dữ liệu được chia theo thời gian với tỷ lệ 70% / 20% / 10%. Sau khi chọn tham số trên validation, mô hình dùng train + validation để đánh giá test.")
        st.write("Các hồ sơ có sẵn minh họa các độ dài lịch sử khác nhau. Hồ sơ A và B cho thấy thứ hạng có thể đổi khi ưu tiên tương tác gần đây.")
        st.markdown("[Notebook và số liệu Hướng 1 ↗](https://github.com/CuongQuoc-speed/recommender-system-huong1)")
    elif track=="H2":
        heading("Biểu diễn thuộc tính bằng Knowledge Graph")
        st.write("Hướng 2 mô tả quan hệ giữa người dùng, sản phẩm, thương hiệu và danh mục. Bảng dưới cho thấy các bộ ba mẫu dùng để dựng đồ thị.")
        triples=sheet("h2/kg_triples.csv")
        table(("Thực thể đầu","Quan hệ","Thực thể cuối"),triples.itertuples(index=False,name=None))
        st.markdown("[Notebook và dữ liệu mẫu Hướng 2 ↗](https://github.com/nhathuyle230805-ui/Knowledge-Graph)")
    else:
        heading("R-GCN trên đồ thị tri thức")
        st.write("Nguyên mẫu tái dựng đồ thị từ 30 sản phẩm mẫu và dùng thương hiệu, danh mục trong kết quả Hướng 2 để tạo hồ sơ sở thích. R-GCN học biểu diễn thực thể theo loại quan hệ. DistMult chấm điểm liên kết trong đồ thị.")
        st.write("Danh sách sản phẩm trên trang Khám phá dùng cosine giữa embedding người dùng và sản phẩm. Mức độ phù hợp với hành vi mua hoặc đánh giá thực tế cần một tập tương tác riêng.")
        st.markdown("[Mô hình và kết quả Hướng 3 ↗](https://github.com/ngnguyen10a6-dotcom/super-duper-octo-waddle/blob/main/README_Direction3_GNN.md)")
    with st.expander("Nguồn hình ảnh"):
        st.write("Ảnh và tên sản phẩm Hướng 1 được ghép theo parent_asin từ dữ liệu All Beauty. Điểm sao trên thẻ là đánh giá tổng hợp trong metadata.")
        st.markdown("[Amazon Reviews 2023 · McAuley Lab ↗](https://amazon-reviews-2023.github.io/)  ·  [Ảnh bìa · Alesia Kozik / Pexels ↗](https://www.pexels.com/photo/photo-of-a-brown-bottle-7797741/)")
