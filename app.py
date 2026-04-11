import streamlit as st
from core.agent import run_agent
import os

# Page configuration
st.set_page_config(
    page_title="AI Coding Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stChatMessage {
        border-radius: 10px;
    }
    .code-output {
        background-color: #1e1e1e;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_code" not in st.session_state:
    st.session_state.last_code = None
if "last_output" not in st.session_state:
    st.session_state.last_output = None

# Header
st.markdown('<p class="main-header">🤖 AI Coding Agent</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Powered by DeepSeek Coder • Local LLM • File Operations</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")

    # Model info
    st.info("**Model:** deepseek-coder:1.3b\n\n**Max Iterations:** 5\n\n**Sandbox:** Project directory only")

    # Available tools
    st.markdown("### 🛠️ Available Tools")
    st.markdown("""
    - 📁 **list_files** - List directory contents
    - 📖 **read_file** - Read file contents
    - ✍️ **write_file** - Create/write files
    - ✏️ **edit_file** - Edit existing files
    - ▶️ **run_python** - Execute Python code
    """)

    st.divider()

    # Clear chat button
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.session_state.last_code = None
        st.session_state.last_output = None
        st.rerun()

    st.divider()

    # Project files viewer
    st.markdown("### 📂 Project Files")
    st.caption("Files in project directory")

    try:
        from core.tools import execute_tool
        files_result = execute_tool("list_files", {"path": "."})
        if not files_result.startswith("ERROR"):
            file_list = files_result.split("\n")
            files_display = []
            for f in file_list:
                if "[DIR]" in f:
                    fname = f.replace("[DIR] ", "")
                    if not fname.startswith("."):
                        files_display.append(f"📁 {fname}")
                elif "[FILE]" in f:
                    fname = f.replace("[FILE] ", "")
                    if not fname.startswith("."):
                        files_display.append(f"📄 {fname}")
            for item in files_display[:20]:
                st.text(item)
    except Exception as e:
        st.error(f"Error: {e}")

# Display generated code from last run (if any)
if st.session_state.last_code:
    with st.expander("📝 Last Generated Code", expanded=False):
        st.code(st.session_state.last_code, language="python")

# Main chat area
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask the AI agent to write code, read files, or run Python..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Run agent
    with st.chat_message("assistant"):
        status_placeholder = st.empty()
        status_placeholder.info("🤔 Agent is thinking...")

        try:
            # Run agent with status callback
            def update_status(msg):
                status_placeholder.info(f"⚙️ {msg}")

            result, code, output = run_agent(prompt, verbose=False, status_callback=update_status)

            # Store code and output
            st.session_state.last_code = code
            st.session_state.last_output = output

            # Display result
            st.markdown(result)
            st.session_state.messages.append({"role": "assistant", "content": result})

            # Show code and output in expanders
            if code:
                with st.expander("📝 View Generated Code", expanded=True):
                    st.code(code, language="python")

            if output and not output.startswith("ERROR"):
                with st.expander("▶️ View Execution Output", expanded=True):
                    st.text(output)

            status_placeholder.empty()

        except Exception as e:
            error_msg = f"❌ Error: {str(e)}"
            st.error(error_msg)
            st.session_state.messages.append({"role": "assistant", "content": error_msg})
            status_placeholder.empty()
