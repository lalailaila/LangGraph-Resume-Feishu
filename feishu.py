def get_tenant_access_token(state):
    """获取飞书token"""
    import requests
    
    app_id = state.get("app_id")
    app_secret = state.get("app_secret")
    
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    response = requests.post(url, json={"app_id": app_id, "app_secret": app_secret})
    result = response.json()
    
    if result.get("code") != 0:
        return {"error": result.get("msg")}
    
    token = result.get("tenant_access_token")
    
    # ✅ 确保返回了正确的字典
    if token:
        return {"tenant_access_token": token}
    else:
        return {"error": "获取 token 失败"}

def create_bitable_app(state):
    import requests
    
    # 获取并校验
    tenant_token = state.get("tenant_access_token")
    if not tenant_token:
        return {"error": "缺少 tenant_access_token"}
    
    url = "https://open.feishu.cn/open-apis/bitable/v1/apps"
    headers = {
        "Authorization": f"Bearer {tenant_token}",
        "Content-Type": "application/json"
    }
    body = {"name": state.get("table_name", "一篇新的多维表格")}
    
    response = requests.post(url, headers=headers, json=body)
    result = response.json()
    
    if result.get("code") == 0:
        app_token = result["data"]["app"]["app_token"]
        app_url = result["data"]["app"]["url"]
        default_table_id = result["data"]["app"]["default_table_id"]
        
        # ✅ 关键：显式返回 tenant_access_token
        return {
            "app_token": app_token,
            "app_url": app_url,
            "default_table_id": default_table_id,
            "tenant_access_token": tenant_token  # ← 加上这行
        }
    else:
        return {"error": result.get("msg")}

def xinzengshujubiao(state):
    import requests
    
    # ✅ 安全读取，避免 KeyError
    app_token = state.get("app_token")
    tenant_token = state.get("tenant_access_token")
    
    # ✅ 参数校验
    if not app_token:
        return {"error": "缺少 app_token，请检查 create_app 节点是否正常执行"}
    
    if not tenant_token:
        return {"error": "缺少 tenant_access_token，请检查 get_token 节点是否正常执行"}
    
    # 使用本地变量构建 URL 和 headers
    url = f'https://open.feishu.cn/open-apis/bitable/v1/apps/{app_token}/tables'
    
    headers = {
        "Authorization": f"Bearer {tenant_token}",
        "Content-Type": "application/json"
    }
    
    body = {
        "table": {
            "name": "候选人简历评估表",
            "fields": [
                {"field_name": "序号", "type": 1005},
                {"field_name": "姓名", "type": 1},
                {"field_name": "简历链接", "type": 1},
                {"field_name": "手机号", "type": 1},
                {"field_name": "微信", "type": 1},
                {"field_name": "邮箱", "type": 1},
                {"field_name": "技能特长", "type": 1},
                {"field_name": "学历", "type": 1},
                {"field_name": "毕业时间", "type": 1},
                {"field_name": "拥有证书", "type": 1},
                {"field_name": "教育背景(25分)", "type": 1},
                {"field_name": "工作经历(30分)", "type": 1},
                {"field_name": "技能与证书(20分)", "type": 1},
                {"field_name": "个人综合能力(25分)", "type": 1},
                {"field_name": "岗位适配度", "type": 1},
                {"field_name": "个人总分", "type": 1}
            ]
        }
    }
    
    try:
        response = requests.post(url, headers=headers, json=body, timeout=30)
        result = response.json()
        
        if result.get("code") == 0:
            table_id = result["data"]["table_id"]
            return {"table_id": table_id}
        else:
            return {"error": f"创建表格失败: {result.get('msg')}"}
            
    except requests.exceptions.RequestException as e:
        return {"error": f"网络请求失败: {str(e)}"}
    except Exception as e:
        return {"error": f"未知错误: {str(e)}"}

def shanchushujubiao(state):
    import requests
    
    print("【调试】进入 shanchushujubiao")
    print(f"【调试】state keys: {list(state.keys())}")
    
    # 检查必要参数
    required_fields = ["app_token", "default_table_id", "tenant_access_token"]
    for field in required_fields:
        if field not in state:
            print(f"【调试】缺少参数: {field}")
            return {"error": f"缺少必要参数: {field}"}
    
    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{state['app_token']}/tables/{state['default_table_id']}"
    
    headers = {
        "Authorization": f"Bearer {state['tenant_access_token']}",
        "Content-Type": "application/json"
    }
    
    response = requests.delete(url, headers=headers)
    result = response.json()
    
    print(f"【调试】API 响应 code: {result.get('code')}")
    
    if result.get("code") != 0:
        print(f"【调试】返回错误")
        return {"error": result.get("msg")}
    
    print("【调试】返回成功")
    return {"success": True}

def xinznegjilu(state):
    import requests
    url=f'https://open.feishu.cn/open-apis/bitable/v1/apps/{state["app_token"]}/tables/{state["table_id"]}/records'
    headers = {
        "Authorization": f"Bearer {state['tenant_access_token']}",
        "Content-Type": "application/json"
    }
    body = {
        "fields": state.get("record_data", {})  # record_data 是一个字典
    }
    response = requests.post(url,headers=headers,json=body)
    result=response.json()
    if result.get("code") != 0:
        return {"error": result.get("msg")}
    return {"success": True} 
    
def shenqingquanxian(state):
    import requests
    url=f'https://open.feishu.cn/open-apis/drive/v1/permissions/{state["app_token"]}/public'
    headers = {
        "Authorization": f"Bearer {state['tenant_access_token']}",
        "Content-Type": "application/json"
    }
    params={
        "type":"bitable"
    }
    body = {
    "external_access": True,
    "security_entity": "anyone_can_view",
    "comment_entity": "anyone_can_view",
    "share_entity": "anyone",
    "link_share_entity": "anyone_editable",
    "invite_external": True
    }
    response = requests.patch(url,params=params,json=body,headers=headers)
    result=response.json()
    if result.get("code") != 0:
        return {"error": result.get("msg")}
    return {"success": True} 