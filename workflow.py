# workflow.py - 调试版，专门看文档解析结果
from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional, Dict, Any
import feishu
import resume_parser
import json
import conditions

class RecruitmentState(TypedDict, total=False):
    # ========== 你需提供的输入 ==========
    file_path: str                    # 简历文件路径，如 "曲先生.pdf"
    app_id: str                       # 飞书应用ID
    app_secret: str                   # 飞书应用密钥
    table_name: str                   # 要创建的表格名称，如 "蓝桥杯简历库"
    resume_url: str                   # 简历网络链接（可选，与file_path二选一）
    
    # ========== 用户交互输入 ==========
    table_url: str                    # 用户粘贴的飞书表格地址（选择使用已有表格时）
    
    # ========== 用户选择记录 ==========
    has_resume: Optional[bool]        # 是否有简历（由check_resume_exists设置）
    table_mode: Optional[str]         # 用户选择的表格模式："create_new" 或 "use_existing"
    
    # ========== 飞书认证（自动获取） ==========
    tenant_access_token: Optional[str]   # 飞书API访问令牌，由get_token函数获取
    
    # ========== 飞书表格信息（新建或提取都能用） ==========
    app_token: Optional[str]          # 应用token，新建时自动生成 或 从用户URL中提取
    app_url: Optional[str]            # 应用访问链接，新建成功后返回
    default_table_id: Optional[str]   # 创建应用时自动生成的默认表格ID
    table_id: Optional[str]           # 表格ID，新建时自动生成 或 从用户URL中提取
    
    # ========== 简历解析（自动提取） ==========
    file_content: Optional[str]       # 从PDF解析出的纯文本内容
    file_name: Optional[str]          # 简历文件名，如 "曲先生.pdf"
    extracted_info: Optional[Dict]    # 从简历中提取的结构化信息（姓名、电话、邮箱等）
    
    # ========== 评分结果 ==========
    education_score_25: str           # 教育背景得分（满分25）
    experience_score_30: str          # 工作经历得分（满分30）
    skill_score_20: str               # 技能证书得分（满分20）
    comprehensive_score_25: str       # 综合能力得分（满分25）
    total_score: str                  # 总分（四项相加）
    
    # ========== 飞书记录写入 ==========
    record_data: Optional[Dict]       # 准备写入飞书的数据（字段映射后的）
    
    # ========== 执行结果 ==========
    success: Optional[bool]           # 整个流程是否成功执行
    record_id: Optional[str]          # 写入飞书后返回的记录ID
    error: Optional[str]              # 出错时的错误信息

def create_workflow():
    builder = StateGraph(RecruitmentState)
    
    # 添加节点
    builder.add_node("get_token", feishu.get_tenant_access_token)
    builder.add_node("check_resume", lambda state: state)
    builder.add_node("no_resume_handler", conditions.no_resume_handler)
    builder.add_node("user_choose_table_mode", conditions.user_choose_table_mode_node)
    builder.add_node("extract_table_info", conditions.extract_table_info)
    builder.add_node("create_app", feishu.create_bitable_app)
    builder.add_node("create_table", feishu.xinzengshujubiao)
    builder.add_node("delete_table", feishu.shanchushujubiao)
    builder.add_node("set_permission", feishu.shenqingquanxian)
    builder.add_node("parse", resume_parser.parse_resume_file)
    builder.add_node("extract", resume_parser.extract_resume_info)
    builder.add_node("score", resume_parser.score_all_dimensions)
    builder.add_node("prepare", resume_parser.prepare_record_data)
    builder.add_node("add_record", feishu.xinznegjilu)
    
    # 设置入口
    builder.set_entry_point("get_token")
    builder.add_edge("get_token", "check_resume")
    # 分支1：检查是否有简历
    builder.add_conditional_edges(
        "check_resume",
        conditions.check_resume_exists,
        {
            "has_resume": "user_choose_table_mode",
            "no_resume": "no_resume_handler"
        }
    )
    builder.add_edge("no_resume_handler", END)
    
    # 分支2：用户选择表格模式
    builder.add_conditional_edges(
        "user_choose_table_mode",
        conditions.route_after_table_choice,
        {
            "create_new": "create_app",
            "use_existing": "extract_table_info"
        }
    )
    
    # 创建新表格的流程
    builder.add_edge("create_app", "create_table")
    builder.add_edge("create_table", "delete_table")
    builder.add_edge("delete_table", "set_permission")
    builder.add_edge("set_permission", "parse")
    
    # 使用已有表格的流程
    builder.add_edge("extract_table_info", "parse")
    
    # 统一后续流程（只写一次）
    builder.add_edge("parse", "extract")
    builder.add_edge("extract", "score")
    builder.add_edge("score", "prepare")
    builder.add_edge("prepare", "add_record")
    builder.add_edge("add_record", END)
    
    return builder.compile()

if __name__ == "__main__":
    workflow = create_workflow()
    
    initial_state = {
        "app_id": "cli_a92f84273f39dcc6",
        "app_secret": "ZfkB7HfdM60WbSfwYGWDtcS5woAunc7O",
        "table_name": "蓝桥杯简历库",
        "file_path": "曲先生.pdf"
    }
    
    print("=" * 70)
    print("🚀 开始执行工作流（invoke 模式）")
    print("=" * 70)
    
    result = workflow.invoke(initial_state)
    
    print("\n" + "=" * 70)
    print("📊 执行结果")
    print("=" * 70)
    
    if result.get("error"):
        print(f"❌ 失败: {result['error']}")
        exit(1)
    
    print(f"✅ 工作流执行成功！")
    print(f"📁 表格地址: {result.get('app_url', '无')}")
    
    # ========== 详细打印文档解析结果 ==========
    print("\n" + "=" * 70)
    print("📄 文档解析结果")
    print("=" * 70)
    
    file_content = result.get("file_content", "")
    print(f"文件内容长度: {len(file_content)} 字符")
    print(f"\n文件内容预览（前1000字符）:")
    print("-" * 50)
    print(file_content[:1000])
    print("-" * 50)
    
    # ========== 打印提取的信息 ==========
    print("\n" + "=" * 70)
    print("🔍 提取的信息（extracted_info）")
    print("=" * 70)
    
    info = result.get("extracted_info", {})
    for key, value in info.items():
        if isinstance(value, (list, dict)):
            print(f"   {key}: {json.dumps(value, ensure_ascii=False)[:100]}")
        elif isinstance(value, str) and len(value) > 100:
            print(f"   {key}: {value[:100]}...")
        else:
            print(f"   {key}: {value}")
    
    # ========== 打印打分结果 ==========
    print("\n" + "=" * 70)
    print("📊 评分结果")
    print("=" * 70)
    print(f"   教育背景(25分): {result.get('education_score_25', '0')}")
    print(f"   工作经历(30分): {result.get('experience_score_30', '0')}")
    print(f"   技能与证书(20分): {result.get('skill_score_20', '0')}")
    print(f"   个人综合能力(25分): {result.get('comprehensive_score_25', '0')}")
    print(f"   个人总分: {result.get('total_score', '0')}")
    
    # 岗位适配度
    if result.get("record_data"):
        record_data = result.get("record_data")
        if isinstance(record_data, dict) and "岗位适配度" in record_data:
            print(f"   岗位适配度: {record_data.get('岗位适配度', '无')}")
    
    # 写入结果
    if result.get("record_id"):
        print(f"\n📝 写入飞书成功，记录ID: {result.get('record_id')}")