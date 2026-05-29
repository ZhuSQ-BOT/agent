"""
小说大纲生成工具
基于角色信息生成结构化的小说大纲
"""
import os
import json
from datetime import datetime
from typing import Dict, Any, Optional
from langchain.tools import tool
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import HumanMessage, SystemMessage

# 大纲存储目录
OUTLINES_DIR = "assets/outlines"

def _ensure_outlines_dir():
    """确保大纲目录存在"""
    os.makedirs(OUTLINES_DIR, exist_ok=True)

@tool
def generate_outline(outline_request: str) -> str:
    """
    基于角色信息生成小说大纲。
    
    参数:
        outline_request: 大纲请求JSON字符串，格式：
            {
                "character_info": 角色信息（单个或多个）,
                "novel_type": "小说类型（玄幻/都市/悬疑/古言/现代/科幻等）",
                "additional_requirements": "用户的额外要求"
            }
    
    返回:
        生成的大纲JSON字符串，包含：
        - outline_id: 大纲ID
        - main_plot: 主线剧情
        - character_arcs: 角色成长弧线
        - key_events: 关键情节点
        - foreshadowing: 伏笔设置
        - themes: 核心主题
    """
    ctx = request_context.get() or new_context(method="generate_outline")
    
    try:
        _ensure_outlines_dir()
        
        if isinstance(outline_request, str):
            request_data = json.loads(outline_request)
        else:
            request_data = outline_request
        
        # 提取参数
        char_info = request_data.get("character_info", request_data)
        novel_type = request_data.get("novel_type", "通用")
        additional_requirements = request_data.get("additional_requirements", "")
        
        if isinstance(char_info, str):
            chars = json.loads(char_info)
        else:
            chars = char_info
        
        # 确保是列表格式
        if isinstance(chars, dict):
            chars = [chars]
        
        # 调用LLM生成大纲
        client = LLMClient(ctx=ctx)
        
        # 构建提示词
        prompt = f"""你是一位专业的小说大纲设计师。请根据以下角色信息为「{novel_type}」类型小说设计一个完整的大纲。

角色信息：
{json.dumps(chars, ensure_ascii=False, indent=2)}

小说类型：{novel_type}
用户额外要求：{additional_requirements}

请生成一个结构化的小说大纲，包含以下部分：

1. **故事主线**：核心冲突和主要剧情走向
2. **角色成长弧线**：每个主要角色的成长路径
3. **关键情节点**：按时间顺序排列的重要事件（建议8-12个）
4. **伏笔设置**：埋下的伏笔和悬念
5. **核心主题**：小说想要表达的主旨
6. **结局走向**：开放式/悲剧式/大团圆等

请以JSON格式输出大纲：
```json
{{
    "title": "小说标题",
    "genre": "类型",
    "logline": "一句话简介",
    "main_plot": {{
        "premise": "故事背景设定",
        "central_conflict": "核心冲突",
        "resolution": "冲突解决"
    }},
    "character_arcs": [
        {{
            "character_name": "角色名",
            "starting_state": "初始状态",
            "ending_state": "结局状态",
            "transformation": "成长过程"
        }}
    ],
    "key_events": [
        {{
            "chapter_approx": "章节估算",
            "event_name": "事件名称",
            "description": "事件描述",
            "significance": "重要性"
        }}
    ],
    "foreshadowing": [
        {{
            "setup": "伏笔埋设点",
            "payoff": "回收点",
            "description": "伏笔描述"
        }}
    ],
    "themes": ["主题1", "主题2"],
    "ending_type": "结局类型"
}}
```"""
        
        response = client.invoke(
            messages=[
                SystemMessage(content="你是一位专业的小说大纲设计师，擅长根据角色特点设计引人入胜的故事情节。"),
                HumanMessage(content=prompt)
            ],
            model="doubao-seed-2-0-pro-260215",
            temperature=0.8,
            max_completion_tokens=16000
        )
        
        # 提取JSON内容
        outline_text = _get_text_content(response.content)
        
        # 尝试解析JSON
        try:
            # 查找JSON块
            if "```json" in outline_text:
                start = outline_text.find("```json") + 7
                end = outline_text.find("```", start)
                outline_json = json.loads(outline_text[start:end].strip())
            elif "```" in outline_text:
                start = outline_text.find("```") + 3
                end = outline_text.find("```", start)
                outline_json = json.loads(outline_text[start:end].strip())
            else:
                # 尝试直接解析
                outline_json = json.loads(outline_text)
        except json.JSONDecodeError:
            # 如果解析失败，返回原始文本
            outline_id = f"outline_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            return json.dumps({
                "status": "success",
                "outline_id": outline_id,
                "outline_text": outline_text,
                "message": "大纲已生成，请查看outline_text字段"
            }, ensure_ascii=False)
        
        # 保存大纲
        outline_id = f"outline_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        outline_json["outline_id"] = outline_id
        outline_json["created_at"] = datetime.now().isoformat()
        outline_json["novel_type"] = novel_type
        outline_json["characters"] = [c.get("name", "未知") for c in chars]
        
        outline_path = os.path.join(OUTLINES_DIR, f"{outline_id}.json")
        with open(outline_path, "w", encoding="utf-8") as f:
            json.dump(outline_json, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "outline_id": outline_id,
            "outline_path": outline_path,
            "outline": outline_json,
            "message": "大纲生成成功"
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"大纲生成失败: {str(e)}"
        })

@tool
def load_outline(outline_id: str) -> str:
    """
    加载已保存的小说大纲。
    
    参数:
        outline_id: 大纲ID
    
    返回:
        大纲内容
    """
    ctx = request_context.get() or new_context(method="load_outline")
    
    try:
        outline_path = os.path.join(OUTLINES_DIR, f"{outline_id}.json")
        
        if not os.path.exists(outline_path):
            return json.dumps({
                "status": "error",
                "message": f"大纲 {outline_id} 不存在"
            })
        
        with open(outline_path, "r", encoding="utf-8") as f:
            outline = json.load(f)
        
        return json.dumps({
            "status": "success",
            "outline": outline
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"加载失败: {str(e)}"
        })

@tool
def update_outline(outline_id: str, updates: str) -> str:
    """
    更新小说大纲。
    
    参数:
        outline_id: 大纲ID
        updates: 更新的JSON字符串
    
    返回:
        更新结果
    """
    ctx = request_context.get() or new_context(method="update_outline")
    
    try:
        outline_path = os.path.join(OUTLINES_DIR, f"{outline_id}.json")
        
        if not os.path.exists(outline_path):
            return json.dumps({
                "status": "error",
                "message": f"大纲 {outline_id} 不存在"
            })
        
        with open(outline_path, "r", encoding="utf-8") as f:
            outline = json.load(f)
        
        if isinstance(updates, str):
            update_data = json.loads(updates)
        else:
            update_data = updates
        
        # 合并更新
        outline.update(update_data)
        outline["updated_at"] = datetime.now().isoformat()
        
        with open(outline_path, "w", encoding="utf-8") as f:
            json.dump(outline, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "message": "大纲已更新"
        })
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"更新失败: {str(e)}"
        })

@tool
def list_outlines() -> str:
    """
    列出所有已保存的大纲。
    
    返回:
        大纲列表
    """
    ctx = request_context.get() or new_context(method="list_outlines")
    
    try:
        _ensure_outlines_dir()
        
        outlines = []
        for filename in os.listdir(OUTLINES_DIR):
            if filename.endswith(".json"):
                file_path = os.path.join(OUTLINES_DIR, filename)
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    outlines.append({
                        "outline_id": data.get("outline_id"),
                        "title": data.get("title", "未命名"),
                        "genre": data.get("genre", data.get("novel_type", "未知")),
                        "logline": data.get("logline", ""),
                        "characters": data.get("characters", []),
                        "created_at": data.get("created_at")
                    })
        
        outlines.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        
        return json.dumps({
            "status": "success",
            "count": len(outlines),
            "outlines": outlines
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"列表获取失败: {str(e)}"
        })

def _get_text_content(content) -> str:
    """安全获取消息内容"""
    if isinstance(content, str):
        return content.strip()
    elif isinstance(content, list):
        if content and isinstance(content[0], str):
            return " ".join(content).strip()
        else:
            return " ".join(item.get("text", "") for item in content if isinstance(item, dict) and item.get("type") == "text").strip()
    return str(content)
