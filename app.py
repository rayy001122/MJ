import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime

# 設定存檔路徑
SAVE_FILE = "mj_save_data_v3.json"

def load_data():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return {
        "player_names": ["東家", "南家", "西家", "北家"],
        "scores": {"東家": 0, "南家": 0, "西家": 0, "北家": 0},
        "history": []
    }

def save_data(data):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def main():
    st.set_page_config(page_title="台麻專業計分器", layout="wide")
    
    if 'data' not in st.session_state:
        st.session_state.data = load_data()

    st.title("🀄 麻將計分助手")

    # --- 側邊欄：獨立玩家名稱與積分 ---
    st.sidebar.header("👥 玩家設定")
    current_players = []
    for i in range(4):
        default_n = st.session_state.data["player_names"][i]
        name = st.sidebar.text_input(f"玩家 {i+1}", value=default_n, key=f"p_{i}")
        current_players.append(name)

    # 名字變動處理
    if current_players != st.session_state.data["player_names"]:
        old_data = st.session_state.data["scores"]
        st.session_state.data["scores"] = {name: old_data.get(name, 0) for name in current_players}
        st.session_state.data["player_names"] = current_players
        save_data(st.session_state.data)

    st.sidebar.divider()
    st.sidebar.subheader("💰 目前積分榜")
    for name in current_players:
        score = st.session_state.data["scores"].get(name, 0)
        # 根據分數正負顯示顏色
        color = "green" if score >= 0 else "red"
        st.sidebar.markdown(f"**{name}**: :{color}[{score} 元]")

    if st.sidebar.button("🗑️ 重置所有紀錄"):
        st.session_state.data = {
            "player_names": current_players,
            "scores": {n: 0 for n in current_players},
            "history": []
        }
        save_data(st.session_state.data)
        st.rerun()

    # --- 主介面：結算區 ---
    st.subheader("📝 本局結算")
    c1, c2, c3 = st.columns([1.5, 1, 1.5])

    with c1:
        winner = st.selectbox("贏家 (胡牌/自摸)", current_players)
        is_self_drawn = st.toggle("自摸", value=False)
        if not is_self_drawn:
            loser = st.selectbox("放槍者", [p for p in current_players if p != winner])
        
        st.divider()
        base_points = st.number_input("底 (Base)", value=30, step=10)
        point_per_tai = st.number_input("台 (Per Tai)", value=10, step=5)

    with c2:
        # 核心改動：直接輸入總台數
        total_tai = st.number_input("輸入總台數", min_value=0, value=0, step=1)
        
        # 金額預覽
        final_money = base_points + (total_tai * point_per_tai)
        st.metric("本局應收金額", f"${final_money}")
        
        if st.button("💾 確認存檔", use_container_width=True, type="primary"):
            now = datetime.now().strftime("%H:%M")
            if is_self_drawn:
                for p in current_players:
                    if p == winner:
                        st.session_state.data["scores"][p] += (final_money * 3)
                    else:
                        st.session_state.data["scores"][p] -= final_money
                note = f"自摸 {total_tai} 台"
            else:
                st.session_state.data["scores"][winner] += final_money
                st.session_state.data["scores"][loser] -= final_money
                note = f"放槍({loser}) {total_tai} 台"

            st.session_state.data["history"].insert(0, {
                "時間": now, "贏家": winner, "台數": total_tai, "金額": final_money, "詳情": note
            })
            save_data(st.session_state.data)
            st.rerun()

    with c3:
        # 這裡放一個簡單的台數對照表給使用者參考
        st.caption("💡 常用台數速查")
        st.text("莊家/連一/門清/自摸：1台\n平胡/連二/花牌：2台\n對對胡/湊一色/連三：4台\n清一色/大三元：8台")

    # --- 歷史對戰紀錄 ---
    st.divider()
    st.subheader("📜 歷史紀錄")
    if st.session_state.data["history"]:
        df = pd.DataFrame(st.session_state.data["history"])
        st.table(df) # 使用 table 顯示較清晰
    else:
        st.info("目前還沒有開打喔！")

if __name__ == "__main__":
    main()
