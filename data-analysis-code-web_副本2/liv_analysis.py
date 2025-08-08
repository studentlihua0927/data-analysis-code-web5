import os
import pandas as pd
import re
from collections import Counter

def run_liv(folder_path):
    """
    LIV 数据分析函数
    - 自动读取包含 OC 和 0V 的 CSV 文件
    - 筛选电压第一行在 -0.5~0.5 范围内的文件
    - 输出 liv_summary.csv，包含最大 WPE 和 Device ID
    """

    try:
        # 1. 选择所有以 .csv 结尾且文件名包含 "OC" 和 "0V" 的文件
        files = sorted([
            f for f in os.listdir(folder_path)
            if f.endswith('.csv') and "OC" in f and "0V" in f
        ])
        if not files:
            return "未找到符合条件的 CSV 文件，请检查文件夹内容。"

        latest_results = {}
        device_count = Counter()

        # 2. 遍历文件
        for file in files:
            file_path = os.path.join(folder_path, file)

            # 读取 CSV
            df = pd.read_csv(file_path)

            # 检查电压第一行是否在 -0.5 ~ 0.5
            first_voltage = pd.to_numeric(df.iloc[0, 1], errors='coerce')
            if not (-0.5 <= first_voltage <= 0.5):
                continue  # 不符合条件跳过

            # 转换数值类型
            current = pd.to_numeric(df.iloc[:, 0], errors='coerce')  # 电流 (mA)
            voltage = pd.to_numeric(df.iloc[:, 1], errors='coerce')  # 电压 (V)
            power = pd.to_numeric(df.iloc[:, 2], errors='coerce')    # 功率 (mW)

            # 提取 device_id —— 使用正则匹配 "1-6-xxxx" / "1-7-xxxx" / "1-8-xxxx"
            matches = re.findall(r"\d-\d-\d{4}", file)
            if matches:
                device_id = matches[0]
            else:
                print(f"警告：文件 {file} 未找到符合格式的编号，跳过分析")
                continue

            # 计数重复
            device_count[device_id] += 1

            # 阈值电流
            threshold_idx = power[power > 0.2].index.min()
            threshold_current = current.iloc[threshold_idx] if pd.notna(threshold_idx) else None

            # 150 mA 时功率
            power_150 = power[current == 150].values[0] if 150 in current.values else None

            # 计算每个点的 WPE
            wpe_series = power / (current * voltage) * 100
            wpe_series = wpe_series.replace([float('inf'), -float('inf')], pd.NA).dropna()
            wpe_max = round(wpe_series.max(), 2) if not wpe_series.empty else None

            # 解析器件类型
            if "-6-" in file:
                device_type = 6
            elif "-7-" in file:
                device_type = 7
            elif "-8-" in file:
                device_type = 8
            else:
                device_type = "Unknown"

            # 保存结果
            latest_results[device_id] = [device_type, threshold_current, power_150, wpe_max, device_id]

        # 3. 转为 DataFrame（不再分已死/正常）
        result_df = pd.DataFrame(
            list(latest_results.values()),
            columns=["Device Type", "Threshold Current (mA)", "Power at 150 mA (mW)", "WPE (%)", "Device ID"]
        )
        final_df = result_df

        # 4. 保存结果
        output_path = os.path.join(folder_path, "liv_summary.csv")
        final_df.to_csv(output_path, index=False, encoding="utf-8-sig")

        # 5. 统计信息
        total_files = len(files)
        device_total = len(result_df)

        duplicates = {k: v for k, v in device_count.items() if v > 1}

        # 生成结果字符串
        result_msg = f"分析完成！结果已保存至 liv_summary.csv\n总文件数：{total_files}，器件总数：{device_total}"
        if duplicates:
            result_msg += "\n重复测试的器件：\n"
            for device_id, count in duplicates.items():
                result_msg += f"- {device_id} 测试了 {count} 次\n"
        else:
            result_msg += "\n没有重复测试的器件。"

        return result_msg

    except Exception as e:
        return f"分析失败: {e}"


# 调试用
if __name__ == "__main__":
    folder = os.path.dirname(os.path.abspath(__file__))
    print(run_liv(folder))