import os
import pandas as pd
import re
from collections import Counter

def osa_fine_analysis(folder_path):
    """
    OSA Fine Analysis
    - Read all .xlsx files
    - For each file:
        1. Extract Device Type (6/7/8) from file name
        2. From row 33 onwards in column 2, find peak power (max)
        3. Count how many values are greater than (peak - 3)
        4. Extract condition from filename: current(mA)-voltage(V)
        5. Extract Device ID like 1-6-2664
    - Save result to osa_fine_summary.csv
    """

    results = []
    device_count = Counter()

    for filename in sorted(os.listdir(folder_path)):
        if filename.endswith(".xlsx"):
            file_path = os.path.join(folder_path, filename)

            # 提取 device_id (如 1-6-2664)
            id_match = re.search(r"\d-\d-\d{4}", filename)
            device_id = id_match.group() if id_match else "Unknown"

            # 提取器件类型
            if "-6-" in filename:
                device_type = 6
            elif "-7-" in filename:
                device_type = 7
            elif "-8-" in filename:
                device_type = 8
            else:
                device_type = "Unknown"

            # 提取 condition（电流-电压）
            cond_match = re.search(r"\d+-\d+-\d{4}-(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)", filename)
            if cond_match:
                current = cond_match.group(1)
                voltage = cond_match.group(2)
                condition = f"{current}mA-{voltage}V"
            else:
                condition = "Unknown"

            try:
                df = pd.read_excel(file_path)

                # 提取第二列第33行（index=32）之后的值
                power_series = pd.to_numeric(df.iloc[32:, 1], errors='coerce').dropna()
                if power_series.empty:
                    peak_power = None
                    count_over = None
                else:
                    peak_power = round(power_series.max(), 2)
                    count_over = (power_series > (peak_power - 3)).sum()

                results.append([
                    device_type,
                    peak_power,
                    count_over,
                    condition,
                    device_id
                ])

            except Exception as e:
                print(f"处理文件 {filename} 出错: {e}")
                continue

    result_df = pd.DataFrame(
        results,
        columns=["Device Type", "Peak Power", "Count Over (Peak-3)", "Condition", "Device ID"]
    )

    output_path = os.path.join(folder_path, "osa_fine_summary.csv")
    result_df.to_csv(output_path, index=False, encoding="utf-8-sig")

    return f"OSA细筛分析完成，共处理 {len(result_df)} 个文件，结果保存在 osa_fine_summary.csv"