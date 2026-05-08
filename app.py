# app.py - FastAPI 版本（使用 HTMLResponse，不需要模板）
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from workflow import create_workflow, RecruitmentState
import os
import tempfile
from typing import Optional

app = FastAPI(title="简历处理系统", description="AI工程研发实习项目")

# 上传文件保存目录
UPLOAD_FOLDER = tempfile.gettempdir()
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB限制

# 读取 HTML 文件内容
def get_html_content():
    html_path = os.path.join("templates", "index.html")
    try:
        with open(html_path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        # 如果文件不存在，返回一个简单的 HTML
        return """
        <!DOCTYPE html>
        <html>
        <head><title>简历评估系统</title></head>
        <body>
            <h1>简历评估系统</h1>
            <p>请确保 templates/index.html 文件存在</p>
        </body>
        </html>
        """

@app.get("/", response_class=HTMLResponse)
async def index():
    """主页 - 返回HTML页面"""
    return HTMLResponse(content=get_html_content())

@app.post("/process_resume")
async def process_resume(
    app_id: str = Form(...),
    app_secret: str = Form(...),
    table_name: str = Form("简历库"),
    table_mode: Optional[str] = Form(None),
    table_url: str = Form(""),
    resume_url: str = Form(""),
    resume_file: UploadFile = File(...)
):
    """处理简历的API"""
    
    # 验证文件大小
    file_content = await resume_file.read()
    if len(file_content) > MAX_CONTENT_LENGTH:
        raise HTTPException(status_code=400, detail="文件大小超过16MB限制")
    
    # 保存上传的文件
    file_path = None
    if resume_file and resume_file.filename:
        filename = resume_file.filename
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        with open(file_path, "wb") as f:
            f.write(file_content)
    else:
        raise HTTPException(status_code=400, detail="请上传简历文件")
    
    try:
        # 构建工作流初始状态
        initial_state: RecruitmentState = {
            "app_id": app_id,
            "app_secret": app_secret,
            "table_name": table_name,
            "file_path": file_path,
            "resume_url": resume_url,
        }
        
        # 处理表格模式
        if table_mode == "use_existing":
            if not table_url:
                raise HTTPException(status_code=400, detail="使用已有表格时，请提供表格地址")
            initial_state["table_url"] = table_url
            initial_state["table_mode"] = "use_existing"
        else:
            initial_state["table_mode"] = "create_new"
        
        # 执行工作流
        workflow = create_workflow()
        result = workflow.invoke(initial_state)
        
        # 检查工作流是否出错
        if result.get("error"):
            raise HTTPException(status_code=500, detail=result.get("error"))
        
        # 返回成功结果
        return {
            "success": True,
            "data": {
                "total_score": result.get("total_score", "0"),
                "education_score": result.get("education_score_25", "0"),
                "experience_score": result.get("experience_score_30", "0"),
                "skill_score": result.get("skill_score_20", "0"),
                "comprehensive_score": result.get("comprehensive_score_25", "0"),
                "app_url": result.get("app_url", ""),
                "record_id": result.get("record_id", ""),
                "extracted_info": result.get("extracted_info", {})
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        # 清理临时文件
        if file_path and os.path.exists(file_path):
            os.remove(file_path)


@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {"status": "ok", "service": "resume_processor"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=5000,
        reload=True
    )