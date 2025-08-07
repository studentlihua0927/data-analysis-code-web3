import os
import pandas as pd
import re
from collections import Counter

def run_osa(folder_path):
    """
    OSA 数据分析函数
    - 自动读取指定文件夹中的 Excel 文件（.xlsx）
    - 提取编号 (支持 1-6 / 1-7 / 1-8 + 四位数字)
    - 统计 Peak Number 最大值作为 Tone Count
    - 结果保存为 osa_summary.csv，包含 Device Type、Tone Count、Device ID
    """

    results = []
    device_count = Counter()

    # 遍历文件夹中所有 .xlsx 文件
    for filename in sorted(os.listdir(folder_path)):
        if filename.endswith(".xlsx"):
            file_path = os.path.join(folder_path, filename)

            # 用正则匹配 device_id，如 1-6-2887
            match = re.search(r"\d-\d-\d{4}", filename)
            if match:
                device_id = match.group()
            else:
                continue  # 跳过无编号文件

            try:
                # 读取 Excel 文件
                df = pd.read_excel(file_path)

                # 第二列是 Peak Number
                peak_number = pd.to_numeric(df.iloc[:, 1], errors='coerce')

                # 取最大值作为 Tone Count
                tone_count = peak_number.max()

                # 解析器件类型
                if "-6-" in filename:
                    device_type = 6
                elif "-7-" in filename:
                    device_type = 7
                elif "-8-" in filename:
                    device_type = 8
                else:
                    device_type = "Unknown"

                # 记录重复次数
                device_count[device_id] += 1

                # 保存结果（现在含第三列 device_id）
                results.append([device_type, tone_count, device_id])

            except Exception as e:
                print(f"处理文件 {filename} 出错: {e}")

    # 转为 DataFrame，加入第三列“Device ID”
    result_df = pd.DataFrame(
        results,
        columns=["Device Type", "Tone Count", "Device ID"]
    )

    # 保存结果
    summary_path = os.path.join(folder_path, "osa_summary.csv")
    result_df.to_csv(summary_path, index=False, encoding="utf-8-sig")

    # 统计信息
    total_files = len([f for f in os.listdir(folder_path) if f.endswith(".xlsx")])
    unique_devices = len(device_count)

    duplicates = {k: v for k, v in device_count.items() if v > 1}

    result_msg = (
        f"分析完成！结果已保存至 osa_summary.csv\n"
        f"总文件数：{total_files}，唯一器件数：{unique_devices}"
    )

    if duplicates:
        result_msg += "\n重复测试的器件：\n"
        for device_id, count in duplicates.items():
            result_msg += f"- {device_id} 测试了 {count} 次\n"
    else:
        result_msg += "\n没有重复测试的器件。"

    return result_msg