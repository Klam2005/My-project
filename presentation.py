from __future__ import annotations

import html
import re
import streamlit as st


def esc(value) -> str:
    return html.escape(str(value) if value is not None else "", quote=True)


def fmt(value, places=0) -> str:
    return f"{float(value):,.{places}f}".translate(str.maketrans({",": ".", ".": ","}))


def heading(title, description="", count=""):
    text = f"<p>{esc(description)}</p>" if description else ""
    chip = f'<span class="br-count">{esc(count)}</span>' if count else ""
    st.html(f'<div class="br-heading"><div><h2>{esc(title)}</h2>{text}</div>{chip}</div>')


def note(text):
    st.html(f'<div class="br-note">{esc(text)}</div>')


def stat_strip(values):
    cards = "".join(f'<div class="br-stat"><small>{esc(label)}</small><strong>{esc(val)}</strong></div>'
                    for label, val in values)
    st.html(f'<div class="br-stats">{cards}</div>')


def table(headers, rows):
    thead = "".join(f"<th scope='col'>{esc(col)}</th>" for col in headers)
    body = "".join("<tr>" + "".join(f"<td>{esc(v)}</td>" for v in row) + "</tr>" for row in rows)
    st.html(f'<div class="br-scroll"><table class="br-table"><thead><tr>{thead}</tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def bar_chart(values, scale, places, suffix):
    biggest = max((v for _, v in values), default=0)
    rows = []
    for label, val in values:
        width = 100 * val / biggest if biggest else 0
        rows.append(f'<div class="br-barrow"><span>{esc(label)}</span>'
                    f'<div class="br-track" aria-hidden="true"><div class="br-fill" style="width:{width:.4f}%"></div></div>'
                    f'<span class="br-number">{fmt(val * scale, places)}{suffix}</span></div>')
    st.html('<div class="br-bars">' + "".join(rows) + '</div>')


def card(row, source, names, eager=False):
    asin = row["asin"]
    title = names.get(asin) or row["title"] or asin
    label = row.get("brand") or row.get("store") or "All Beauty"
    image = (f'<img src="{esc(source)}" alt="{esc(title)}" loading="{"eager" if eager else "lazy"}" decoding="async">'
             if source else '<span class="br-missing">Ảnh chưa có</span>')
    rating = row.get("rating")
    rating_html = (f'<span class="star" aria-label="Điểm sao">★</span><span>{fmt(rating,1)} / 5</span>'
                   if rating and row.get("rating_n") else "")
    method = row["source"]
    kind = "Từ lịch sử" if row["cf_score"] is not None else "Phổ biến"
    extra = " · " if rating_html else ""
    if row["cf_score"] is not None:
        evidence = names.get(row["evidence_asin"]) or row["evidence_title"] or row["evidence_asin"]
        why = f'{method} dựa vào các sản phẩm đã được đánh giá tích cực. Đóng góp lớn nhất đến từ “{evidence}”.'
        score = f'Điểm CF {fmt(row["cf_score"], 6)}'
    else:
        why = ("Danh sách được xếp theo số người đánh giá tích cực." if method == "Most Popular"
               else "Mô hình bổ sung sản phẩm phổ biến khi chưa đủ ứng viên từ lịch sử.")
        score = f'{fmt(row["positive_users"])} người đánh giá tích cực trong tập huấn luyện cuối.'
    original = f'<p>{esc(row["title"])}</p>' if row.get("title") else ""
    link = ""
    if re.fullmatch(r"[A-Z0-9]{10}", asin):
        link = f'<p><a href="https://www.amazon.com/dp/{esc(asin)}" target="_blank" rel="noopener noreferrer">Xem trên Amazon ↗</a></p>'
    return (f'<article class="br-product"><div class="br-stage">{image}<span class="br-rank">#{row["rank"]:02d}</span></div>'
            f'<div class="br-card-body"><span class="br-brandname">{esc(label)}</span><h3 title="{esc(title)}">{esc(title)}</h3>'
            f'<div class="br-meta">{rating_html}<span>{extra}{kind}</span></div>'
            f'<details class="br-reason"><summary>Chi tiết gợi ý</summary>{original}'
            f'<p class="br-product-code">ASIN · {esc(asin)}</p><p>{esc(why)}</p><p>{esc(score)}</p>{link}'
            '</details></div></article>')


def product_grid(rows, photos, names):
    st.html('<div class="br-grid">' + "".join(
        card(row, photos.get(row["asin"]), names, eager=i < 4) for i, row in enumerate(rows)
    ) + '</div>')


def prototype_rows(rows, score_label):
    cards = []
    for row in rows:
        cards.append(f'<article class="br-protorow"><span class="br-numeral">{int(row["rank"]):02d}</span>'
                     f'<div><span class="br-brandname">{esc(row["brand"])}</span><h3>{esc(row["title"])}</h3>'
                     f'<small>{esc(row["category"])} · {esc(row["item"])}</small></div>'
                     f'<div class="br-score">{fmt(row["score"], 3)}<small>{esc(score_label)}</small></div></article>')
    st.html('<div class="br-protolist">' + "".join(cards) + '</div>')
