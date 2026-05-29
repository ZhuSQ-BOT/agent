"""
用户偏好记忆系统
学习并记住用户的创作偏好、问题模式和风格倾向
"""
import os
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from langchain.tools import tool
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context

# 用户记忆存储文件
USER_MEMORY_FILE = "assets/memory/user_preferences.json"
LEARNING_LOG_FILE = "assets/memory/learning_log.json"

def _ensure_memory_dir():
    """确保记忆目录存在"""
    os.makedirs("assets/memory", exist_ok=True)
    _ensure_file(USER_MEMORY_FILE, {"preferences": {}, "style_profile": {}, "updated_at": datetime.now().isoformat()})
    _ensure_file(LEARNING_LOG_FILE, {"interactions": [], "learned_patterns": [], "updated_at": datetime.now().isoformat()})

def _ensure_file(filepath: str, default_data: dict):
    """确保文件存在"""
    if not os.path.exists(filepath):
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(default_data, f, ensure_ascii=False, indent=2)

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

@tool
def save_user_preference(preference_data: str) -> str:
    """
    保存用户偏好信息。
    
    参数:
        preference_data: 偏好数据JSON字符串，格式：
            {
                "category": "偏好类别（如 genre_preference, writing_style, character_tendency 等）",
                "key": "偏好键名",
                "value": "偏好值",
                "confidence": 0-100 置信度,
                "source": "来源说明"
            }
    
    返回:
        保存结果
    """
    ctx = request_context.get() or new_context(method="save_user_preference")
    
    try:
        _ensure_memory_dir()
        
        if isinstance(preference_data, str):
            pref = json.loads(preference_data)
        else:
            pref = preference_data
        
        category = pref.get("category", "general")
        key = pref.get("key", "")
        value = pref.get("value", "")
        confidence = pref.get("confidence", 80)
        source = pref.get("source", "conversation")
        
        if not key:
            return json.dumps({"status": "error", "message": "必须提供偏好键名(key)"})
        
        # 加载现有数据
        with open(USER_MEMORY_FILE, "r", encoding="utf-8") as f:
            memory = json.load(f)
        
        # 更新偏好
        if category not in memory["preferences"]:
            memory["preferences"][category] = {}
        
        # 如果已有该偏好，增加置信度
        if key in memory["preferences"][category]:
            old_confidence = memory["preferences"][category][key].get("confidence", 50)
            memory["preferences"][category][key]["confidence"] = min(100, old_confidence + confidence)
            memory["preferences"][category][key]["updated_count"] = memory["preferences"][category][key].get("updated_count", 1) + 1
        else:
            memory["preferences"][category][key] = {
                "value": value,
                "confidence": confidence,
                "source": source,
                "updated_count": 1,
                "first_seen": datetime.now().isoformat()
            }
        
        memory["preferences"][category][key]["last_seen"] = datetime.now().isoformat()
        memory["preferences"][category][key]["value"] = value
        memory["updated_at"] = datetime.now().isoformat()
        
        with open(USER_MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(memory, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "message": f"已保存偏好：{category}.{key}",
            "confidence": memory["preferences"][category][key]["confidence"]
        })
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"保存偏好失败: {str(e)}"})

@tool
def save_learning_interaction(interaction_data: str) -> str:
    """
    记录学习交互，用于分析用户模式。
    
    参数:
        interaction_data: 交互数据JSON字符串，格式：
            {
                "user_input": "用户输入",
                "agent_response_summary": "Agent响应摘要",
                "interaction_type": "交互类型（question/request/preference_feedback 等）",
                "key_points": ["关键点列表"]
            }
    
    返回:
        记录结果
    """
    ctx = request_context.get() or new_context(method="save_learning_interaction")
    
    try:
        _ensure_memory_dir()
        
        if isinstance(interaction_data, str):
            interaction = json.loads(interaction_data)
        else:
            interaction = interaction_data
        
        with open(LEARNING_LOG_FILE, "r", encoding="utf-8") as f:
            log = json.load(f)
        
        # 添加交互记录
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "user_input": interaction.get("user_input", ""),
            "response_summary": interaction.get("agent_response_summary", ""),
            "interaction_type": interaction.get("interaction_type", "general"),
            "key_points": interaction.get("key_points", [])
        }
        
        log["interactions"].append(log_entry)
        
        # 只保留最近100条记录
        if len(log["interactions"]) > 100:
            log["interactions"] = log["interactions"][-100:]
        
        log["updated_at"] = datetime.now().isoformat()
        
        with open(LEARNING_LOG_FILE, "w", encoding="utf-8") as f:
            json.dump(log, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "message": "交互已记录"
        })
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"记录交互失败: {str(e)}"})

@tool
def load_user_preferences(categories: str = "") -> str:
    """
    加载用户偏好。
    
    参数:
        categories: 偏好的类别，多个用逗号分隔，为空则加载所有
    
    返回:
        用户偏好数据
    """
    ctx = request_context.get() or new_context(method="load_user_preferences")
    
    try:
        _ensure_memory_dir()
        
        with open(USER_MEMORY_FILE, "r", encoding="utf-8") as f:
            memory = json.load(f)
        
        if categories:
            cats = [c.strip() for c in categories.split(",")]
            filtered = {}
            for cat in cats:
                if cat in memory["preferences"]:
                    filtered[cat] = memory["preferences"][cat]
            return json.dumps({
                "status": "success",
                "preferences": filtered,
                "updated_at": memory["updated_at"]
            }, ensure_ascii=False)
        
        return json.dumps({
            "status": "success",
            "preferences": memory["preferences"],
            "style_profile": memory.get("style_profile", {}),
            "updated_at": memory["updated_at"]
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"加载偏好失败: {str(e)}"})

@tool
def get_preference_insights() -> str:
    """
    获取用户偏好洞察，基于历史数据生成分析报告。
    
    返回:
        偏好洞察报告
    """
    ctx = request_context.get() or new_context(method="get_preference_insights")
    
    try:
        _ensure_memory_dir()
        
        with open(USER_MEMORY_FILE, "r", encoding="utf-8") as f:
            memory = json.load(f)
        
        preferences = memory.get("preferences", {})
        
        # 分析偏好
        insights = {
            "genre_preferences": [],
            "character_preferences": [],
            "writing_style_hints": [],
            "interaction_patterns": []
        }
        
        # 提取类型偏好
        if "genre_preference" in preferences:
            for key, data in preferences["genre_preference"].items():
                insights["genre_preferences"].append({
                    "genre": key,
                    "value": data.get("value", ""),
                    "confidence": data.get("confidence", 0)
                })
        
        # 提取角色偏好
        if "character_preference" in preferences:
            for key, data in preferences["character_preference"].items():
                insights["character_preferences"].append({
                    "trait": key,
                    "value": data.get("value", ""),
                    "confidence": data.get("confidence", 0)
                })
        
        # 提取写作风格提示
        if "writing_style" in preferences:
            for key, data in preferences["writing_style"].items():
                insights["writing_style_hints"].append({
                    "aspect": key,
                    "value": data.get("value", ""),
                    "confidence": data.get("confidence", 0)
                })
        
        # 计算总置信度
        total_confidence = 0
        count = 0
        for category in preferences.values():
            for data in category.values():
                total_confidence += data.get("confidence", 0)
                count += 1
        
        avg_confidence = total_confidence / count if count > 0 else 0
        
        return json.dumps({
            "status": "success",
            "insights": insights,
            "preference_count": count,
            "average_confidence": round(avg_confidence, 1),
            "updated_at": memory.get("updated_at"),
            "summary": f"已学习 {count} 个偏好项，平均置信度 {round(avg_confidence, 1)}%"
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"获取洞察失败: {str(e)}"})

@tool
def update_style_profile(style_data: str) -> str:
    """
    更新用户风格画像。
    
    参数:
        style_data: 风格数据JSON字符串，格式：
            {
                "tone": "文风基调",
                "pacing": "节奏偏好",
                "dialogue_ratio": "对话比重",
                "description_style": "描写风格",
                "emotion_level": "情感浓度",
                "complexity": "复杂程度"
            }
    
    返回:
        更新结果
    """
    ctx = request_context.get() or new_context(method="update_style_profile")
    
    try:
        _ensure_memory_dir()
        
        if isinstance(style_data, str):
            style = json.loads(style_data)
        else:
            style = style_data
        
        with open(USER_MEMORY_FILE, "r", encoding="utf-8") as f:
            memory = json.load(f)
        
        if "style_profile" not in memory:
            memory["style_profile"] = {}
        
        memory["style_profile"].update(style)
        memory["style_profile"]["last_updated"] = datetime.now().isoformat()
        memory["updated_at"] = datetime.now().isoformat()
        
        with open(USER_MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(memory, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "message": "风格画像已更新"
        })
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"更新风格画像失败: {str(e)}"})

@tool
def infer_preferences_from_context(context_summary: str) -> str:
    """
    从当前对话上下文中推断用户偏好。
    
    参数:
        context_summary: 对话上下文摘要
    
    返回:
        推断的偏好列表
    """
    ctx = request_context.get() or new_context(method="infer_preferences_from_context")
    
    try:
        _ensure_memory_dir()
        
        from coze_coding_dev_sdk import LLMClient
        from langchain_core.messages import HumanMessage, SystemMessage
        
        client = LLMClient(ctx=ctx)
        
        # 加载现有偏好
        with open(USER_MEMORY_FILE, "r", encoding="utf-8") as f:
            existing = json.load(f)
        
        prompt = f"""分析以下对话内容，提取用户的创作偏好和风格倾向。

对话上下文：
{context_summary}

已知偏好：
{json.dumps(existing.get("preferences", {}), ensure_ascii=False, indent=2)}

请输出JSON格式的偏好推断：
```json
{{
    "inferred_preferences": [
        {{
            "category": "偏好类别",
            "key": "偏好键名",
            "value": "推断的值",
            "confidence": 0-100,
            "reasoning": "推断依据"
        }}
    ],
    "style_summary": "用户风格总结"
}}
```"""
        
        response = client.invoke(
            messages=[
                SystemMessage(content="你是一个用户偏好分析专家，善于从对话中推断用户的真实偏好。"),
                HumanMessage(content=prompt)
            ],
            model="doubao-seed-2-0-pro-260215",
            temperature=0.5,
            max_completion_tokens=4000
        )
        
        result_text = _get_text_content(response.content)
        
        try:
            if "```json" in result_text:
                start = result_text.find("```json") + 7
                end = result_text.find("```", start)
                result = json.loads(result_text[start:end].strip())
            else:
                result = {"status": "success", "raw_result": result_text}
        except json.JSONDecodeError:
            result = {"status": "success", "raw_result": result_text}
        
        # 自动保存高置信度偏好
        if "inferred_preferences" in result:
            for pref in result["inferred_preferences"]:
                if isinstance(pref, dict) and pref.get("confidence", 0) >= 70:
                    save_user_preference.invoke(json.dumps(pref))
        
        return json.dumps(result, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"推断偏好失败: {str(e)}"})

@tool
def get_recent_interactions(limit: int = 10) -> str:
    """
    获取最近的交互记录。
    
    参数:
        limit: 返回条数限制
    
    返回:
        最近交互记录
    """
    ctx = request_context.get() or new_context(method="get_recent_interactions")
    
    try:
        _ensure_memory_dir()
        
        with open(LEARNING_LOG_FILE, "r", encoding="utf-8") as f:
            log = json.load(f)
        
        interactions = log.get("interactions", [])[-limit:]
        
        return json.dumps({
            "status": "success",
            "interactions": interactions,
            "total_count": len(log.get("interactions", []))
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"获取交互记录失败: {str(e)}"})

@tool
def clear_preferences() -> str:
    """
    清除所有用户偏好记录（谨慎使用）。
    
    返回:
        清除结果
    """
    ctx = request_context.get() or new_context(method="clear_preferences")
    
    try:
        _ensure_memory_dir()
        
        # 重置文件
        with open(USER_MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "preferences": {},
                "style_profile": {},
                "updated_at": datetime.now().isoformat()
            }, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "message": "用户偏好已清除"
        })
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"清除偏好失败: {str(e)}"})
