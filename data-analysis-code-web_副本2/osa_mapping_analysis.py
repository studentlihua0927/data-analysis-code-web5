import os
import pandas as pd
import re

def run_osa_mapping(folder_path):
    """
    OSA Mapping 数据分析函数
    - 自动读取文件夹中所有 .xlsx 文件
    - 提取文件名中的器件类型（1-6 / 1-7 / 1-8）
    - 从每个文件的第二列取最大值作为 Peak Number
    - 提取 Device ID
    - 输出为 osa_mapping_summary.csv
    """

    results = []

    # 遍历文件夹中所有 .xlsx 文件
    for filename in sorted(os.listdir(folder_path)):
        if filename.endswith(".xlsx"):
            file_path = os.path.join(folder_path, filename)

            # 提取器件类型
            if "-6-" in filename:
                device_type = 6
            elif "-7-" in filename:
                device_type = 7
            elif "-8-" in filename:
                device_type = 8
            else:
                device_type = "Unknown"

            # 提取 Device ID
            match = re.search(r"\d-\d-\d{4}", filename)
            device_id = match.group() if match else "Unknown"

            try:
                # 读取 Excel 文件
                df = pd.read_excel(file_path)

                # 第二列为 Peak Number
                peak_col = pd.to_numeric(df.iloc[:, 1], errors='coerce')
                peak_number = peak_col.max()

                if pd.notna(peak_number):
                    results.append([device_type, peak_number, device_id])
                else:
                    print(f"{filename} 没有有效 Peak Number，跳过")

            except Exception as e:
                print(f"处理文件 {filename} 出错: {e}")

    # 写入 CSV 文件
    result_df = pd.DataFrame(results, columns=["Device Type", "Peak Number", "Device ID"])
    output_path = os.path.join(folder_path, "osa_mapping_summary.csv")
    result_df.to_csv(output_path, index=False, encoding="utf-8-sig")

    result_msg = (
        f"分析完成！结果已保存为 osa_mapping_summary.csv\n"
        f"共处理文件数：{len(results)}"
    )
    return result_msg

# 调试用：本地测试
if __name__ == "__main__":
    folder = os.path.dirname(os.path.abspath(__file__))
    print(run_osa_mapping(folder))