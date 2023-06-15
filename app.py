import gradio as gr
import src.langchain_utils as langchain_utils
import warnings
warnings.filterwarnings('ignore')


class DomState:
    def __init__(
        self
    ):
        self.langchain_utils_obj = langchain_utils.LANGCHAIN_UTILS()


with gr.Blocks(title='PM-Kisan', theme=gr.themes.Soft()) as demo:
    dom = DomState()
    
    #############################################################################
    # Chatbot using Falcon LLM
    #############################################################################
    with gr.Row():
        with gr.Column(scale=0.85):
            chatbot = gr.Chatbot([], elem_id="chatbot").style(height=750)
            msg = gr.Textbox(
                show_label=False,
                placeholder="Type questions and press enter",
            ).style(container=False)
        
        msg.submit(
            dom.langchain_utils_obj.user, [msg, chatbot], [msg, chatbot]
        ).then(dom.langchain_utils_obj.bot, chatbot, chatbot)

    with gr.Row():
        clear = gr.Button("Clear")
        clear.click(
            dom.langchain_utils_obj.clear_history, None, chatbot, queue=False)
    #############################################################################


demo.launch(share=True)
