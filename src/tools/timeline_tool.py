"""
故事时间线管理工具
管理角色的出场时间、故事进度和情节发展
"""
import os
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from langchain.tools import tool
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context

# 时间线存储
TIMELINE_FILE = "assets/stories/timeline.json"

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

def _ensure_timeline_file():
    """确保时间线文件存在"""
    os.makedirs("assets/stories", exist_ok=True)
    if not os.path.exists(TIMELINE_FILE):
        with open(TIMELINE_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "story_start": None,
                "current_position": None,
                "chapters": [],
                "character_appearances": [],
                "events": [],
                "updated_at": datetime.now().isoformat()
            }, f, ensure_ascii=False, indent=2)

@tool
def init_timeline(timeline_data: str) -> str:
    """
    初始化故事时间线。
    
    参数:
        timeline_data: 时间线初始化数据JSON字符串，格式：
            {
                "story_start": "故事开始时间（如：林墨19岁春，承平二十三年）",
                "story_title": "小说标题",
                "outline_id": "关联大纲ID（可选）",
                "initial_position": "初始进度描述"
            }
    
    返回:
        初始化结果
    """
    ctx = request_context.get() or new_context(method="init_timeline")
    
    try:
        _ensure_timeline_file()
        
        if isinstance(timeline_data, str):
            data = json.loads(timeline_data)
        else:
            data = timeline_data
        
        timeline = {
            "story_start": data.get("story_start", ""),
            "story_title": data.get("story_title", "未命名小说"),
            "outline_id": data.get("outline_id"),
            "current_position": data.get("initial_position", data.get("story_start", "")),
            "chapters": [],
            "character_appearances": [],
            "events": [],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        with open(TIMELINE_FILE, "w", encoding="utf-8") as f:
            json.dump(timeline, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "message": "时间线已初始化",
            "timeline": timeline
        })
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"初始化失败: {str(e)}"})

@tool
def update_timeline_progress(progress_data: str) -> str:
    """
    更新故事进度。
    
    参数:
        progress_data: 进度更新数据JSON字符串，格式：
            {
                "current_position": "当前故事时间点",
                "chapter_number": 章节号,
                "chapter_title": "章节标题",
                "chapter_summary": "章节摘要"
            }
    
    返回:
        更新结果
    """
    ctx = request_context.get() or new_context(method="update_timeline_progress")
    
    try:
        _ensure_timeline_file()
        
        if isinstance(progress_data, str):
            data = json.loads(progress_data)
        else:
            data = progress_data
        
        with open(TIMELINE_FILE, "r", encoding="utf-8") as f:
            timeline = json.load(f)
        
        # 更新当前进度
        timeline["current_position"] = data.get("current_position", timeline["current_position"])
        timeline["updated_at"] = datetime.now().isoformat()
        
        # 添加章节记录
        chapter = {
            "chapter_number": data.get("chapter_number"),
            "chapter_title": data.get("chapter_title", ""),
            "chapter_summary": data.get("chapter_summary", ""),
            "added_at": datetime.now().isoformat()
        }
        timeline["chapters"].append(chapter)
        
        with open(TIMELINE_FILE, "w", encoding="utf-8") as f:
            json.dump(timeline, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "message": f"进度已更新到：{timeline['current_position']}",
            "chapter_count": len(timeline["chapters"])
        })
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"更新失败: {str(e)}"})

@tool
def add_character_appearance(appearance_data: str) -> str:
    """
    记录角色出场。
    
    参数:
        appearance_data: 出场记录JSON字符串，格式：
            {
                "character_id": "角色ID",
                "character_name": "角色名称",
                "appearance_time": "出场时间点（如：林墨21岁冬，承平二十五年）",
                "appearance_context": "出场场景描述",
                "appearance_type": "出场方式（首次/回归/提及）",
                "chapter_number": "所在章节"
            }
    
    返回:
        记录结果
    """
    ctx = request_context.get() or new_context(method="add_character_appearance")
    
    try:
        _ensure_timeline_file()
        
        if isinstance(appearance_data, str):
            data = json.loads(appearance_data)
        else:
            data = appearance_data
        
        with open(TIMELINE_FILE, "r", encoding="utf-8") as f:
            timeline = json.load(f)
        
        # 检查是否首次出场
        existing = [a for a in timeline["character_appearances"] 
                   if a.get("character_name") == data.get("character_name")]
        appearance_type = data.get("appearance_type", "首次" if not existing else "出场")
        
        appearance = {
            "character_id": data.get("character_id"),
            "character_name": data.get("character_name"),
            "appearance_time": data.get("appearance_time"),
            "appearance_context": data.get("appearance_context", ""),
            "appearance_type": appearance_type,
            "chapter_number": data.get("chapter_number"),
            "recorded_at": datetime.now().isoformat()
        }
        
        timeline["character_appearances"].append(appearance)
        timeline["updated_at"] = datetime.now().isoformat()
        
        with open(TIMELINE_FILE, "w", encoding="utf-8") as f:
            json.dump(timeline, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "message": f"角色「{data.get('character_name')}」出场已记录",
            "appearance_type": appearance_type
        })
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"记录失败: {str(e)}"})

@tool
def add_timeline_event(event_data: str) -> str:
    """
    添加时间线事件。
    
    参数:
        event_data: 事件数据JSON字符串，格式：
            {
                "event_name": "事件名称",
                "event_time": "事件发生时间",
                "event_description": "事件描述",
                "related_characters": ["相关角色"],
                "chapter_number": "所在章节",
                "event_type": "事件类型（主线/支线/伏笔）"
            }
    
    返回:
        添加结果
    """
    ctx = request_context.get() or new_context(method="add_timeline_event")
    
    try:
        _ensure_timeline_file()
        
        if isinstance(event_data, str):
            data = json.loads(event_data)
        else:
            data = event_data
        
        with open(TIMELINE_FILE, "w", encoding="utf-8") as f:
            timeline = json.load(f)
        
        event = {
            "event_name": data.get("event_name"),
            "event_time": data.get("event_time"),
            "event_description": data.get("event_description", ""),
            "related_characters": data.get("related_characters", []),
            "chapter_number": data.get("chapter_number"),
            "event_type": data.get("event_type", "主线"),
            "recorded_at": datetime.now().isoformat()
        }
        
        timeline["events"].append(event)
        timeline["updated_at"] = datetime.now().isoformat()
        
        with open(TIMELINE_FILE, "w", encoding="utf-8") as f:
            json.dump(timeline, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "message": f"事件「{data.get('event_name')}」已记录"
        })
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"添加失败: {str(e)}"})

@tool
def get_timeline_summary() -> str:
    """
    获取时间线摘要。
    
    返回:
        时间线概览
    """
    ctx = request_context.get() or new_context(method="get_timeline_summary")
    
    try:
        _ensure_timeline_file()
        
        with open(TIMELINE_FILE, "r", encoding="utf-8") as f:
            timeline = json.load(f)
        
        # 统计
        character_first_appearances = [
            a for a in timeline["character_appearances"] 
            if a.get("appearance_type") == "首次"
        ]
        
        main_events = [e for e in timeline["events"] if e.get("event_type") == "主线"]
        foreshadowing_events = [e for e in timeline["events"] if e.get("event_type") == "伏笔"]
        
        return json.dumps({
            "status": "success",
            "story_title": timeline.get("story_title"),
            "story_start": timeline.get("story_start"),
            "current_position": timeline.get("current_position"),
            "chapter_count": len(timeline.get("chapters", [])),
            "character_count": len(character_first_appearances),
            "event_count": {
                "total": len(timeline.get("events", [])),
                "main": len(main_events),
                "foreshadowing": len(foreshadowing_events)
            },
            "recent_chapters": timeline.get("chapters", [])[-3:],
            "updated_at": timeline.get("updated_at")
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"获取失败: {str(e)}"})

@tool
def get_character_appearance_time(character_name: str) -> str:
    """
    获取角色出场时间。
    
    参数:
        character_name: 角色名称
    
    返回:
        出场时间信息
    """
    ctx = request_context.get() or new_context(method="get_character_appearance_time")
    
    try:
        _ensure_timeline_file()
        
        with open(TIMELINE_FILE, "r", encoding="utf-8") as f:
            timeline = json.load(f)
        
        appearances = [
            a for a in timeline["character_appearances"]
            if character_name in a.get("character_name", "")
        ]
        
        if not appearances:
            return json.dumps({
                "status": "not_found",
                "message": f"未找到角色「{character_name}」的出场记录"
            })
        
        first = appearances[0]
        
        return json.dumps({
            "status": "success",
            "character_name": character_name,
            "first_appearance": {
                "time": first.get("appearance_time"),
                "context": first.get("appearance_context"),
                "chapter": first.get("chapter_number")
            },
            "all_appearances_count": len(appearances),
            "current_position": timeline.get("current_position")
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"查询失败: {str(e)}"})

@tool
def suggest_new_character_timing(suggestion_request: str) -> str:
    """
    建议新角色出场时机。
    
    参数:
        suggestion_request: 建议请求JSON字符串，格式：
            {
                "new_character_info": "新角色信息",
                "story_context": "当前故事进度"
            }
    
    返回:
        出场时机建议
    """
    ctx = request_context.get() or new_context(method="suggest_new_character_timing")
    
    try:
        _ensure_timeline_file()
        
        if isinstance(suggestion_request, str):
            request_data = json.loads(suggestion_request)
        else:
            request_data = suggestion_request
        
        new_character_info = request_data.get("new_character_info", "")
        story_context = request_data.get("story_context", "")
        
        with open(TIMELINE_FILE, "r", encoding="utf-8") as f:
            timeline = json.load(f)
        
        from coze_coding_dev_sdk import LLMClient
        from langchain_core.messages import HumanMessage, SystemMessage
        
        client = LLMClient(ctx=ctx)
        
        prompt = f"""请为新角色分析最佳出场时机。

新角色信息：{new_character_info}

当前故事进度：{timeline.get('current_position')}
故事时间起点：{timeline.get('story_start')}
已完成章节：{len(timeline.get('chapters', []))}
已有角色出场：{', '.join([a.get('character_name') for a in timeline.get('character_appearances', [])])}

请分析并给出JSON格式的建议：
```json
{{
    "recommended_chapter": "推荐出场章节",
    "recommended_timing": "推荐时间点",
    "reasoning": "推荐理由",
    "story_hooks": ["可用作出场契机的情节"],
    "alternative_timings": [
        {{"timing": "备选时机", "pros": "优点", "cons": "缺点"}}
    ]
}}
```"""
        
        response = client.invoke(
            messages=[
                SystemMessage(content="你是一位专业的小说架构师，擅长角色出场时机的设计。"),
                HumanMessage(content=prompt)
            ],
            model="doubao-seed-2-0-pro-260215",
            temperature=0.7,
            max_completion_tokens=4000
        )
        
        result_text = _get_text_content(response.content)
        
        try:
            if "```json" in result_text:
                start = result_text.find("```json") + 7
                end = result_text.find("```", start)
                suggestion = json.loads(result_text[start:end].strip())
            else:
                suggestion = {"status": "success", "raw_result": result_text}
        except json.JSONDecodeError:
            suggestion = {"status": "success", "raw_result": result_text}
        
        suggestion["current_story_position"] = timeline.get("current_position")
        
        return json.dumps(suggestion, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"建议失败: {str(e)}"})

@tool
def reset_timeline() -> str:
    """
    重置时间线（谨慎使用）。
    
    返回:
        重置结果
    """
    ctx = request_context.get() or new_context(method="reset_timeline")
    
    try:
        _ensure_timeline_file()
        
        with open(TIMELINE_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "story_start": None,
                "current_position": None,
                "chapters": [],
                "character_appearances": [],
                "events": [],
                "updated_at": datetime.now().isoformat()
            }, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "message": "时间线已重置"
        })
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"重置失败: {str(e)}"})
