import streamlit as st
import pandas as pd
import tempfile
import os

# 导入分析函数
from liv_analysis import run_liv
from osa_mapping_analysis import run_osa_mapping
from osa_fine_analysis import run_osa_fine

st.title("QD 数据分析网页工具")
st.write("上传 CSV 或 Excel 文件，选择分析类型，结果会显示并生成 summary.csv 文件。")

# 上传文件（支持 CSV 和 Excel）
uploaded_files = st.file_uploader(
    "请拖入或选择文件（支持多选）",  
    accept_multiple_files=True,
    type=["csv", "xlsx"]
)

# 分析类型选择
analysis_type = st.radio(
    "请选择分析类型",
    ("LIV 分析", "OSA Mapping 分析", "OSA Fine 分析")
)

# 分析按钮
if st.button("开始分析"):
    if not uploaded_files:
        st.error("请先上传文件！")
    else:
        with tempfile.TemporaryDirectory() as tmpdirname:
            for uploaded_file in uploaded_files:
                file_path = os.path.join(tmpdirname, uploaded_file.name)
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

            # 调用对应分析函数
            if analysis_type == "LIV 分析":
                result_msg = run_liv(tmpdirname)
                summary_path = os.path.join(tmpdirname, "liv_summary.csv")
            elif analysis_type == "OSA Mapping 分析":
                result_msg = run_osa_mapping(tmpdirname)
                summary_path = os.path.join(tmpdirname, "osa_mapping_summary.csv")
            elif analysis_type == "OSA Fine 分析":
                result_msg = run_osa_fine(tmpdirname)
                summary_path = os.path.join(tmpdirname, "osa_fine_summary.csv")
            else:
                result_msg = "未知分析类型"
                summary_path = None

            # 显示分析信息
            st.success(result_msg)

            # 提供下载
            if summary_path and os.path.exists(summary_path):
                with open(summary_path, "rb") as f:
                    st.download_button(
                        label="下载分析结果 CSV",
                        data=f,
                        file_name=os.path.basename(summary_path),
                        mime="text/csv"
                    )