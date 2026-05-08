# conditions.py
import os
from typing import Literal
from langgraph.graph import StateGraph, END

# ============= 函数1：检查简历是否存在 =============
def check_resume_exists(state: dict) -> Literal["has_resume", "no_resume"]:
    """检查是否有简历文件或链接"""
    file_path = state.get("file_path", "")
    resume_url = state.get("resume_url", "")
    
    if file_path and os.path.exists(file_path):
        state["has_resume"] = True
        print(f"✅ 找到简历文件: {file_path}")
        return "has_resume"
    elif resume_url:
        state["has_resume"] = True
        print(f"✅ 找到简历链接: {resume_url}")
        return "has_resume"
    else:
        state["has_resume"] = False
        state["error"] = "❌ 未检测到简历文件或链接"
        return "no_resume"


# ============= 函数2：没有简历时的友好提示 =============
def no_resume_handler(state: dict) -> dict:
    """没有简历时的友好提示函数"""
    print("\n" + "=" * 60)
    print("⚠️  温馨提示")
    print("=" * 60)
    print("您还没有提供简历文件或链接哦！")
    print("\n请通过以下方式提供简历：")
    print("  1️⃣  设置 file_path 参数：提供本地PDF文件路径")
    print("  2️⃣  设置 resume_url 参数：提供简历下载链接")
    print("\n示例代码：")
    print("  initial_state = {")
    print("      'file_path': '曲先生.pdf',  # 方式1：本地文件")
    print("      # 'resume_url': 'https://...',  # 方式2：网络链接")
    print("      'app_id': 'your_app_id',")
    print("      'app_secret': 'your_app_secret'")
    print("  }")
    print("=" * 60)
    
    state["success"] = False
    return state


# ============= 函数3：用户选择新建表格还是使用已有表格 =============
# ✅ 正确写法：拆分成两个函数

# 函数1：节点函数 - 处理用户输入，修改 state
# conditions.py - 添加非交互式版本

def user_choose_table_mode_node(state: dict) -> dict:
    """非交互式版本 - 直接使用state中的table_mode"""
    # 不在等待用户输入，直接使用state中已有的值
    table_mode = state.get("table_mode", "create_new")
    state["table_mode"] = table_mode
    
    if table_mode == "create_new":
        print("✅ 使用模式：创建新表格")
    else:
        print("✅ 使用模式：使用已有表格")
        table_url = state.get("table_url", "")
        if table_url:
            print(f"✅ 表格地址: {table_url}")
    
    return state

def route_after_table_choice(state: dict) -> Literal["create_new", "use_existing"]:
    """路由函数 - 根据state中的选择返回"""
    if state.get("table_mode") == "create_new":
        return "create_new"
    else:
        return "use_existing"

def extract_table_info(state: dict) -> dict:
    """
    从 table_url 中提取 app_token 和 table_id
    """
    import re
    
    table_url = state.get("table_url", "")
    
    if not table_url:
        state["error"] = "未提供表格地址"
        print("❌ 错误：未提供表格地址")
        return state
    
    # 提取 app_token（/base/ 后面的部分）
    app_token_match = re.search(r'/base/([a-zA-Z0-9]+)', table_url)
    if app_token_match:
        state["app_token"] = app_token_match.group(1)
        print(f"✅ 提取 App Token: {state['app_token']}")
    else:
        state["error"] = "无法从URL中提取 App Token"
        print("❌ 错误：无法提取 App Token")
        return state
    
    # 提取 table_id（table= 后面的部分）
    table_id_match = re.search(r'table=([a-zA-Z0-9]+)', table_url)
    if table_id_match:
        state["table_id"] = table_id_match.group(1)
        print(f"✅ 提取 Table ID: {state['table_id']}")
    else:
        state["error"] = "无法从URL中提取 Table ID"
        print("❌ 错误：无法提取 Table ID")
        return state
    
    print(f"\n📋 表格信息提取成功！")
    print(f"   App Token: {state['app_token']}")
    print(f"   Table ID: {state['table_id']}")
    
    return state