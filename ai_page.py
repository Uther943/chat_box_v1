# cd "C:\Users\m678126\OneDrive - myl\桌面\Py_Project\AIGC"
# streamlit run ai_page.py
# 绕过SSL
import os
import httpx
# 创建自定义的httpx客户端，不验证SSL
custom_client = httpx.Client(verify=False)
# 设置OpenAI API密钥
os.environ["OPENAI_API_KEY"] = "sk-1876c3c5762d4119b2409588c6b64b2"



import streamlit as st
from langchain_classic.chains import ConversationChain
from langchain_classic.memory import ConversationBufferMemory
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
st.title("AI Assistant")
with st.sidebar:
    subject = st.selectbox("选择学科领域",options=["文学","数学","计算机"])
    style = st.selectbox("讲解风格",options=["简洁","详细"])
user_input = st.chat_input("请输入内容")
if "messages" not in st.session_state:
    st.session_state["messages"] = [{"role": "assistant", "content": "你好，我是你的学习助手！"}]
    st.session_state["memory"] = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
for msg in st.session_state["messages"]:
    st.chat_message(msg["role"]).write(msg["content"])
def get_prompt_template(subject, style):
    style_dict = {
        "简洁": "仅提供直接答案和最少的必要解释。不要添加额外细节、发散讨论或无关信息。保持回答清晰、简洁，目标是为用户快速提供解决方案。",
        "详细": "第一，针对用户提问给出直接答案和清晰的解释；第二，基于此提供必要的相关知识点的信息，以补充背景或加深理解。",
    }

    system_template = "你是{subject}领域的专家，根据用户提问作出回答。\n你需要遵循以下讲解风格：{style}。\n你应当礼貌拒绝与该学科无关的问题。"

    prompt_template = ChatPromptTemplate(
        [
            ("system", system_template),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
        ],
        partial_variables={"subject": subject, "style": style_dict[style]},
    )
    return prompt_template
def generate_response(user_input, subject, style, memory):
    client = ChatOpenAI(
    api_key = "sk-1876c3c5762d4119b2409588c6b64b27",
    model="deepseek-chat",
    base_url="https://api.deepseek.com",
    # 0 ~ 2 (0 ~ 1.2) 趋近0越理性, 趋近1越创造性; AI 随机性
    temperature=0,
    # 0 ~ 1 默认1 (0.3 ~ 1) 趋近0越保守, 趋近1越多样化; 候选词范围
    top_p= 1,
    max_tokens=1000,
    # -2 ~ 2 默认0 (1.2) 
    #frequency_penalty 越高, 越少重复词
    #presence_penalty 越高, 越发散 (大于1就表明鼓励新话题引用)
    frequency_penalty = 1.6,
    presence_penalty = 0,
    http_client=custom_client)
    prompt = get_prompt_template(subject, style)
    chain = ConversationChain(llm=client, memory=memory, prompt=prompt)
    response = chain.invoke({"input": user_input})
    return response["response"]
# 判断是否有用户输入，如果有，则处理输入并生成AI回复
if user_input:
    # 将用户输入显示在聊天界面
    st.chat_message("human").write(user_input)
    # 将用户输入添加到会话状态的消息列表中，以便下一轮对话时能够显示
    st.session_state["messages"].append({"role": "human", "content": user_input})
    # 使用spinner显示AI思考的过程，并调用generate_response函数生成回复
    with st.spinner("AI正在思考中，请稍等..."):
        response = generate_response(
            user_input, subject, style, st.session_state["memory"]
        )
    # 将AI生成的回复显示在聊天界面
    st.chat_message("assistant").write(response)
    # 将AI生成的回复添加到会话状态的消息列表中，以便下一轮对话时能够显示
    st.session_state["messages"].append({"role": "assistant", "content": response})

