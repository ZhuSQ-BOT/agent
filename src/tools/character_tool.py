"""
角色信息管理工具
提供角色档案的保存、加载、更新功能
"""
import os
import json
import uuid
from datetime import datetime
from typing import Optional, Dict, Any
from langchain.tools import tool
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context

# 角色存储根目录
CHARACTERS_DIR = "assets/characters"

def _ensure_characters_dir():
    """确保角色目录存在"""
    os.makedirs(CHARACTERS_DIR, exist_ok=True)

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
def save_character(character_data: str) -> str:
    """
    保存角色档案到本地文件。
    
    参数:
        character_data: 角色信息JSON字符串，必须包含以下字段：
            - name: 角色姓名
            - basic_info: 基本信息对象
            - personality: 性格信息对象
            - destiny: 命运信息对象
            - summary: 角色概要
    
    返回:
        保存成功返回角色ID和文件路径，失败返回错误信息
    """
    ctx = request_context.get() or new_context(method="save_character")
    
    try:
        _ensure_characters_dir()
        
        # 解析角色数据
        if isinstance(character_data, str):
            char_dict = json.loads(character_data)
        else:
            char_dict = character_data
        
        # 生成或使用现有ID
        char_id = char_dict.get("id")
        if not char_id:
            char_id = f"char_{uuid.uuid4().hex[:8]}"
            char_dict["id"] = char_id
        
        # 添加时间戳
        char_dict["created_at"] = datetime.now().isoformat()
        char_dict["updated_at"] = datetime.now().isoformat()
        
        # 保存详细档案
        detail_path = os.path.join(CHARACTERS_DIR, f"{char_id}_detail.json")
        with open(detail_path, "w", encoding="utf-8") as f:
            json.dump(char_dict, f, ensure_ascii=False, indent=2)
        
        # 生成并保存概要
        summary = {
            "id": char_id,
            "name": char_dict.get("name", "未命名"),
            "summary": char_dict.get("summary", ""),
            "core_traits": _extract_core_traits(char_dict),
            "updated_at": char_dict["updated_at"]
        }
        summary_path = os.path.join(CHARACTERS_DIR, f"{char_id}_summary.json")
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "character_id": char_id,
            "detail_path": detail_path,
            "summary_path": summary_path,
            "message": f"角色「{char_dict.get('name')}」已保存"
        }, ensure_ascii=False)
        
    except json.JSONDecodeError as e:
        return json.dumps({"status": "error", "message": f"JSON解析失败: {str(e)}"})
    except Exception as e:
        return json.dumps({"status": "error", "message": f"保存失败: {str(e)}"})

def _extract_core_traits(char_dict: Dict[str, Any]) -> list:
    """提取核心特质"""
    traits = []
    personality = char_dict.get("personality", {})
    
    if personality.get("mbti"):
        traits.append(f"MBTI: {personality['mbti']}")
    if personality.get("big_five"):
        traits.append(f"大五: {personality['big_five']}")
    
    # 从自定义性格描述中提取关键词
    custom = personality.get("custom", "")
    if custom:
        traits.append(custom[:50])
    
    return traits[:3]  # 最多3个核心特质

@tool
def load_character(character_id: str, detail: bool = True) -> str:
    """
    从本地文件加载角色信息。
    
    参数:
        character_id: 角色ID
        detail: 是否加载详细信息，False则只加载概要
    
    返回:
        角色信息JSON字符串
    """
    ctx = request_context.get() or new_context(method="load_character")
    
    try:
        if detail:
            file_path = os.path.join(CHARACTERS_DIR, f"{character_id}_detail.json")
        else:
            file_path = os.path.join(CHARACTERS_DIR, f"{character_id}_summary.json")
        
        if not os.path.exists(file_path):
            return json.dumps({"status": "error", "message": f"角色 {character_id} 不存在"})
        
        with open(file_path, "r", encoding="utf-8") as f:
            char_data = json.load(f)
        
        return json.dumps({
            "status": "success",
            "data": char_data
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"加载失败: {str(e)}"})

@tool
def list_characters() -> str:
    """
    列出所有已保存的角色概要。
    
    返回:
        角色列表JSON字符串
    """
    ctx = request_context.get() or new_context(method="list_characters")
    
    try:
        _ensure_characters_dir()
        
        characters = []
        for filename in os.listdir(CHARACTERS_DIR):
            if filename.endswith("_summary.json"):
                file_path = os.path.join(CHARACTERS_DIR, filename)
                with open(file_path, "r", encoding="utf-8") as f:
                    char_data = json.load(f)
                    characters.append({
                        "id": char_data.get("id"),
                        "name": char_data.get("name"),
                        "summary": char_data.get("summary", ""),
                        "core_traits": char_data.get("core_traits", []),
                        "updated_at": char_data.get("updated_at")
                    })
        
        characters.sort(key=lambda x: x.get("updated_at", ""), reverse=True)
        
        return json.dumps({
            "status": "success",
            "count": len(characters),
            "characters": characters
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"列表获取失败: {str(e)}"})

@tool
def delete_character(character_id: str) -> str:
    """
    删除角色档案。
    
    参数:
        character_id: 角色ID
    
    返回:
        删除结果
    """
    ctx = request_context.get() or new_context(method="delete_character")
    
    try:
        # 删除详细档案
        detail_path = os.path.join(CHARACTERS_DIR, f"{character_id}_detail.json")
        summary_path = os.path.join(CHARACTERS_DIR, f"{character_id}_summary.json")
        
        deleted = []
        if os.path.exists(detail_path):
            os.remove(detail_path)
            deleted.append("detail")
        if os.path.exists(summary_path):
            os.remove(summary_path)
            deleted.append("summary")
        
        if deleted:
            return json.dumps({
                "status": "success",
                "message": f"已删除角色 {character_id} 的 {', '.join(deleted)} 文件"
            })
        else:
            return json.dumps({
                "status": "error",
                "message": f"角色 {character_id} 不存在"
            })
            
    except Exception as e:
        return json.dumps({"status": "error", "message": f"删除失败: {str(e)}"})
