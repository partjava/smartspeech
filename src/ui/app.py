import streamlit as st
import os
import sys
import uuid

# 添加项目根目录到 sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.services.asr import ASRService
from src.services.tts import TTSService, run_async
import pandas as pd

# 页面配置
st.set_page_config(
    page_title="Smart Speech System",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS样式
st.markdown("""
<style>
    .main {
        background-color: #f0f2f6;
    }
    .stButton>button {
        width: 100%;
        border-radius: 10px;
        height: 3em;
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #45a049;
    }
    .stTextInput>div>div>input {
        border-radius: 10px;
    }
    .stTextArea>div>div>textarea {
        border-radius: 10px;
    }
    .css-1d391kg {
        padding-top: 1rem;
    }
    h1 {
        color: #1E88E5;
        font-family: 'Helvetica Neue', sans-serif;
    }
    h2, h3 {
        color: #333;
    }
    .stAlert {
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


# 初始化服务（延迟加载以防止启动缓慢）
@st.cache_resource
def get_asr_service():
    return ASRService()


@st.cache_resource
def get_tts_service():
    return TTSService()


def main():
    run_id = str(uuid.uuid4())

    st.title("🎙️ 智能语音识别与合成系统")
    st.markdown("### Smart Speech Recognition & Synthesis System")

    # 侧边栏
    st.sidebar.title("功能导航")
    app_mode = st.sidebar.radio("选择模式", ["智能听写 (ASR)", "实时流式识别 (Vosk)", "语音合成 (TTS)", "批量数据处理", "关于系统"])

    st.sidebar.markdown("---")
    st.sidebar.info("Designed for Advanced AI Course")

    # 全局占位符
    main_placeholder = st.empty()

    with main_placeholder.container():
        if app_mode == "智能听写 (ASR)":
            render_asr_page()
        elif app_mode == "实时流式识别 (Vosk)":
            render_vosk_realtime_page(main_placeholder)
        elif app_mode == "语音合成 (TTS)":
            render_tts_page()
        elif app_mode == "批量数据处理":
            render_batch_page()
        elif app_mode == "关于系统":
            render_about_page()


def render_vosk_realtime_page(parent_container):
    """
    渲染Vosk实时识别页面
    """
    parent_container.empty()

    with parent_container.container():
        st.header("🔥 实时语音识别 (Vosk)")

        # 导入必要模块
        import sounddevice as sd
        import threading
        import queue

        # 初始化Session State
        for key, default_value in [
            ('vosk_result_text', ""),
            ('vosk_partial_text', ""),
            ('vosk_translation', ""),
            ('recognizing', False),
            ('audio_queue', None),
            ('result_queue', None)
        ]:
            if key not in st.session_state:
                st.session_state[key] = default_value

        # 音频流参数
        sample_rate = 16000
        block_size = 4000
        model_path = os.path.join("models", "vosk-model-cn-0.22")

        # 初始化模型
        if 'vosk_service' not in st.session_state:
            with st.spinner("🔄 正在加载 Vosk 模型..."):
                try:
                    from src.services.vosk import VoskRealtimeService
                    st.session_state.vosk_service = VoskRealtimeService(model_path)
                    st.success("✅ 模型已就绪")
                except Exception as e:
                    st.error(f"❌ 模型加载失败: {str(e)}")
                    return

        # 初始化队列
        if st.session_state.audio_queue is None:
            st.session_state.audio_queue = queue.Queue(maxsize=500)
        if st.session_state.result_queue is None:
            st.session_state.result_queue = queue.Queue(maxsize=500)

        audio_queue = st.session_state.audio_queue
        result_queue = st.session_state.result_queue

        # 回调与线程函数定义
        def audio_callback(indata, frames, time, status):
            if audio_queue:
                try:
                    audio_queue.put(bytes(indata), block=False)
                except queue.Full:
                    pass

        def recognize_thread(vosk_svc, audio_q, result_q, stop_event):
            recognizer = vosk_svc.create_recognizer()
            while not stop_event.is_set():
                try:
                    data = audio_q.get(timeout=0.5)
                    text, is_final = vosk_svc.process_audio_stream(recognizer, data)
                    if text:
                        result_q.put((text, is_final))
                except queue.Empty:
                    continue

        # === UI 控制区域 ===
        ctl_col1, ctl_col2 = st.columns(2)
        with ctl_col1:
            if st.button("🎤 开始识别", type="primary", disabled=st.session_state.recognizing, key="btn_start"):
                st.session_state.recognizing = True
                stop_event = threading.Event()
                st.session_state.stop_event = stop_event

                # 启动线程
                t = threading.Thread(target=recognize_thread, args=(st.session_state.vosk_service, audio_queue, result_queue, stop_event))
                t.start()
                st.session_state.recognizing_thread = t

                # 启动音频流
                stream = sd.RawInputStream(samplerate=sample_rate, blocksize=block_size, dtype='int16', channels=1, callback=audio_callback)
                stream.start()
                st.session_state.audio_stream = stream
                st.rerun()

        with ctl_col2:
            if st.button("⏹️ 停止识别", type="secondary", disabled=not st.session_state.recognizing, key="btn_stop"):
                st.session_state.recognizing = False
                if hasattr(st.session_state, 'stop_event'):
                    st.session_state.stop_event.set()
                if st.session_state.audio_stream:
                    st.session_state.audio_stream.stop()
                    st.session_state.audio_stream.close()
                st.rerun()

        # === 数据处理 (Main Thread) ===
        has_new = False
        while not result_queue.empty():
            try:
                text, is_final = result_queue.get_nowait()
                if text:
                    has_new = True
                    if is_final:
                        st.session_state.vosk_result_text += text + " "
                        st.session_state.vosk_partial_text = ""
                        try:
                            from src.services.translation import TranslationService
                            trans = TranslationService.translate_zh_to_en(text)
                            st.session_state.vosk_translation += trans + " "
                        except:
                            pass
                    else:
                        st.session_state.vosk_partial_text = text
            except queue.Empty:
                break

        # === 清空按钮 ===
        if st.button("🗑️ 清空所有结果", key="btn_clear"):
            st.session_state.vosk_result_text = ""
            st.session_state.vosk_partial_text = ""
            st.session_state.vosk_translation = ""
            st.rerun()

        # === 结果显示区域 ===
        results_container = st.container(border=True)
        with results_container:
            st.subheader("🔴 实时识别结果")
            r_col1, r_col2 = st.columns(2)

            # 样式与内容
            colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#6A994E', '#BC4B51']

            with r_col1:
                st.markdown("**🇨🇳 中文识别**")
                zh_sentences = st.session_state.vosk_result_text.strip().split(' ')
                zh_html = []
                for i, s in enumerate(zh_sentences):
                    if s:
                        zh_html.append(f"<span style='color:{colors[i % 6]}'>{s}</span>")
                if st.session_state.vosk_partial_text:
                    zh_html.append(f"<span style='color:#888'>{st.session_state.vosk_partial_text}</span>")

                st.markdown(
                    f"<div style='background:#f9f9f9; padding:15px; border-radius:8px; min-height:200px; font-size:20px;'>{' '.join(zh_html)}</div>",
                    unsafe_allow_html=True
                )

            with r_col2:
                st.markdown("**🇬🇧 英文翻译**")
                en_sentences = st.session_state.vosk_translation.strip().split(' ')
                en_html = []
                for i, s in enumerate(en_sentences):
                    if s:
                        en_html.append(f"<span style='color:{colors[i % 6]}'>{s}</span>")

                st.markdown(
                    f"<div style='background:#f9f9f9; padding:15px; border-radius:8px; min-height:200px; font-size:20px;'>{' '.join(en_html)}</div>",
                    unsafe_allow_html=True
                )

        # === 自动刷新 ===
        if st.session_state.recognizing:
            st.rerun()


def render_batch_page():
    st.header("📚 批量数据处理")
    st.markdown("指定一个包含音频文件的文件夹，系统将自动批量识别并导出结果到 CSV 表格。")

    input_dir = st.text_input("输入音频文件夹路径 (绝对路径)", value=r"C:\Users\34970\Desktop\partjava_ai\speech\datasets\data_thchs30\data")
    output_csv = st.text_input("输出 CSV 文件路径", value="batch_results.csv")

    if st.button("开始批量处理"):
        if not os.path.exists(input_dir):
            st.error("文件夹不存在，请检查路径！")
            return

        asr = get_asr_service()
        from src.services.batch import BatchService
        batch_service = BatchService(asr)

        progress_bar = st.progress(0)
        status_text = st.empty()

        with st.spinner("正在批量处理中，请勿关闭页面..."):
            count, msg = batch_service.process_directory(input_dir, output_csv)

        if count > 0:
            st.success(msg)
            st.dataframe(pd.read_csv(output_csv))
        else:
            st.warning(msg)


def render_asr_page():
    st.header("📝 智能听写 (ASR) + 高级分析")
    st.markdown("上传音频文件,系统将自动识别并提供多维度分析。")

    uploaded_file = st.file_uploader("上传音频文件 (mp3, wav, m4a)", type=['mp3', 'wav', 'm4a'])

    if uploaded_file is not None:
        st.audio(uploaded_file, format='audio/wav')

        # Advanced options
        with st.expander("⚙️ 高级选项"):
            col1, col2, col3 = st.columns(3)
            with col1:
                enable_visualization = st.checkbox("🎨 音频可视化", value=True)
            with col2:
                enable_nlp = st.checkbox("🔍 NLP 分析", value=True)
            with col3:
                enable_translation = st.checkbox("🌍 自动翻译", value=False)

            col4, col5 = st.columns(2)
            with col4:
                enable_emotion = st.checkbox("😊 情感分析", value=True)
            with col5:
                enable_srt = st.checkbox("📝 生成字幕", value=True)

        if st.button("🚀 开始全面分析"):
            with st.spinner("正在加载模型并识别中，请稍候... (首次运行可能较慢)"):
                try:
                    # Save uploaded file temporarily
                    temp_path = os.path.join("temp", uploaded_file.name)
                    os.makedirs("temp", exist_ok=True)
                    with open(temp_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    # Transcribe
                    asr = get_asr_service()
                    result = asr.transcribe(temp_path)

                    st.success("✅ 识别完成！")

                    # === 基础识别结果 ===
                    st.subheader("📄 识别结果")
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.text_area("文本内容", value=result["text"], height=150, key="asr_result")
                    with col2:
                        st.info(f"**检测语言**\n\n{result['language']}")
                        st.info(f"**片段数量**\n\n{len(result['segments'])}")

                    # === Advanced Features ===
                    tabs = []
                    tab_names = []

                    if enable_visualization:
                        tab_names.append("📊 可视化")
                    if enable_nlp:
                        tab_names.append("🔑 关键词")
                    if enable_emotion:
                        tab_names.append("😊 情感")
                    if enable_translation:
                        tab_names.append("🌍 翻译")
                    if enable_srt:
                        tab_names.append("📝 字幕")

                    if tab_names:
                        tabs = st.tabs(tab_names)
                        tab_idx = 0

                        # Visualization Tab
                        if enable_visualization:
                            with tabs[tab_idx]:
                                st.subheader("音频可视化")
                                try:
                                    from src.services.visualization import AudioVisualizationService
                                    viz_service = AudioVisualizationService()

                                    with st.spinner("生成波形图..."):
                                        waveform_path = viz_service.generate_waveform(temp_path)
                                        st.image(waveform_path, caption="音频波形图", use_container_width=True)

                                    with st.spinner("生成频谱图..."):
                                        spectrogram_path = viz_service.generate_spectrogram(temp_path)
                                        st.image(spectrogram_path, caption="频谱图 (Spectrogram)", use_container_width=True)

                                    with st.spinner("生成 MFCC 特征图..."):
                                        mfcc_path = viz_service.generate_mfcc(temp_path)
                                        st.image(mfcc_path, caption="MFCC 特征热力图 (Mel-frequency cepstral coefficients)", use_container_width=True)
                                except Exception as e:
                                    st.error(f"可视化失败: {str(e)}")
                            tab_idx += 1

                        # NLP Tab
                        if enable_nlp:
                            with tabs[tab_idx]:
                                st.subheader("NLP 文本分析")
                                try:
                                    from src.services.nlp import NLPService
                                    nlp_service = NLPService()

                                    # Keywords
                                    keywords = nlp_service.extract_keywords(result["text"], top_k=10)
                                    st.markdown("**🔑 关键词提取 (TF-IDF)**")
                                    if keywords:
                                        keyword_df = pd.DataFrame(keywords, columns=['关键词', '权重'])
                                        st.dataframe(keyword_df, use_container_width=True)

                                    # Word Frequency
                                    st.markdown("**📊 词频统计**")
                                    word_freq = nlp_service.word_frequency(result["text"], top_k=15)
                                    if word_freq:
                                        freq_df = pd.DataFrame(word_freq, columns=['词语', '出现次数'])
                                        st.bar_chart(freq_df.set_index('词语'))

                                    # Summary
                                    st.markdown("**📝 智能摘要**")
                                    summary = nlp_service.simple_summary(result["text"], num_sentences=3)
                                    st.info(summary)

                                except Exception as e:
                                    st.error(f"NLP 分析失败: {str(e)}")
                            tab_idx += 1

                        # Emotion Tab
                        if enable_emotion:
                            with tabs[tab_idx]:
                                st.subheader("情感分析")
                                try:
                                    from src.services.emotion import EmotionService
                                    emotion_service = EmotionService()

                                    sentiment = emotion_service.analyze_sentiment(result["text"])

                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        st.metric("情感分类", sentiment["label"])
                                    with col2:
                                        st.metric("正面程度", sentiment["percentage"])
                                    with col3:
                                        st.metric("置信度", sentiment["confidence"])

                                    # Progress bar for sentiment
                                    st.progress(sentiment["score"])

                                    # Emotion keywords
                                    emotions = emotion_service.detect_emotion_keywords(result["text"])
                                    if emotions:
                                        st.markdown("**检测到的情绪词汇**")
                                        st.write(", ".join(emotions))

                                except Exception as e:
                                    st.error(f"情感分析失败: {str(e)}")
                            tab_idx += 1

                        # Translation Tab
                        if enable_translation:
                            with tabs[tab_idx]:
                                st.subheader("多语言翻译")
                                try:
                                    from src.services.translation import TranslationService
                                    trans_service = TranslationService()

                                    target_lang = st.selectbox("目标语言", ["英语", "中文"])

                                    if st.button("开始翻译"):
                                        with st.spinner("翻译中..."):
                                            if target_lang == "英语":
                                                translated = trans_service.translate_zh_to_en(result["text"])
                                            else:
                                                translated = trans_service.translate_en_to_zh(result["text"])

                                            st.text_area("翻译结果", value=translated, height=200)
                                except Exception as e:
                                    st.error(f"翻译失败: {str(e)}")
                            tab_idx += 1

                        # SRT Tab
                        if enable_srt:
                            with tabs[tab_idx]:
                                st.subheader("字幕生成")
                                try:
                                    from src.services.subtitle import SubtitleService
                                    subtitle_service = SubtitleService()

                                    srt_path = subtitle_service.generate_srt(result["segments"])

                                    st.success(f"✅ 字幕文件已生成: {os.path.basename(srt_path)}")

                                    # Show preview
                                    with open(srt_path, 'r', encoding='utf-8') as f:
                                        srt_content = f.read()

                                    st.text_area("SRT 预览", value=srt_content, height=300)

                                    # Download button
                                    with open(srt_path, 'rb') as f:
                                        st.download_button(
                                            label="📥 下载 SRT 文件",
                                            data=f,
                                            file_name="subtitles.srt",
                                            mime="text/plain"
                                        )
                                except Exception as e:
                                    st.error(f"字幕生成失败: {str(e)}")

                    # Clean up
                    os.remove(temp_path)

                except Exception as e:
                    st.error(f"识别过程中发生错误: {str(e)}")
                    import traceback
                    st.code(traceback.format_exc())


def render_tts_page():
    st.header("🗣️ 语音合成 (TTS)")
    st.markdown("输入文本，系统将生成高质量的语音。")

    text_input = st.text_area("请输入要合成的文本", height=150, value="你好，这是一个基于深度学习的智能语音合成系统。")

    # Voice Selection
    voice_options = {
        "云希 (男声 - 沉稳)": "zh-CN-YunxiNeural",
        "晓晓 (女声 - 活泼)": "zh-CN-XiaoxiaoNeural",
        "云野 (男声 - 讲故事)": "zh-CN-YunyeNeural",
        "Ana (English - Female)": "en-US-AnaNeural",
        "Eric (English - Male)": "en-US-EricNeural"
    }

    selected_voice_name = st.selectbox("选择发音人", list(voice_options.keys()))
    selected_voice = voice_options[selected_voice_name]

    if st.button("开始合成"):
        if not text_input.strip():
            st.warning("请输入文本！")
        else:
            with st.spinner("正在合成语音..."):
                try:
                    tts = get_tts_service()
                    output_file = run_async(tts.synthesize(text_input, voice=selected_voice))

                    st.success("合成成功！")
                    st.audio(output_file, format='audio/mp3')

                except Exception as e:
                    st.error(f"合成失败: {str(e)}")


def render_about_page():
    st.header("关于系统")
    st.markdown("""
    ### 技术架构
    本系统采用模块化分层架构设计，集成了业界领先的深度学习模型：

    - **语音识别 (ASR)**: 采用 OpenAI **Whisper** 模型，具备强大的多语言识别和抗噪能力。
    - **语音合成 (TTS)**: 采用 Microsoft **Edge-TTS** 服务，基于神经网络生成自然逼真的人声。
    - **前端框架**: 使用 **Streamlit** 构建，结合自定义 CSS 实现现代化 UI。

    ### 项目特色
    - **高精度**: 依托大规模预训练模型，识别准确率远超传统 HMM/GMM 模型。
    - **高自然度**: 合成语音抑扬顿挫，接近真人发音。
    - **易用性**: 简洁直观的操作界面，一键完成识别与合成。

    ### 开发团队
    - **开发者**: PartJava AI Team
    - **指导教师**: 待补充
    """)


if __name__ == "__main__":
    main()
