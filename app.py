import streamlit as st
from common import ROOT, SECTIONS, TRACKS
from explore import h1_explore, proto_explore
from research import h1_results, proto_results, method_page

st.set_page_config(page_title="BeautyRec Lab · All Beauty", page_icon="🌸", layout="wide")
st.html("<style>" + (ROOT / "fonts.css").read_text(encoding="utf-8")
        + (ROOT / "design.css").read_text(encoding="utf-8") + "</style>")


def masthead():
    with st.container(key="masthead"):
        left, right = st.columns([.9, 1.15], vertical_alignment="center", gap="small")
        with left:
            st.html('<div class="br-brand"><span class="br-flower" aria-hidden="true"><b></b><b></b><b></b><b></b></span>'
                    '<span class="br-wordmark">BeautyRec<i>Lab</i></span></div>')
        with right, st.container(key="navline"):
            return st.radio("Trang", SECTIONS, horizontal=True, key="section", label_visibility="collapsed", width="stretch")


def page_top(section):
    if section == "Khám phá":
        st.html('<section class="br-hero"><div class="br-hero-copy"><small>Bộ sưu tập All Beauty</small>'
                '<h1>Gợi ý <em>làm đẹp</em></h1>'
                '<p>Chọn một hồ sơ để khám phá sản phẩm và xem vì sao từng món xuất hiện trong danh sách.</p></div>'
                '<div class="br-hero-photo" role="img" aria-label="Ảnh bìa tĩnh vật mỹ phẩm"></div></section>')
    else:
        title, line = (("Kết quả thực nghiệm", "Xem số liệu và phạm vi đánh giá của từng hướng nghiên cứu.")
                       if section == "Kết quả" else
                       ("Dữ liệu và phương pháp", "Theo dõi cách từng hướng tạo ra danh sách sản phẩm."))
        st.html(f'<div><h1 class="br-page-title">{title}</h1><p class="br-intro">{line}</p></div>')
    with st.container(key="track"):
        return st.radio("Hướng nghiên cứu", list(TRACKS), format_func=TRACKS.get, horizontal=True,
                        key="track_choice", label_visibility="collapsed")


section = masthead()
track = page_top(section)
if section == "Khám phá":
    if track == "H1":
        h1_explore()
    else:
        proto_explore(track)
elif section == "Kết quả":
    if track == "H1":
        h1_results()
    else:
        proto_results(track)
else:
    method_page(track)
st.html('<footer class="br-foot"><span>BeautyRec Lab</span><span>All Beauty · Hệ thống gợi ý sản phẩm</span></footer>')
