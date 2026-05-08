import os
import re
import json
from typing import Dict, Any
from openai import OpenAI
import pypdf
import docx


def parse_resume_file(state):
    """解析 PDF 或 Word 简历文件，提取纯文本"""
    file_path = state.get("file_path")
    
    if not os.path.exists(file_path):
        return {"error": f"文件不存在: {file_path}"}
    
    ext = os.path.splitext(file_path)[1].lower()
    
    try:
        if ext == ".pdf":
            text = ""
            with open(file_path, "rb") as f:
                reader = pypdf.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            text = text.strip()
            
        elif ext == ".docx":
            doc = docx.Document(file_path)
            text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
            
        else:
            return {"error": f"不支持的文件格式: {ext}，仅支持 .pdf 或 .docx"}
        
        if not text:
            return {"error": "文件解析失败，未提取到文本内容"}
        
        return {
            "file_content": text,
            "file_name": os.path.basename(file_path)
        }
        
    except Exception as e:
        return {"error": f"文件解析失败: {str(e)}"}


# resume_parser.py
import os
import re
import json
from typing import Dict, Any
from openai import OpenAI
import pypdf
import docx


# ========== 配置 ==========
BAILIAN_API_KEY = "sk-af41d99ad89441fe80c742737b4f8976"
BAILIAN_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
# 使用的模型：qwen-turbo（速度快）/ qwen-plus（效果更好）
MODEL_NAME = "qwen-turbo"


def parse_resume_file(state):
    """解析 PDF 或 Word 简历文件，提取纯文本"""
    file_path = state.get("file_path")
    
    if not os.path.exists(file_path):
        return {"error": f"文件不存在: {file_path}"}
    
    ext = os.path.splitext(file_path)[1].lower()
    
    try:
        if ext == ".pdf":
            text = ""
            with open(file_path, "rb") as f:
                reader = pypdf.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            text = text.strip()
            
        elif ext == ".docx":
            doc = docx.Document(file_path)
            text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
            
        else:
            return {"error": f"不支持的文件格式: {ext}，仅支持 .pdf 或 .docx"}
        
        if not text:
            return {"error": "文件解析失败，未提取到文本内容"}
        
        return {
            "file_content": text,
            "file_name": os.path.basename(file_path)
        }
        
    except Exception as e:
        return {"error": f"文件解析失败: {str(e)}"}


def extract_resume_info(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    使用通义千问提取简历中的关键信息
    """
    content = state.get("file_content", "")
    
    if not content:
        return {"error": "没有简历内容"}
    
    # 初始化客户端
    client = OpenAI(
        api_key=BAILIAN_API_KEY,
        base_url=BAILIAN_BASE_URL
    )
    
    print(f"【调试】使用模型: {MODEL_NAME}")
    print(f"【调试】简历内容长度: {len(content)} 字符")
    
    # 岗位要求
    job_requirements = """
岗位名称: 高级前端开发工程师（React方向）

职位要求:
1. 3年以上前端开发经验，精通React框架及其生态系统（Redux、React Router等）
2. 熟练掌握HTML5、CSS3、JavaScript(ES6+)等前端核心技术
3. 具备前端性能优化经验，熟悉Webpack等构建工具配置
4. 良好的代码规范和架构设计能力，熟悉前端工程化实践
5. 优秀的团队协作和沟通能力，能够与跨职能团队高效配合
6. 有移动端开发经验（React Native或响应式设计）者优先
7. 熟悉TypeScript、单元测试框架者优先

学历要求: 本科及以上学历，计算机相关专业优先
"""
    
    prompt = f"""请根据以下岗位要求，从简历中提取关键信息，严格按照 JSON 格式输出。

岗位要求：
{job_requirements}

简历内容：
{content[:6000]}

输出格式（JSON）：
{{
    "name": "姓名",
    "phone": "手机号",
    "wechat": "微信号（没有则填无）",
    "email": "邮箱",
    
    "skills_with_level": {{"React": "熟练", "Vue": "熟练", "JavaScript": "熟练", "TypeScript": "熟练"}},
    
    "education_level": "本科/硕士/博士",
    "education_major": "专业名称",
    "graduation_date": "毕业时间",
    "gpa": "GPA分数（没有则null）",
    "rank": "排名（如前10%，没有则null）",
    "core_courses": ["相关核心课程列表"],
    
    "has_react_experience": true或false,
    "react_years": "React使用年限",
    "has_redux": true或false,
    "has_react_router": true或false,
    "has_typescript": true或false,
    "has_performance_optimization": true或false,
    "has_webpack": true或false,
    "has_unit_test": true或false,
    "has_react_native": true或false,
    
    "awards": [
        {{"name": "奖项名称", "level": "国家级/省级/校级"}}
    ],
    
    "work_years": 总工作年限（数字）,
    "work_relevance": "高度相关/部分相关/无关",
    "data_results": ["具体的数据化成果，如性能提升百分比"],
    "tech_stack": ["使用的主要技术栈"],
    
    "projects": [
        {{
            "name": "项目名称",
            "scale": "大型/中型/小型",
            "has_star": true或false,
            "has_innovation": true或false,
            "has_quantitative": true或false,
            "tech_stack": ["项目使用的技术"]
        }}
    ],
    
    "certificates": [
        {{"name": "证书名称", "level": "高级/基础"}}
    ],
    
    "english_level": "CET-4/CET-6/IELTS/TOEFL/无",
    "has_office": true或false,
    "has_data_analysis": true或false,
    "has_teamwork": true或false,
    "has_problem_solving": true或false,
    "has_responsibility": true或false,
    "has_leadership": true或false
}}

注意：
1. 根据岗位要求，重点判断是否满足：3年+经验、React精通、TypeScript、性能优化、Webpack等
2. has_react_experience: 是否使用过React
3. react_years: 从项目时间推算React使用年限
4. has_typescript: 是否使用TypeScript
5. has_performance_optimization: 是否有性能优化相关描述
6. has_webpack: 是否熟悉Webpack
7. 项目规模根据描述判断：大型(千万级/公司核心/全链路)、中型(独立负责/完整模块)、小型(辅助开发)
8. 没有的信息用null或空数组"""

    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {"role": "system", "content": "你是专业的简历信息提取助手，根据岗位要求提取关键信息，只输出JSON格式。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0,
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content
            print(f"【调试】LLM 返回成功，长度: {len(result_text)} 字符")
            
            # 解析 JSON
            extracted_data = json.loads(result_text)
            
            # 构建 extracted 字典
            extracted = {
                # 飞书表格字段
                "name": extracted_data.get("name", "无"),
                "resume_link": state.get("file_path", "无"),
                "phone": extracted_data.get("phone", "无"),
                "wechat": extracted_data.get("wechat", "无"),
                "email": extracted_data.get("email", "无"),
                "skills": ", ".join(extracted_data.get("skills_with_level", {}).keys()),
                "education_level": extracted_data.get("education_level", "无"),
                "graduation_date": extracted_data.get("graduation_date", "无"),
                "certificates": ", ".join([c.get("name", "") for c in extracted_data.get("certificates", [])]),
                "job_fit_score": None,
                
                # 教育背景评分字段
                "education_major": extracted_data.get("education_major", ""),
                "gpa": extracted_data.get("gpa"),
                "rank": extracted_data.get("rank"),
                "core_courses": extracted_data.get("core_courses", []),
                
                # 工作经历评分字段
                "awards": extracted_data.get("awards", []),
                "work_years": extracted_data.get("work_years", 0),
                "work_relevance": extracted_data.get("work_relevance", "无关"),
                "data_results": extracted_data.get("data_results", []),
                "tech_stack": extracted_data.get("tech_stack", []),
                "projects": extracted_data.get("projects", []),
                
                # 技能证书评分字段
                "skills_with_level": extracted_data.get("skills_with_level", {}),
                "certificates_list": extracted_data.get("certificates", []),
                "english_level": extracted_data.get("english_level"),
                "has_office": extracted_data.get("has_office", False),
                "has_data_analysis": extracted_data.get("has_data_analysis", False),
                
                # 岗位匹配专用字段
                "has_react_experience": extracted_data.get("has_react_experience", False),
                "react_years": extracted_data.get("react_years", 0),
                "has_redux": extracted_data.get("has_redux", False),
                "has_react_router": extracted_data.get("has_react_router", False),
                "has_typescript": extracted_data.get("has_typescript", False),
                "has_performance_optimization": extracted_data.get("has_performance_optimization", False),
                "has_webpack": extracted_data.get("has_webpack", False),
                "has_unit_test": extracted_data.get("has_unit_test", False),
                "has_react_native": extracted_data.get("has_react_native", False),
                
                # 综合能力评分字段
                "has_teamwork": extracted_data.get("has_teamwork", False),
                "has_problem_solving": extracted_data.get("has_problem_solving", False),
                "has_responsibility": extracted_data.get("has_responsibility", False),
                "has_leadership": extracted_data.get("has_leadership", False)
            }
            
            return {"extracted_info": extracted}
            
        except json.JSONDecodeError as e:
            print(f"尝试 {attempt+1}/3: JSON解析失败: {e}")
            print(f"原始返回: {result_text[:500] if 'result_text' in locals() else '无'}")
            continue
        except Exception as e:
            print(f"尝试 {attempt+1}/3: {str(e)}")
            continue
    
    return {"error": "LLM 提取失败，已重试3次"}
    

def score_all_dimensions(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    统一打分函数：使用 LLM 提取的结构化信息进行精确评分
    
    输出字段（附件2要求）：
    - 教育背景（25分）
    - 工作经历（30分）
    - 技能与证书（20分）
    - 个人综合能力（25分）
    - 个人总分
    """
    info = state.get("extracted_info", {})
    
    # ========== 1. 教育背景评分（25分）==========
    education_score = 0
    
    # 1.1 学历层次（8分）
    level = info.get("education_level", "")
    if level in ["博士", "硕士"]:
        level_score = 8
    elif level == "本科":
        level_score = 6
    else:
        level_score = 4
    
    # 理工科检查（非理工科扣2分）
    major = info.get("education_major", "")
    tech_majors = ["计算机", "软件", "信息", "电子", "通信", "自动化", "数学", "物理", "理工"]
    if not any(tm in major for tm in tech_majors):
        level_score -= 2
    
    education_score += max(0, level_score)
    
    # 1.2 GPA/成绩表现（7分）
    gpa = info.get("gpa")
    rank = info.get("rank")
    gpa_score = 1  # 默认1分（未注明）
    
    if gpa:
        try:
            if isinstance(gpa, str):
                gpa = float(gpa)
            if gpa >= 3.5:
                gpa_score = 7
            elif gpa >= 3.0:
                gpa_score = 5
            else:
                gpa_score = 3
        except:
            gpa_score = 1
    elif rank:
        if isinstance(rank, str):
            if "10%" in rank:
                gpa_score = 7
            elif "30%" in rank:
                gpa_score = 5
            else:
                gpa_score = 3
        else:
            gpa_score = 3
    
    education_score += gpa_score
    
    # 1.3 课程适配度（10分）- 使用 skills_with_level
    skills_with_level = info.get("skills_with_level", {})
    skills_str = str(skills_with_level).lower()
    
    required_skills = ["react", "vue", "前端", "javascript", "typescript", "html5", "css3", "webpack"]
    match_count = sum(1 for skill in required_skills if skill in skills_str)
    
    if match_count >= 5:
        course_score = 10
    elif match_count >= 3:
        course_score = 6
    elif match_count >= 1:
        course_score = 2
    else:
        course_score = 0
    
    education_score += course_score
    
    # ========== 2. 工作经历评分（30分）==========
    experience_score = 0
    
    # 2.1 校园经历（10分）- 从 awards 提取
    awards = info.get("awards", [])
    campus_score = 0
    
    for award in awards:
        award_level = award.get("level", "")
        if award_level == "国家级":
            campus_score += 5
        elif award_level == "省级":
            campus_score += 3
        elif award_level == "校级":
            campus_score += 1
    
    experience_score += min(10, campus_score)
    
    # 2.2 实习/工作经历（12分）
    work_score = 0
    
    # 相关性
    relevance = info.get("work_relevance", "无关")
    if relevance == "高度相关":
        work_score += 8
    elif relevance == "部分相关":
        work_score += 5
    else:
        work_score += 2
    
    # 数据化成果
    data_results = info.get("data_results", [])
    if data_results and len(data_results) > 0:
        work_score += 4
    else:
        work_score -= 3
    
    # 工作时长
    work_years = info.get("work_years", 0)
    if work_years >= 1:
        work_score += 2
    elif work_years > 0 and work_years < 1:
        work_score -= 1
    
    experience_score += max(0, min(12, work_score))
    
    # 2.3 项目经历（8分）
    projects = info.get("projects", [])
    project_score = 0
    
    for project in projects:
        scale = project.get("scale", "")
        if scale == "大型":
            project_score += 5
        elif scale == "中型":
            project_score += 3
        else:
            project_score += 1
        
        if project.get("has_star"):
            project_score += 4
        if project.get("has_innovation"):
            project_score += 2
        if project.get("has_quantitative"):
            project_score += 1
    
    if projects:
        project_score = max(0, min(8, project_score // len(projects)))
    
    experience_score += project_score
    
    # ========== 3. 技能与证书评分（20分）==========
    skill_score = 0
    
    # 3.1 专业技能（10分）
    tech_score = 0
    
    # 技能熟练度计分
    for skill_level in skills_with_level.values():
        if skill_level == "熟练":
            tech_score += 3
        elif skill_level == "基础":
            tech_score += 1
    tech_score = min(tech_score, 6)  # 上限6分
    
    # 证书
    certificates = info.get("certificates_list", [])
    has_high_level = any(c.get("level") == "高级" for c in certificates if isinstance(c, dict))
    has_basic = any(c.get("level") == "基础" for c in certificates if isinstance(c, dict))
    
    if has_high_level:
        tech_score += 4
    elif has_basic:
        tech_score += 2
    
    skill_score += min(10, tech_score)
    
    # 3.2 通用技能（6分）
    general_score = 0
    
    # 英语
    english = info.get("english_level")
    if english == "CET-6":
        general_score += 3
    elif english == "CET-4":
        general_score += 2
    elif english in ["IELTS", "TOEFL"]:
        general_score += 2
    
    # Office 和 数据分析（从技能中判断）
    if "office" in skills_str or "excel" in skills_str or "ppt" in skills_str:
        general_score += 2
    
    # 数据分析能力（从 data_results 或 技能中判断）
    if info.get("has_data_analysis"):
        general_score += 2
    elif "echarts" in skills_str or "数据可视化" in str(data_results):
        general_score += 2
    
    skill_score += min(6, general_score)
    
    # 3.3 技能关联性（4分）
    required_skills_full = ["react", "vue", "前端", "javascript", "typescript"]
    matched = sum(1 for r in required_skills_full if r in skills_str)
    
    if matched >= 4:
        relevance_score = 4
    elif matched >= 2:
        relevance_score = 2
    else:
        relevance_score = 0
    
    skill_score += relevance_score
    
    # ========== 4. 个人综合能力评分（25分）==========
    comprehensive_score = 0
    
    # 4.1 逻辑与表达（10分）
    logic_score = 5  # 基础分：简历结构基本清晰
    
    # 数据支撑加分
    data_results_count = len(info.get("data_results", []))
    if data_results_count >= 2:
        logic_score += 3
    elif data_results_count >= 1:
        logic_score += 2
    
    # 项目数量加分
    projects_count = len(info.get("projects", []))
    if projects_count >= 3:
        logic_score += 2
    elif projects_count >= 2:
        logic_score += 1
    
    comprehensive_score += min(10, logic_score)
    
    # 4.2 综合素质（15分）
    quality_score = 0
    
    if info.get("has_teamwork"):
        quality_score += 5
    if info.get("has_problem_solving"):
        quality_score += 5
    if info.get("has_responsibility"):
        quality_score += 5
    
    comprehensive_score += min(15, quality_score)
    
    # ========== 5. 计算个人总分 ==========
    total_score = education_score + experience_score + skill_score + comprehensive_score
    
    # ========== 调试输出 ==========
    print(f"\n{'='*50}")
    print(f"📊 详细评分结果")
    print(f"{'='*50}")
    print(f"教育背景: {education_score}/25 (学历:{level_score}, GPA:{gpa_score}, 课程:{course_score})")
    print(f"工作经历: {experience_score}/30 (校园:{campus_score}, 工作:{work_score}, 项目:{project_score})")
    print(f"技能证书: {skill_score}/20 (专业:{tech_score}, 通用:{general_score}, 关联:{relevance_score})")
    print(f"综合能力: {comprehensive_score}/25 (逻辑:{logic_score}, 素质:{quality_score})")
    print(f"{'='*50}")
    print(f"🎯 个人总分: {total_score}/100")
    print(f"{'='*50}")
    
    # ========== 返回所有结果 ==========
    return {
        "education_score_25": str(education_score),
        "experience_score_30": str(experience_score),
        "skill_score_20": str(skill_score),
        "comprehensive_score_25": str(comprehensive_score),
        "total_score": str(total_score)
    }

def prepare_record_data(state: Dict[str, Any]) -> Dict[str, Any]:
    """准备飞书写入数据"""
    info = state.get("extracted_info", {})
    
    fields = {
        "姓名": info.get("name", "无"),
        "简历链接": info.get("resume_link", "无"),
        "手机号": info.get("phone", "无"),
        "微信": info.get("wechat", "无"),
        "邮箱": info.get("email", "无"),
        "技能特长": info.get("skills", "无"),
        "学历": info.get("education_level", "无"),
        "毕业时间": info.get("graduation_date", "无"),
        "拥有证书": info.get("certificates", "无"),
        
        "教育背景(25分)": state.get("education_score_25", "0"),
        "工作经历(30分)": state.get("experience_score_30", "0"),
        "技能与证书(20分)": state.get("skill_score_20", "0"),
        "个人综合能力(25分)": state.get("comprehensive_score_25", "0"),
        "个人总分": state.get("total_score", "0"),
        
        "岗位适配度": calculate_job_fit(state)
    }
    
    return {"record_data": fields}

def calculate_job_fit(state: Dict[str, Any]) -> str:
    """
    计算岗位适配度（百分比）
    """
    # 使用正确的键名
    skill_score = int(state.get("skill_score_20", 0))
    experience_score = int(state.get("experience_score_30", 0))
    comprehensive_score = int(state.get("comprehensive_score_25", 0))
    
    # 按权重计算
    skill_weight = (skill_score / 20) * 40
    experience_weight = (experience_score / 30) * 30
    soft_skill_weight = (comprehensive_score / 25) * 20
    potential_weight = (comprehensive_score / 25) * 10
    
    total_percent = skill_weight + experience_weight + soft_skill_weight + potential_weight
    
    print(f"【适配度】skill={skill_score}, exp={experience_score}, comp={comprehensive_score} → {total_percent:.0f}%")
    
    return f"{int(total_percent)}%"
