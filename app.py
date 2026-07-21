import streamlit as st
import pandas as pd
import random
import os

# -----------------------------
# ページ設定
# -----------------------------
st.set_page_config(
    page_title="🛒 セール品レジゲーム",
    page_icon="🛒",
    layout="centered"
)

st.title("🛒 セール品レジゲーム")
st.write("割引後の合計金額を計算しよう！（全10問）")

# -----------------------------
# 商品データ
# -----------------------------
products = [
    ("🍎 りんご", 120),
    ("🍌 バナナ", 180),
    ("🥛 牛乳", 220),
    ("🍞 パン", 150),
    ("🥚 卵", 260),
    ("🍫 チョコ", 110),
    ("🍪 クッキー", 170),
    ("🍙 おにぎり", 140),
    ("🧃 ジュース", 190),
    ("🍜 カップ麺", 230)
]

# -----------------------------
# セッション変数
# -----------------------------
if "started" not in st.session_state:
    st.session_state.started = False

if "nickname" not in st.session_state:
    st.session_state.nickname = ""

if "score" not in st.session_state:
    st.session_state.score = 0

if "question" not in st.session_state:
    st.session_state.question = 1

if "items" not in st.session_state:
    st.session_state.items = []

if "answer" not in st.session_state:
    st.session_state.answer = 0


# -----------------------------
# 問題を作る関数
# -----------------------------
def make_question():

    items = random.sample(products, random.randint(3, 5))

    answer = 0
    result = []

    for name, price in items:

        sale = random.choice([0, 20, 50])

        if sale == 20:
            new_price = int(price * 0.8)
            text = f"{name}　{price}円 → 【20%OFF】"

        elif sale == 50:
            new_price = int(price * 0.5)
            text = f"{name}　{price}円 → 【半額】"

        else:
            new_price = price
            text = f"{name}　{price}円"

        answer += new_price
        result.append(text)

    st.session_state.items = result
    st.session_state.answer = answer


# -----------------------------
# スタート画面
# -----------------------------
if not st.session_state.started:

    nickname = st.text_input("ニックネーム")

    if st.button("ゲーム開始"):

        if nickname == "":
            st.warning("ニックネームを入力してください")
            st.stop()

        st.session_state.nickname = nickname
        st.session_state.started = True
        st.session_state.score = 0
        st.session_state.question = 1

        make_question()

        st.rerun()

# -----------------------------
# ゲーム画面
# -----------------------------
if st.session_state.started:

    st.markdown("---")

    st.subheader(f"問題 {st.session_state.question} / 10")

    st.write("### 🛒 今日のお買い物")

    for item in st.session_state.items:
        st.write(item)

    st.markdown("---")

    user_answer = st.number_input(
        "割引後の合計金額を入力してください（円）",
        min_value=0,
        step=1,
        key=f"answer_{st.session_state.question}"
    )

    if st.button("回答する"):

        # 正解
        if user_answer == st.session_state.answer:

            st.success("⭕ 正解！")
            st.session_state.score += 1

        # 不正解
        else:

            st.error("❌ 不正解")
            st.info(f"正解は {st.session_state.answer} 円でした！")

        # 次の問題
        st.session_state.question += 1

        # まだ10問終わっていない
        if st.session_state.question <= 10:
            make_question()

        st.rerun()

    st.markdown("---")

    st.metric("🏆 得点", f"{st.session_state.score} 点")

    # -----------------------------
# ゲーム終了
# -----------------------------
if st.session_state.started and st.session_state.question > 10:

    st.markdown("---")
    st.title("🎉 ゲーム終了！")

    st.write(f"👤 ニックネーム：**{st.session_state.nickname}**")
    st.write(f"🏆 得点：**{st.session_state.score} / 10点**")

    ranking_file = "ranking.csv"

    new_data = pd.DataFrame({
        "名前": [st.session_state.nickname],
        "得点": [st.session_state.score]
    })

    # CSV読み込み
    if os.path.exists(ranking_file):
        ranking = pd.read_csv(ranking_file)
        ranking = pd.concat([ranking, new_data], ignore_index=True)
    else:
        ranking = new_data

    # 得点順に並べ替え
    ranking = ranking.sort_values("得点", ascending=False)

    # 保存
    ranking.to_csv(ranking_file, index=False)

    st.markdown("---")
    st.subheader("🏆 ランキング TOP10")

    ranking = ranking.reset_index(drop=True)

    for i, row in ranking.head(10).iterrows():

        if i == 0:
            rank = "🥇"
        elif i == 1:
            rank = "🥈"
        elif i == 2:
            rank = "🥉"
        else:
            rank = f"{i+1}位"

        st.write(f"{rank}　{row['名前']}　{row['得点']}点")

    st.markdown("---")

    if st.button("🔄 もう一度遊ぶ"):

        st.session_state.started = False
        st.session_state.nickname = ""
        st.session_state.score = 0
        st.session_state.question = 1
        st.session_state.items = []
        st.session_state.answer = 0

        st.rerun()