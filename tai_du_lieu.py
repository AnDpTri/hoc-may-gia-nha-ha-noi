"""Tải dữ liệu gốc TiniX (10 file, khoảng 1,7 GB) vào raw_parquet/. File đã có thì bỏ qua."""
from huggingface_hub import snapshot_download

snapshot_download("tinixai/vietnam-real-estates", repo_type="dataset", revision="ca3fedcbb089bf65f7e4cfb03316cce4bd0d779f",
                  allow_patterns="shard_*.parquet", local_dir="raw_parquet")
print("Xong")
