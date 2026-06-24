import streamlit as st
import json
from pathlib import Path

# =====================================================
# 決算速報ビューア（AI要約つき）
#  - kessan_data.json を読んで一覧表示
#  - 各カードは「AIが生成した見出し・要約・良し悪し判定」を表示する前提
#  - URLに ?id=◯◯ が付くと、その1件の詳細を表示
# =====================================================

st.set_page_config(page_title="決算速報", page_icon="⚡", layout="wide")

# ---------- 見た目（ダークテーマ + カード） ----------
st.markdown("""
<style>
.stApp { background: #0b1020; }
.block-container { padding-top: 2rem; max-width: 980px; }
/* 見出し */
.app-title { font-size: 1.6rem; font-weight: 800; color: #f5f7ff; margin-bottom: .1rem; }
.app-sub   { color: #8b93b5; font-size: .85rem; margin-bottom: 1rem; }
/* カード（リンク全体がクリック可能） */
a.kabu-card { text-decoration: none; display: block; margin-bottom: 12px; }
.kabu-card .inner {
  background: #161b2e; border: 1px solid #232a44; border-radius: 14px;
  padding: 14px 18px; transition: border-color .15s, background .15s;
}
a.kabu-card:hover .inner { border-color: #4c6ef5; background: #1a2138; }
.kabu-top { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.kabu-time { color: #8b93b5; font-size: .8rem; min-width: 84px; }
.tag { font-size: .72rem; font-weight: 700; padding: 2px 9px; border-radius: 6px; }
.tag-kessan { background: #4a1530; color: #ff8aa5; }
.tag-shusei { background: #123a23; color: #7ee0a0; }
.tag-other  { background: #2a2f47; color: #aab2d5; }
.kabu-name { color: #cdd4f0; font-weight: 700; font-size: .92rem; }
.kabu-code { color: #6b7299; font-size: .8rem; }
.kabu-headline { color: #f5f7ff; font-size: 1.02rem; font-weight: 700; margin: 8px 0 4px; line-height: 1.5; }
.kabu-summary { color: #9aa2c4; font-size: .85rem; line-height: 1.55; }
.kabu-meta { display: flex; align-items: center; gap: 10px; margin-top: 10px; }
.metric { background: #20263f; color: #c7cdec; font-size: .76rem; padding: 3px 8px; border-radius: 6px; }
.mark { font-size: .8rem; font-weight: 800; padding: 3px 10px; border-radius: 6px; }
.mark-pos { background: #3a1322; color: #ff7088; }   /* 増益＝赤系（日本式） */
.mark-neg { background: #102b45; color: #5bb0ff; }   /* 減益＝青系 */
.mark-neu { background: #2a2f47; color: #aab2d5; }
/* 詳細画面のカード */
.detail-box { background:#161b2e; border:1px solid #232a44; border-radius:14px; padding:22px 26px; }
.detail-headline { color:#f5f7ff; font-size:1.4rem; font-weight:800; line-height:1.5; margin:10px 0; }
.detail-summary { color:#c2c9e8; font-size:1rem; line-height:1.8; margin-top:8px; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    p = Path(__file__).parent / "kessan_data.json"
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def tag_html(doc_type):
    cls = {"決算": "tag-kessan", "修正": "tag-shusei"}.get(doc_type, "tag-other")
    return f'<span class="tag {cls}">{doc_type}</span>'


def mark_html(sentiment):
    if sentiment == "positive":
        return '<span class="mark mark-pos">▲ 増益・ポジティブ</span>'
    if sentiment == "negative":
        return '<span class="mark mark-neg">▼ 減益・ネガティブ</span>'
    return '<span class="mark mark-neu">— 中立</span>'


def card_html(item):
    """一覧用のカード（クリックで ?id=◯◯ の詳細へ）"""
    return f"""
<a class="kabu-card" href="?id={item['id']}" target="_self">
  <div class="inner">
    <div class="kabu-top">
      <span class="kabu-time">{item['date']} {item['time']}</span>
      {tag_html(item['doc_type'])}
      <span class="kabu-name">{item['company_name']}</span>
      <span class="kabu-code">{item['company_code']} ・ {item['market']}</span>
    </div>
    <div class="kabu-headline">{item['ai_headline']}</div>
    <div class="kabu-summary">{item['ai_summary']}</div>
    <div class="kabu-meta">
      <span class="metric">{item['metric_label']} {item['metric_value']}</span>
      {mark_html(item['sentiment'])}
    </div>
  </div>
</a>
"""


def render_list(items, market):
    """市場で絞ってカード一覧をまとめて描画"""
    shown = [it for it in items if (market is None or it["market"] == market)]
    if not shown:
        st.info("該当する決算速報はありません。")
        return
    html = "".join(card_html(it) for it in shown)
    st.markdown(html, unsafe_allow_html=True)


def detail_view(items, doc_id):
    """詳細画面（1件だけ）"""
    item = next((it for it in items if it["id"] == doc_id), None)
    if item is None:
        st.warning("指定された記事が見つかりませんでした。")
        if st.button("← 一覧に戻る"):
            st.query_params.clear(); st.rerun()
        return

    if st.button("← 一覧に戻る"):
        st.query_params.clear(); st.rerun()

    st.markdown(f"""
<div class="detail-box">
  <div class="kabu-top">
    <span class="kabu-time">{item['date']} {item['time']}</span>
    {tag_html(item['doc_type'])}
    <span class="kabu-name">{item['company_name']}</span>
    <span class="kabu-code">{item['company_code']} ・ {item['market']}</span>
  </div>
  <div class="detail-headline">{item['ai_headline']}</div>
  <div class="kabu-meta">
    <span class="metric">{item['metric_label']} {item['metric_value']}</span>
    {mark_html(item['sentiment'])}
  </div>
  <div class="detail-summary">{item['ai_summary']}</div>
</div>
""", unsafe_allow_html=True)

    st.write("")
    st.link_button("📄 決算短信の原本(PDF)を開く", item["pdf_url"])


# ===================== メイン =====================
data = load_data()
items = data["items"]

# --- 詳細画面（?id=◯◯ があるとき） ---
if "id" in st.query_params:
    detail_view(items, st.query_params["id"])
    st.stop()

# --- 一覧画面 ---
st.markdown('<div class="app-title">⚡ 決算速報</div>', unsafe_allow_html=True)
st.markdown(f'<div class="app-sub">更新: {data["generated_at"]}　|　{data.get("note","")}</div>',
            unsafe_allow_html=True)

# 絞り込み（検索＋種別）
c1, c2 = st.columns([2, 2])
with c1:
    keyword = st.text_input("🔍 会社名・キーワード検索", "")
with c2:
    doc_filter = st.radio("種別", ["すべて", "決算", "修正"], horizontal=True)

filtered = items
if keyword:
    filtered = [it for it in filtered
                if keyword in it["company_name"] or keyword in it["ai_headline"]]
if doc_filter != "すべて":
    filtered = [it for it in filtered if it["doc_type"] == doc_filter]

# 市場タブ
tabs = st.tabs(["全市場", "プライム", "スタンダード", "グロース"])
for tab, market in zip(tabs, [None, "プライム", "スタンダード", "グロース"]):
    with tab:
        render_list(filtered, market)

st.caption("※ 増益/減益・ポジティブ/ネガティブの判定はAIによる決算内容の整理であり、投資判断・売買の推奨ではありません。")
