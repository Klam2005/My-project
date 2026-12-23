import streamlit as st

from common import DATA, config, download, product_names, proto_sources, sheet
from media_utils import sources
from presentation import fmt, heading, note, product_grid, prototype_rows, table
from recommender import POPULAR, STATIC, TEMPORAL, Recommender


@st.cache_resource(show_spinner="Đang mở mô hình Hướng 1…")
def recommender():
    return Recommender(DATA / "h1")


def compare(engine, profile, k, names):
    with st.expander("Đối chiếu thứ hạng ItemCF và Time-decay"):
        first = engine.recommend(profile, STATIC, k)
        second = engine.recommend(profile, TEMPORAL, k)
        before = {p["asin"]: p["rank"] for p in first}
        after = {p["asin"]: p["rank"] for p in second}
        moved = sum(a["asin"] != b["asin"] for a, b in zip(first, second))
        st.write(f"**{moved}/{len(second)} vị trí** đổi sản phẩm khi thêm trọng số thời gian cho hồ sơ này.")
        rows = []
        for item in second + [p for p in first if p["asin"] not in after]:
            a, b = before.get(item["asin"]), after.get(item["asin"])
            if a is None:
                change = f"Vào Top-{k}"
            elif b is None:
                change = f"Ra khỏi Top-{k}"
            elif a == b:
                change = "Giữ hạng"
            else:
                change = f"{'↑' if a > b else '↓'} {abs(a-b)}"
            rows.append((names.get(item["asin"]) or item["title"] or item["asin"], a or "—", b or "—", change))
        table(("Sản phẩm", "ItemCF", "Time-decay", "Thay đổi"), rows)


def h1_explore():
    examples = config("h1/examples.json")
    labels = [f"Hồ sơ {letter} · {x['positive_count']} sản phẩm tích cực" for letter, x in zip("ABC", examples)]
    options = labels + ["Khách mới", "Nhập mã người dùng"]
    with st.container(key="filters"):
        a, b, c = st.columns([1.5, 1.15, .7])
        choice = a.selectbox("Hồ sơ người dùng", options, key="h1_person", persist_state="session")
        method = b.selectbox("Mô hình gợi ý", [TEMPORAL, STATIC, POPULAR], key="h1_method", persist_state="session")
        k = c.selectbox("Số sản phẩm", [5,10,20], index=1, key="h1_top", persist_state="session")
        if choice == "Nhập mã người dùng":
            uid = st.text_input("Mã người dùng Hướng 1", key="h1_custom", placeholder="Nhập user_id rồi nhấn Enter",
                                max_chars=160, persist_state="session").strip()
        elif choice == "Khách mới":
            uid = ""
        else:
            uid = examples[labels.index(choice)]["id"]
    if choice == "Nhập mã người dùng" and not uid:
        note("Nhập mã người dùng hoặc chọn một hồ sơ có sẵn để xem gợi ý.")
        return
    engine = recommender()
    profile = engine.profile(uid)
    history = engine.positive_items(profile)
    rows = engine.recommend(profile, method, k)
    cf_n = sum(r["cf_score"] is not None for r in rows)
    if not rows:
        note("Hồ sơ đã xem hết danh mục cho lựa chọn này.")
        return
    person = choice.split(" · ")[0]
    if choice == "Nhập mã người dùng":
        person = "hồ sơ đã nhập"
    title = "Gợi ý cho " + (person.lower() if person == "Khách mới" else person.replace("Hồ sơ", "hồ sơ"))
    if not profile.known and uid:
        detail = "Mã vừa nhập chưa có lịch sử trong mô hình. Danh sách dùng các sản phẩm phổ biến."
    elif method == POPULAR:
        detail = "Xếp theo số người từng đánh giá từ 4 sao, sau khi loại các sản phẩm đã đánh giá."
    elif not history:
        detail = "Hồ sơ chưa có đánh giá tích cực. Các sản phẩm được xếp theo mức phổ biến."
    else:
        detail = f"{cf_n} sản phẩm từ lịch sử đánh giá · {len(rows)-cf_n} sản phẩm bổ sung theo mức phổ biến."
    heading(title, detail, f"Top {len(rows)}")
    names = product_names()
    product_grid(rows, sources(rows), names)
    with st.expander("Lịch sử của hồ sơ"):
        if uid:
            st.code(uid, language=None)
        st.write(f"Đã đánh giá **{fmt(len(profile.seen))}** sản phẩm, trong đó **{fmt(len(history))}** sản phẩm đạt từ 4 sao.")
        if history:
            items = engine.products(history)
            table(("ASIN", "Sản phẩm đã đánh giá tích cực"),
                  [(p["asin"], names.get(p["asin"]) or p["title"] or p["asin"]) for p in items.values()])
    compare(engine, profile, k, names)
    download("Tải danh sách gợi ý (.csv)", [
        {"user_id": uid, "model": method, "rank": r["rank"], "parent_asin": r["asin"],
         "title": r["title"], "title_vi": names.get(r["asin"],""), "source": r["source"],
         "cf_score": r["cf_score"], "positive_user_count": r["positive_users"],
         "evidence_parent_asin": r["evidence_asin"], "image_url": r["image"]} for r in rows
    ], f"huong_1_{method.split()[0]}_top{k}.csv")


def proto_explore(track):
    frame = proto_sources(track)
    people = frame["user_id"].drop_duplicates().tolist()
    with st.container(key="filters"):
        a, b = st.columns([1.5,1])
        uid = a.selectbox("Hồ sơ mẫu", people, key=f"{track}_person", persist_state="session")
        subset = frame.loc[frame["user_id"] == uid]
        count = len(subset)
        choices = sorted({n for n in (1, 5, 10, count) if n <= count})
        k = b.selectbox("Số sản phẩm", choices, index=len(choices)-1, key=f"{track}_top", persist_state="session")
    rows = []
    if track == "H2":
        chosen = subset.sort_values("score_kg", ascending=False, kind="stable").head(k)
        for rank, r in enumerate(chosen.itertuples(index=False), 1):
            attrs = dict(piece.split(":",1) for piece in r.schema_metadata.split(",") if ":" in piece)
            brand, cat = attrs.get("Brand","—"), attrs.get("Cat","—")
            rows.append({"rank":rank, "item":r.recommended_items, "brand":brand, "category":cat,
                         "title":f"{brand} · {cat}", "score":r.score_kg})
        how = "Các mã và điểm minh họa do Hướng 2 bàn giao. Mỗi dòng kèm thương hiệu và danh mục."
        label = "Điểm mẫu KG"
    else:
        chosen = subset.sort_values("rank_gnn").head(k)
        for r in chosen.itertuples(index=False):
            rows.append({"rank":r.rank_gnn, "item":r.recommended_item_gnn, "brand":r.brand, "category":r.sub_category,
                         "title":r.title, "score":r.gnn_cosine_score})
        how = "Danh sách đã xuất từ nguyên mẫu R-GCN. Thứ hạng dựa trên độ tương đồng giữa hồ sơ và sản phẩm mẫu."
        label = "Cosine"
    heading(f"Gợi ý cho {uid}", how, f"{len(rows)} sản phẩm mẫu")
    prototype_rows(rows, label)
    if track == "H2":
        with st.expander("Xem quan hệ trong đồ thị mẫu"):
            triples = sheet("h2/kg_triples.csv")
            observed = triples[(triples["head"]==uid) & (triples["relation"]=="INTERACTED_WITH")]
            links = triples[triples["head"].isin(observed["tail"])]
            table(("Người dùng", "Sản phẩm đã tương tác", "Quan hệ", "Thuộc tính"),
                  [(uid,r.head,r.relation,r.tail) for r in links.itertuples(index=False)])
    else:
        with st.expander("Xem hồ sơ kế thừa từ Hướng 2"):
            prefs = sheet("h3/user_profiles.csv")
            table(("Người dùng", "Thuộc tính đầu vào"),
                  [(uid,r.schema_metadata) for r in prefs.loc[prefs.user_id==uid].itertuples(index=False)])
    st.caption("Các mã mẫu của hướng này chưa có ảnh sản phẩm được xác thực.")
    download("Tải danh sách gợi ý (.csv)", chosen, f"{track}_{uid}_top{k}.csv")
