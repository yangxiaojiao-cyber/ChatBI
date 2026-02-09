"""文件处理服务。"""

import os
import uuid
from typing import Any, Optional

import pandas as pd
from pycore.core import get_logger

logger = get_logger()

# 允许的文件扩展名
ALLOWED_EXTENSIONS = {".xlsx", ".xls", ".csv"}


class FileService:
    """文件上传、校验、解析服务。"""

    def __init__(self, upload_dir: str, max_file_size: int):
        self.upload_dir = upload_dir
        self.max_file_size = max_file_size
        os.makedirs(upload_dir, exist_ok=True)

    def validate_file(self, filename: str, file_size: int) -> tuple[bool, str]:
        """校验文件格式和大小。返回 (is_valid, error_message)。"""
        ext = os.path.splitext(filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            return False, f"不支持的文件格式 '{ext}'，仅支持 xlsx、xls、csv"
        if file_size > self.max_file_size:
            max_mb = self.max_file_size / (1024 * 1024)
            return False, f"文件大小超过 {max_mb:.0f}MB 限制"
        return True, ""

    async def save_file(self, filename: str, content: bytes) -> tuple[str, str]:
        """保存文件到磁盘。返回 (stored_path, file_type)。"""
        ext = os.path.splitext(filename)[1].lower()
        stored_name = f"{uuid.uuid4().hex}{ext}"
        stored_path = os.path.join(self.upload_dir, stored_name)

        with open(stored_path, "wb") as f:
            f.write(content)

        file_type = ext.lstrip(".")
        logger.info("File saved", original=filename, stored=stored_path, size=len(content))
        return stored_path, file_type

    def parse_file(self, stored_path: str, file_type: str) -> dict[str, Any]:
        """解析 Excel/CSV 文件，生成数据摘要。"""
        try:
            if file_type == "csv":
                df = pd.read_csv(stored_path, nrows=1000)
            else:
                df = pd.read_excel(stored_path, nrows=1000)

            # 构建列类型映射
            column_types = {}
            for col in df.columns:
                dtype = str(df[col].dtype)
                if "int" in dtype:
                    column_types[str(col)] = "integer"
                elif "float" in dtype:
                    column_types[str(col)] = "float"
                elif "datetime" in dtype:
                    column_types[str(col)] = "datetime"
                else:
                    column_types[str(col)] = "string"

            # 构建统计信息（仅数值列）
            statistics = {}
            numeric_cols = df.select_dtypes(include=["number"]).columns
            for col in numeric_cols:
                col_str = str(col)
                statistics[col_str] = {
                    "min": float(df[col].min()) if pd.notna(df[col].min()) else None,
                    "max": float(df[col].max()) if pd.notna(df[col].max()) else None,
                    "mean": round(float(df[col].mean()), 2) if pd.notna(df[col].mean()) else None,
                    "sum": float(df[col].sum()) if pd.notna(df[col].sum()) else None,
                }

            # 获取样本数据（前 5 行）
            sample_df = df.head(5).fillna("")
            sample_data = sample_df.values.tolist()
            # 将样本数据中的值转换为可 JSON 序列化的类型
            for i, row in enumerate(sample_data):
                sample_data[i] = [
                    str(v) if not isinstance(v, (int, float, bool, str)) else v
                    for v in row
                ]

            summary = {
                "row_count": len(df),
                "columns": [str(c) for c in df.columns.tolist()],
                "column_types": column_types,
                "sample_data": sample_data,
                "statistics": statistics,
            }

            logger.info("File parsed", path=stored_path, rows=len(df), cols=len(df.columns))
            return summary

        except Exception as e:
            logger.error("File parse error", path=stored_path, error=str(e))
            raise ValueError(f"文件解析失败: {str(e)}")

    def build_data_context(self, data_summary: dict[str, Any]) -> str:
        """将数据摘要构建为 LLM 可理解的上下文文本。"""
        columns = data_summary.get("columns", [])
        column_types = data_summary.get("column_types", {})
        row_count = data_summary.get("row_count", 0)
        statistics = data_summary.get("statistics", {})
        sample_data = data_summary.get("sample_data", [])

        lines = [
            f"## 数据概览",
            f"- 总行数: {row_count}",
            f"- 字段数: {len(columns)}",
            f"- 字段列表: {', '.join(columns)}",
            "",
            "## 字段类型",
        ]
        for col in columns:
            col_type = column_types.get(col, "unknown")
            lines.append(f"- {col}: {col_type}")

        if statistics:
            lines.append("")
            lines.append("## 数值统计")
            for col, stats in statistics.items():
                lines.append(f"- {col}: 最小值={stats.get('min')}, 最大值={stats.get('max')}, 平均值={stats.get('mean')}, 总和={stats.get('sum')}")

        if sample_data:
            lines.append("")
            lines.append("## 示例数据（前5行）")
            # 表头
            lines.append("| " + " | ".join(columns) + " |")
            lines.append("| " + " | ".join(["---"] * len(columns)) + " |")
            for row in sample_data[:5]:
                lines.append("| " + " | ".join(str(v) for v in row) + " |")

        return "\n".join(lines)
