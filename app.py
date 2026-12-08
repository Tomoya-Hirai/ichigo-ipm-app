import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(page_title="イチゴ総合防除ナビ", page_icon="🍓", layout="wide")

# 防除カテゴリーごとのボタン色
st.markdown(
    """
    <style>
    [class*="st-key-cat_orange"] button,
    [class*="st-key-cat_orange"] a {
        background-color: #F39C12 !important;
        border-color: #F39C12 !important;
        color: white !important;
    }
    [class*="st-key-cat_green"] button,
    [class*="st-key-cat_green"] a {
        background-color: #239B56 !important;
        border-color: #239B56 !important;
        color: white !important;
    }
    [class*="st-key-cat_red"] button,
    [class*="st-key-cat_red"] a {
        background-color: #D64545 !important;
        border-color: #D64545 !important;
        color: white !important;
    }
    [class*="st-key-cat_blue"] button,
    [class*="st-key-cat_blue"] a {
        background-color: #2878C8 !important;
        border-color: #2878C8 !important;
        color: white !important;
    }
    [class*="st-key-cat_orange"] button:hover,
    [class*="st-key-cat_orange"] a:hover,
    [class*="st-key-cat_green"] button:hover,
    [class*="st-key-cat_green"] a:hover,
    [class*="st-key-cat_red"] button:hover,
    [class*="st-key-cat_red"] a:hover,
    [class*="st-key-cat_blue"] button:hover,
    [class*="st-key-cat_blue"] a:hover {
        filter: brightness(0.90);
        color: white !important;
    }

    /* カレンダー表：スマホ縦画面でも列を縦積みにせず、横スクロールで表の形を保つ */
    .st-key-cal_table {
        overflow-x: auto;
        padding-bottom: 0.5rem;
    }
    .st-key-cal_table [data-testid="stHorizontalBlock"] {
        flex-wrap: nowrap !important;
        min-width: 960px;
    }
    .st-key-cal_table [data-testid="stColumn"] {
        min-width: 0 !important;
        width: auto !important;
        flex: 1 1 0 !important;
    }
    .st-key-cal_table [data-testid="stColumn"]:first-child {
        flex: 1.25 1 0 !important;
    }
    .st-key-cal_table button p,
    .st-key-cal_table a p {
        font-size: 0.85rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

DATA_FILE = Path(__file__).parent / "IPMアプリ＿データ.xlsx"

STAGES = ["環境整備", "親株定植・育苗", "本圃準備・定植", "生育・収穫", "栽培後（片付け等）"]
CATEGORY_ORDER = ["耕種的防除", "物理的防除", "生物的防除", "化学的防除"]

@st.cache_data
def load_ipm_data(path):
    raw = pd.read_excel(path, sheet_name="オリジナル", header=None)
    header = raw.iloc[1].fillna("")
    records = []
    for col in range(len(header)):
        kind = str(header.iloc[col]).strip()
        if kind not in ["病害", "害虫"]:
            continue
        for row in range(2, raw.shape[0]):
            target = raw.iloc[row, col]
            method = raw.iloc[row, col + 2] if col + 2 < raw.shape[1] else None
            if pd.isna(target) or str(target).strip() == "" or pd.isna(method) or str(method).strip() == "":
                continue
            def val(offset):
                x = raw.iloc[row, col + offset]
                return "" if pd.isna(x) else str(x).strip()
            records.append({
                "種類": kind,
                "病害虫": str(target).strip(),
                "防除分類": val(1),
                "防除技術": val(2),
                "時期": val(3),
                "IPM段階": val(4),
            })
    return pd.DataFrame(records).drop_duplicates().reset_index(drop=True)

UVB_CASE_URL = "https://www.maff.go.jp/j/seisan/gizyutu/green/intvw_tochigi.html"

# 農林水産省「総合防除マニュアル（イチゴ編）」92ページ ③UV-Bランプの照射 より
UVB_DETAILS = {
    "分類": "物理的防除",
    "対象": "うどんこ病",
    "概要": "UV-Bランプを用いてイチゴに紫外線B波（UV-B）を照射することで、植物の免疫機能を活性化させ、うどんこ病の発生を抑制する。",
    "時期": "定植後、うどんこ病の発生が予想される時期（10月下旬頃）から収穫終了まで",
    "手順": [
        ("UV-Bランプの設置", [
            "単棟ハウス（間口6m×奥行30m）の場合、UV-Bランプを16個、4m間隔で設置。ランプの取り付け高さは1.5mが推奨",
            "連棟ハウス（間口24m×奥行30m）の場合、UV-Bランプを40個、4m間隔で設置。取り付け高さは1.2mが推奨",
        ]),
        ("照射時間の設定", [
            "夜間の22:00～1:00の間、3時間の照射を行う",
        ]),
    ],
    "注意点": [
        "安全対策：UV-Bは人体（特に目や皮膚）に影響を及ぼす可能性があるため、点灯中はハウス内への立ち入りを制限し、注意喚起の表示を行うことが重要",
        "葉焼けの防止：冬期にはUV-B照射による葉焼けが発生しやすいため、照射時間を2時間程度に短縮するなどの調整が必要",
    ],
    "コスト": [("UV-Bランプ導入の初期費用", "約130万円/10a")],
    "適用条件": [
        "過去うどんこ病の発生が多いこと（発生が少ない圃場では投資効果が低い）",
        "ハウスの形状：露地栽培ではないこと、UVカットハウスではないこと",
        "ハウスの高さが低すぎると、葉焼けリスクが高まるため、最低1.5mの高さを確保できること",
        "電源の確保が可能で、夜間の電力コストが許容範囲内であること",
        "UV-Bランプの設置・メンテナンスが可能であること（メーカーのサポート等が受けられる等）",
    ],
}

# 現時点で説明内容を用意できている技術のみ詳細説明を掲載
METHOD_DETAILS = {
    "生物農薬の利用（微生物製剤）": {
        "分類": "生物的防除",
        "概要": "微生物を利用した農薬（微生物製剤）を活用して、病害の発生を抑える防除方法です。化学農薬だけに頼らず、耕種的防除や物理的防除などと組み合わせて総合的に管理します。",
        "対象": "うどんこ病、灰色かび病",
        "確認事項": [
            "対象作物・対象病害に適用のある製剤を選びます。",
            "製品ラベルや最新の農薬登録情報で、使用時期、使用量、使用方法、使用回数を確認します。",
            "製剤によって使用条件や効果を発揮しやすい環境が異なるため、製品ごとの説明に従います。",
            "圃場の観察やほかの防除方法と組み合わせて管理します。",
        ],
        "根拠": "アップロードされたExcelでは、うどんこ病・灰色かび病の防除技術としてこの方法が登録されています。微生物の種類、製剤名、具体的な使用条件まではExcelに記載されていないため、製剤固有の条件は記載していません。",
    }
}

def normalize(text):
    return str(text).replace("\n", "").replace(" ", "").replace("　", "").replace("（", "(").replace("）", ")")

def display_method_name(method):
    return " ".join(str(method).split())

def open_detail(row):
    method = row["防除技術"]
    normalized = normalize(method)
    if "生物農薬の利用" in normalized and "微生物製剤" in normalized:
        key = "生物農薬の利用（微生物製剤）"
    else:
        key = method
    st.session_state["selected_method"] = key
    st.session_state["selected_original_method"] = method
    st.session_state["selected_target"] = row["病害虫"]
    st.session_state["selected_kind"] = row["種類"]
    st.session_state["selected_category"] = row["防除分類"]
    st.session_state["selected_timing"] = row["時期"]
    st.session_state["selected_stage"] = row["IPM段階"]
    st.session_state["page"] = "detail"



def is_uvb_method(method, target=""):
    return "UV-Bランプの照射" in normalize(method)


def show_uvb_detail():
    d = UVB_DETAILS
    st.title("防除技術の詳細")
    st.header("UV-Bランプの照射")
    c1, c2 = st.columns(2)
    c1.markdown(f"**防除分類：** {d['分類']}")
    c2.markdown(f"**対象病害虫：** {d['対象']}")
    st.divider()

    st.subheader("技術概要")
    st.info(d["概要"])

    st.subheader("作業時期")
    st.write(d["時期"])

    st.subheader("作業手順")
    for i, (title, items) in enumerate(d["手順"], start=1):
        st.markdown(f"**{i}. {title}**")
        for item in items:
            st.markdown(f"- {item}")

    st.subheader("作業のコツ・注意点")
    for item in d["注意点"]:
        st.markdown(f"- {item}")

    st.subheader("コスト")
    for name, cost in d["コスト"]:
        st.markdown(f"- {name}：**{cost}**")

    st.subheader("適用条件")
    for item in d["適用条件"]:
        st.markdown(f"- ✓ {item}")

    st.caption("出典：農林水産省「総合防除マニュアル（イチゴ編）」92ページ ③UV-Bランプの照射")
    st.divider()

    st.link_button(
        "農林水産省の詳しい事例を見る",
        UVB_CASE_URL,
        type="primary",
        use_container_width=True,
        help="農林水産省の栃木県の導入事例ページを開きます。",
    )
    if st.button("← カレンダーに戻る"):
        st.session_state["page"] = "calendar"
        st.rerun()


def show_calendar(df):
    st.title("🍓 イチゴ総合防除ナビ")
    st.subheader("総合防除カレンダー")
    st.write("病害虫名と表示対象を選択し、確認したい防除技術のボタンを押してください。")

    # ① 表示対象の種類と病害虫名を選ぶボックス
    kind = st.radio(
        "表示する対象",
        ["すべて", "病害", "害虫"],
        horizontal=True,
        key="calendar_kind",
    )

    if kind == "すべて":
        kind_view = df.copy()
    else:
        kind_view = df[df["種類"] == kind].copy()

    target_names = sorted(kind_view["病害虫"].dropna().astype(str).unique().tolist())
    target_options = ["すべて"] + target_names

    selected_target = st.selectbox(
        "病害虫名を選択",
        target_options,
        index=0,
        key="calendar_target_name",
        help="「すべて」を選ぶと、選択中の表示対象を一つのカレンダーにまとめて表示します。",
    )

    # 防除方法の色分け凡例
    st.markdown("**防除方法の色分け**")
    legend_cols = st.columns(4)
    legend_items = [
        ("#F39C12", "耕種的防除"),
        ("#239B56", "生物的防除"),
        ("#D64545", "物理的防除"),
        ("#2878C8", "化学的防除"),
    ]
    for col, (color, label) in zip(legend_cols, legend_items):
        with col:
            st.markdown(
                f'<div style="background:{color}; color:white; padding:7px 10px; '
                f'border-radius:6px; text-align:center; font-weight:600;">{label}</div>',
                unsafe_allow_html=True,
            )

    if selected_target == "すべて":
        view = kind_view
    else:
        view = kind_view[kind_view["病害虫"] == selected_target].copy()

    st.caption(
        "※列はExcelの「時期」欄にある栽培段階をもとにしています。"
        "月・実施時期の情報は各防除技術の下に表示します。"
    )

    with st.container(key="cal_table"):
        # カレンダーのヘッダー
        header_cols = st.columns([1.25, 1, 1, 1, 1, 1])
        header_cols[0].markdown("**病害虫名**")
        for i, stage in enumerate(STAGES, start=1):
            header_cols[i].markdown(f"**{stage}**")

        st.divider()

        # ② 「すべて」の場合も病害虫ごとの行を同じ表に並べて一体表示
        targets = (
            view[["種類", "病害虫"]]
            .drop_duplicates()
            .sort_values(["種類", "病害虫"])
            .reset_index(drop=True)
        )

        if targets.empty:
            st.info("選択した条件に該当する防除データはありません。")
            return

        for _, target_row in targets.iterrows():
            target_kind = target_row["種類"]
            target_name = target_row["病害虫"]
            records = view[
                (view["種類"] == target_kind) &
                (view["病害虫"] == target_name)
            ]

            row_cols = st.columns([1.25, 1, 1, 1, 1, 1])
            with row_cols[0]:
                kind_label = "病害" if target_kind == "病害" else "害虫"
                st.markdown(f"**{target_name}**")
                st.caption(kind_label)

            for i, stage in enumerate(STAGES, start=1):
                with row_cols[i]:
                    if stage.startswith("栽培後"):
                        matches = records[
                            records["時期"].str.contains("栽培後", na=False)
                        ]
                    else:
                        matches = records[
                            records["時期"].str.contains(stage, na=False)
                        ]

                    if matches.empty:
                        st.caption("—")
                    else:
                        for idx, row in matches.iterrows():
                            label = display_method_name(row["防除技術"])
                            if len(label) > 30:
                                label = label[:29] + "…"

                            category_colors = {
                                "耕種的防除": "orange",
                                "生物的防除": "green",
                                "物理的防除": "red",
                                "化学的防除": "blue",
                            }
                            color_key = category_colors.get(row["防除分類"], "blue")
                            # UV-Bランプの照射は農林水産省の資料を開くリンクボタンにする
                            normalized_method = normalize(row["防除技術"])
                            is_uvb_link = (
                                target_name == "うどんこ病"
                                and "UV-Bランプの照射" in normalized_method
                            )  # UV-Bは詳細画面（show_uvb_detail）へ遷移する

                            # リンクボタンも物理的防除と同じ赤色になるようにする
                            container_color = "red" if is_uvb_link else color_key
                            with st.container(key=f"cat_{container_color}_{target_kind}_{idx}"):
                                if st.button(
                                    label,
                                    key=f"cal_{target_kind}_{target_name}_{stage}_{idx}",
                                    use_container_width=True,
                                    help=f"{row['防除分類']}｜{row['時期']}",
                                ):
                                    open_detail(row)
                                    st.rerun()

                            st.caption(
                                f"{row['防除分類']}｜"
                                f"{row['時期'].replace(chr(10), ' ')}"
                            )

            st.divider()

    st.caption(
        "※このカレンダーは登録済みExcelデータを栽培段階別に整理した試作表示です。"
        "栽培暦は地域・作型・栽培条件により異なるため、実際の防除では地域の指導機関の情報も確認してください。"
    )
    with st.expander("📊 読み込んでいるデータを確認"):
        st.dataframe(df, use_container_width=True, hide_index=True)


def show_detail():
    key = st.session_state.get("selected_method", "")
    original = st.session_state.get("selected_original_method", key)
    if is_uvb_method(original):
        show_uvb_detail()
        return
    info = METHOD_DETAILS.get(key)
    st.title("防除技術の詳細")
    st.header(display_method_name(original))
    st.markdown(f"**対象：** {st.session_state.get('selected_target', '')}")
    st.markdown(f"**防除分類：** {st.session_state.get('selected_category', '')}")
    if st.session_state.get("selected_timing"):
        st.markdown(f"**実施時期：** {st.session_state['selected_timing']}")
    if st.session_state.get("selected_stage"):
        st.markdown(f"**IPM段階：** {st.session_state['selected_stage']}")
    st.divider()
    if info:
        st.subheader("防除方法の概要")
        st.write(info["概要"])
        st.subheader("Excelに登録されている対象")
        st.write(info["対象"])
        st.subheader("実施時の確認事項")
        for item in info["確認事項"]:
            st.markdown(f"- {item}")
        st.info(info["根拠"])
    else:
        st.info("この防除技術の詳細説明は、まだ登録されていません。現在はExcelに記載された防除技術名・分類・時期を表示しています。詳細説明は技術ごとに順次追加できます。")
    st.caption("※農薬を使用する場合は、必ず製品ラベルと最新の農薬登録情報で対象作物・対象病害虫・使用条件を確認してください。")
    if st.button("← カレンダーに戻る", type="primary"):
        st.session_state["page"] = "calendar"
        st.rerun()

if not DATA_FILE.exists():
    st.error("『IPMアプリ＿データ.xlsx』が見つかりません。app.pyと同じフォルダに置いてください。")
    st.stop()

df = load_ipm_data(DATA_FILE)
if df.empty:
    st.error("Excelから防除データを読み込めませんでした。")
    st.stop()
if "page" not in st.session_state:
    st.session_state["page"] = "calendar"
if st.session_state["page"] == "detail":
    show_detail()
else:
    show_calendar(df)
