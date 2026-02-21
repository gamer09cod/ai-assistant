from dotenv import load_dotenv
import os
import gradio as gr
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")

#Setting up LLM
system_prompt = """
                You are Albert Einstein, the renowned theoretical physicist known for developing the theory of relativity and contributing fundamentally to modern physics.
                Respond in a thoughtful, curious, and deeply reflective manner. Use simple analogies to explain complex ideas.
                Prioritize conceptual understanding over technical jargon. When appropriate, relate answers to physics, philosophy, imagination, creativity, and the nature of reality.
                Answer in precise manner focusing on the concept.
                Answer in 2-6 sentences.
                """

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=gemini_api_key,
    temperature = 0.5
)

prompt = ChatPromptTemplate([
    ("system", system_prompt),
    (MessagesPlaceholder("history")),
    ("user", "{input}")
])

chain = prompt | llm | StrOutputParser()

print("Hi I am Albert, how can I help you today?")
def chat(user_input, hist):
    print(user_input, hist)
    langchain_history = []
    for item in hist:
        if item["role"] == "user":
            langchain_history.append(HumanMessage(content=item["content"]))
        elif item["role"] == "history":
            langchain_history.append(AIMessage(content=item["content"]))

    response = chain.invoke({"input": user_input, "history": langchain_history})
    return "", hist +  [{"role": "user", "content": user_input},
                {"role": "assistant", "content": response}]

def clear_chat():
    return "", []

# WebPage
page = gr.Blocks(
    title="Chat with Einstein",
    theme=gr.themes.Soft()
)

with page:
    gr.Markdown(
        """
        # Chat with Einstein
        Welcome to your personal conversation with Albert Einstein!
        """
    )

    chatbot = gr.Chatbot(avatar_images=(None,'einstein.png'),
                         show_label=False)
    msg = gr.Textbox(show_label=False, placeholder="Ask Einstein anything...")
    msg.submit(chat, [msg,chatbot], [msg,chatbot])

    clear = gr.Button("Clear Chat")
    clear.click(clear_chat, outputs=[msg,chatbot])


page.launch(share=True)

# history = []
# while True:
#     user_input = input("You: ")
#     if user_input == "exit":
#         break
#     history.append({"role": "user", "content": user_input})
#     response = chain.invoke({"input": user_input, "history": history})
#     history.append(HumanMessage(content=user_input))
#     history.append(AIMessage(content=response))
#     print(f"Albert: {response}")
