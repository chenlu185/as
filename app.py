import streamlit as st
import requests
import datetime
import random
import pandas as pd

# API配置不动
API_KEY = "ark-3c05f9e5-0dbb-4c43-a735-5f5c4aef09ae-fec00"
MODEL_ID = "doubao-seed-2-0-lite-260428"
API_URL = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"

# 页面配置必须第一行
st.set_page_config(page_title="吹风机文案", layout="wide")

# 会话初始化
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "turn_count" not in st.session_state:
    st.session_state.turn_count = 0
if "user_id" not in st.session_state:
    st.session_state.user_id = f"USER_{random.randint(100000,999999)}"
if "saved" not in st.session_state:
    st.session_state.saved = False

# AI请求函数
def get_ai_reply(user_msg):
    history = st.session_state.chat_history.copy()
    sys_msg = [{"role":"system","content":"你是广告文案助手，为高速速干吹风机创作宣传语，提供创意文案与修改建议。"}]
    all_msg = sys_msg + history + [{"role":"user","content":user_msg}]
    headers = {"Authorization":f"Bearer {API_KEY}","Content-Type":"application/json"}
    payload = {"model":MODEL_ID,"messages":all_msg,"temperature":0.8}
    try:
        res = requests.post(API_URL,headers=headers,json=payload,timeout=60)
        res.raise_for_status()
        return res.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"接口出错：{str(e)}"

# 页面标题
st.title("💬 吹风机宣传语AI对话实验")
st.info(f"用户ID：{st.session_state.user_id}｜需≥3轮对话才可保存")
st.divider()

# =====【关键改动：不用chat_message，改用纯HTML静态渲染，100%避开removeChild】=====
chat_area = st.container(border=True,height=450)
html_str = ""
for msg in st.session_state.chat_history:
    if msg["role"] == "user":
        html_str += f'<div style="background:#e8f4ff;padding:8px;border-radius:8px;margin:4px 0;"><b>用户</b>：{msg["content"]}</div>'
    else:
        html_str += f'<div style="background:#f3f3f3;padding:8px;border-radius:8px;margin:4px 0;"><b>AI</b>：{msg["content"]}</div>'
with chat_area:
    st.markdown(html_str,unsafe_allow_html=True)

# 输入改用form（form不会动态删DOM，根治报错根源）
with st.form(key="msg_form",clear_on_submit=True):
    user_input = st.text_input("请输入提问内容：")
    submit_btn = st.form_submit_button("发送消息")

# 发送逻辑
if submit_btn and user_input.strip() and not st.session_state.saved:
    st.session_state.chat_history.append({"role":"user","content":user_input.strip()})
    st.session_state.turn_count += 1
    with st.spinner("AI正在回复中，请稍等..."):
        ai_text = get_ai_reply(user_input.strip())
    st.session_state.chat_history.append({"role":"assistant","content":ai_text})
    st.rerun()

st.divider()
current_round = st.session_state.turn_count
st.info(f"当前对话轮次：{current_round}/最少需要3轮")

# 按钮区
col1,col2 = st.columns(2)
with col1:
    save_bt = st.button("📥保存对话数据",type="primary",disabled=(current_round<3 or st.session_state.saved))
with col2:
    clean_bt = st.button("🗑️清空全部对话")

# 保存CSV
if save_bt:
    all_dialog = "\n".join([f'{i["role"]}:{i["content"]}' for i in st.session_state.chat_history])
    save_dict = {
        "user_id":st.session_state.user_id,
        "轮次":current_round,
        "对话内容":all_dialog,
        "保存时间":datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    df_new = pd.DataFrame([save_dict])
    try:
        df_old = pd.read_csv("hairdryer_all.csv",encoding="utf-8-sig")
        df_final = pd.concat([df_old,df_new],ignore_index=True)
    except:
        df_final = df_new
    df_final.to_csv("hairdryer_all.csv",index=False,encoding="utf-8-sig")
    st.session_state.saved = True
    st.success("✅数据保存成功！")

# 清空重置
if clean_bt:
    st.session_state.chat_history = []
    st.session_state.turn_count = 0
    st.session_state.saved = False
    st.rerun()

# 新一轮按钮
if st.session_state.saved:
    if st.button("🔄开启新一轮实验"):
        st.session_state.chat_history = []
        st.session_state.turn_count = 0
        st.session_state.saved = False
        st.rerun()