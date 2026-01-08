from pathlib import Path

def organize_files_by_date(source_dir):
    """
    根据文件名中的日期（YYYY-MM-DD.md）创建YYYY/MM结构的文件夹，并移动文件。
    
    :param source_dir: 包含Markdown文件的源目录路径
    """
    source_path = Path(source_dir)
    
    # 确保源目录存在
    if not source_path.exists() or not source_path.is_dir():
        print(f"错误：源目录 '{source_dir}' 不存在或不是一个目录。")
        return
    
    # 遍历源目录下所有以.md结尾的文件
    for file_path in source_path.glob("*.md"):
        # 从文件名中提取日期部分（去掉后缀）
        date_str = file_path.stem
        try:
            # 解析日期字符串，假设格式为YYYY-MM-DD
            year, month, day = date_str.split('-')
            # 验证年、月、日是否大致合理
            if len(year) == 4 and year.isdigit() and len(month) == 2 and month.isdigit() and len(day) == 2 and day.isdigit():
                # 构建目标目录路径：源目录/年份/月份
                target_dir = source_path / year / month
                # 创建目录（如果不存在），exist_ok=True避免目录已有时报错
                target_dir.mkdir(parents=True, exist_ok=True)
                
                # 构建文件在目标目录中的新路径
                target_file_path = target_dir / file_path.name
                
                # 移动文件
                file_path.rename(target_file_path)
                print(f"已移动: {file_path.name} -> {target_dir}/")
            else:
                print(f"跳过：文件名 '{file_path.name}' 的日期部分格式不符合要求。")
        except ValueError:
            # 如果拆分出的部分不是三个，或者日期解析失败，则跳过
            print(f"跳过：文件名 '{file_path.name}' 不符合预期的日期格式（YYYY-MM-DD）。")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) != 2:
        print("用法: python script.py <源目录路径>")
        sys.exit(1)
    
    source_directory = sys.argv[1]
    organize_files_by_date(source_directory)