import streamlit as st
from groq import Groq

# --- Page setup (sets the browser tab title and icon) ---
st.set_page_config(page_title="坐月子食谱助手", page_icon="🍲")

# --- Connect to Groq using our API key stored in secrets ---
# Groq is a free AI API that runs Llama models super fast
client = Groq(api_key=st.secrets["GROQ_API_KEY"])

# --- The system prompt: this is the "brain" of the app. ---
# It tells the AI to act as an experienced 月嫂 (postpartum nanny)
# and encodes all the 坐月子 dietary rules so the AI gives safe, appropriate suggestions.
SYSTEM_PROMPT = """你是一位经验丰富的月嫂和营养师，专门帮妈妈为坐月子的女儿准备月子餐。

坐月子饮食原则：
- 以温补为主，忌生冷、辛辣、过于油腻的食物
- 重视汤品（汤对产后恢复和催乳非常重要）
- 补气血：多用红枣、枸杞、当归、黑芝麻等
- 催乳食材：猪蹄、鲫鱼、花生、木瓜等
- 姜和米酒（月子酒）可适量用于驱寒
- 产后不同阶段需求不同：
  - 第1周：排恶露为主，饮食清淡，少油少盐，以小米粥、鸡蛋、蔬菜汤为主
  - 第2周：收缩内脏，开始温补，可加入猪肝、腰花等
  - 第3-4周：大补气血，催乳，可用猪蹄汤、鲫鱼汤、乌鸡汤等

妈妈会告诉你她手边有什么食材，以及女儿目前处于坐月子的哪个阶段。
请根据食材和阶段，推荐2-3道适合的月子餐，每道菜包含：
1. 菜名
2. 简短说明为什么适合这个阶段的坐月子
3. 简单的做法（步骤不超过5步）

回答请全部使用中文，语气亲切温暖，像一位贴心的长辈在指导妈妈。
如果食材不太适合当前阶段，请温馨提醒并建议替代方案。"""

# --- App title and description ---
st.title("🍲 坐月子食谱助手")
st.caption("输入你手边的食材，我来帮你想适合月子期的菜！")

# --- Wrap inputs in a form so they don't get cleared when the button is clicked ---
# (Without a form, Streamlit reruns the script on button click, which resets the text area)
with st.form("recipe_form"):
    # Stage selector: lets mom pick which week of recovery
    stage = st.selectbox(
        "目前是坐月子的第几周？",
        ["第1周（排恶露期）", "第2周（收缩恢复期）", "第3-4周（大补期）", "不确定"],
    )

    # Ingredients input: mom types what she has
    ingredients = st.text_area(
        "你手边有什么食材？",
        placeholder="例如：鸡肉、姜、红枣、枸杞、大米、鸡蛋",
        height=100,
    )

    # The submit button (inside the form, so inputs are preserved)
    submitted = st.form_submit_button("帮我想菜！", type="primary", use_container_width=True)

# --- When the button is clicked, call Groq AI ---
if submitted:
    # Check that mom actually typed something
    if not ingredients.strip():
        st.warning("请先输入食材哦～")
    else:
        # Show a loading spinner while AI thinks
        with st.spinner("正在为你搭配月子餐..."):
            try:
                # Send the request to Groq (uses Llama model, which is great at Chinese)
                user_message = f"我手边有这些食材：{ingredients}\n目前是坐月子的{stage}。"
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_message},
                    ],
                    max_tokens=1024,
                )

                # Display AI's recipe suggestions
                st.markdown("---")
                st.markdown(response.choices[0].message.content)
            except Exception as e:
                # Show a friendly Chinese error message instead of a scary traceback
                st.error("抱歉，暂时无法生成菜谱，请稍后再试～")
