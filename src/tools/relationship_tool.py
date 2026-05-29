"""
角色关系管理工具
处理多角色间关系的存储、分析和查询
"""
import os
import json
from datetime import datetime
from typing import Optional, List, Dict, Any
from langchain.tools import tool
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context

# 关系存储文件
RELATIONSHIPS_FILE = "assets/characters/relationships.json"

def _ensure_relationships_file():
    """确保关系文件存在"""
    os.makedirs(os.path.dirname(RELATIONSHIPS_FILE), exist_ok=True)
    if not os.path.exists(RELATIONSHIPS_FILE):
        with open(RELATIONSHIPS_FILE, "w", encoding="utf-8") as f:
            json.dump({"relationships": [], "updated_at": datetime.now().isoformat()}, f, ensure_ascii=False)

@tool
def save_relationships(relationships_data: str) -> str:
    """
    保存角色关系网络。
    
    参数:
        relationships_data: 关系数据JSON字符串，格式：
            {
                "relationships": [
                    {
                        "from": "角色A",
                        "to": "角色B",
                        "type": "关系类型(朋友/恋人/敌人等)",
                        "strength": 1-100,
                        "description": "关系描述",
                        "bazi_analysis": "八字分析结果（可选）",
                        "personality_analysis": "性格契合分析（可选）"
                    }
                ]
            }
    
    返回:
        保存结果
    """
    ctx = request_context.get() or new_context(method="save_relationships")
    
    try:
        _ensure_relationships_file()
        
        if isinstance(relationships_data, str):
            data = json.loads(relationships_data)
        else:
            data = relationships_data
        
        relationships = data.get("relationships", [])
        
        # 验证关系数据
        for rel in relationships:
            if not rel.get("from") or not rel.get("to"):
                return json.dumps({
                    "status": "error",
                    "message": "关系数据必须包含 from 和 to 字段"
                })
            if not rel.get("type"):
                rel["type"] = "未定义"
            if not rel.get("strength"):
                rel["strength"] = 50
        
        # 保存到文件
        save_data = {
            "relationships": relationships,
            "updated_at": datetime.now().isoformat()
        }
        
        with open(RELATIONSHIPS_FILE, "w", encoding="utf-8") as f:
            json.dump(save_data, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "message": f"已保存 {len(relationships)} 条角色关系",
            "count": len(relationships)
        }, ensure_ascii=False)
        
    except json.JSONDecodeError as e:
        return json.dumps({"status": "error", "message": f"JSON解析失败: {str(e)}"})
    except Exception as e:
        return json.dumps({"status": "error", "message": f"保存失败: {str(e)}"})

@tool
def load_relationships() -> str:
    """
    加载所有角色关系。
    
    返回:
        角色关系网络JSON字符串
    """
    ctx = request_context.get() or new_context(method="load_relationships")
    
    try:
        if not os.path.exists(RELATIONSHIPS_FILE):
            return json.dumps({
                "status": "success",
                "relationships": [],
                "message": "暂无角色关系数据"
            })
        
        with open(RELATIONSHIPS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        return json.dumps({
            "status": "success",
            "relationships": data.get("relationships", []),
            "updated_at": data.get("updated_at")
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"加载失败: {str(e)}"})

@tool
def add_relationship(relationship_request: str) -> str:
    """
    添加单个角色关系。
    
    参数:
        relationship_request: 关系添加请求JSON字符串，格式：
            {
                "from_char": "角色A名称",
                "to_char": "角色B名称",
                "rel_type": "关系类型",
                "strength": 关系强度 1-100,
                "description": "关系描述"
            }
    
    返回:
        添加结果
    """
    ctx = request_context.get() or new_context(method="add_relationship")
    
    try:
        _ensure_relationships_file()
        
        if isinstance(relationship_request, str):
            request_data = json.loads(relationship_request)
        else:
            request_data = relationship_request
        
        # 提取参数
        from_char = request_data.get("from_char", "")
        to_char = request_data.get("to_char", "")
        rel_type = request_data.get("rel_type", "未定义")
        strength = request_data.get("strength", 50)
        description = request_data.get("description", "")
        
        with open(RELATIONSHIPS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        relationships = data.get("relationships", [])
        
        # 检查是否已存在关系
        for rel in relationships:
            if rel.get("from") == from_char and rel.get("to") == to_char:
                # 更新现有关系
                rel["type"] = rel_type
                rel["strength"] = strength
                rel["description"] = description
                rel["updated_at"] = datetime.now().isoformat()
                
                with open(RELATIONSHIPS_FILE, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                
                return json.dumps({
                    "status": "success",
                    "message": f"已更新「{from_char}」与「{to_char}」的关系"
                })
        
        # 添加新关系
        relationships.append({
            "from": from_char,
            "to": to_char,
            "type": rel_type,
            "strength": strength,
            "description": description,
            "created_at": datetime.now().isoformat()
        })
        
        data["relationships"] = relationships
        data["updated_at"] = datetime.now().isoformat()
        
        with open(RELATIONSHIPS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "message": f"已添加「{from_char}」与「{to_char}」的关系"
        })
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"添加失败: {str(e)}"})

@tool
def get_character_relationships(character_name: str) -> str:
    """
    获取某个角色的所有关系。
    
    参数:
        character_name: 角色名称
    
    返回:
        该角色的关系列表
    """
    ctx = request_context.get() or new_context(method="get_character_relationships")
    
    try:
        if not os.path.exists(RELATIONSHIPS_FILE):
            return json.dumps({
                "status": "success",
                "character": character_name,
                "relationships": []
            })
        
        with open(RELATIONSHIPS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        relationships = data.get("relationships", [])
        
        # 筛选与该角色相关的所有关系
        char_rels = []
        for rel in relationships:
            if rel.get("from") == character_name:
                char_rels.append({
                    "target": rel.get("to"),
                    "type": rel.get("type"),
                    "strength": rel.get("strength"),
                    "direction": "outgoing",
                    "description": rel.get("description", "")
                })
            elif rel.get("to") == character_name:
                char_rels.append({
                    "target": rel.get("from"),
                    "type": rel.get("type"),
                    "strength": rel.get("strength"),
                    "direction": "incoming",
                    "description": rel.get("description", "")
                })
        
        return json.dumps({
            "status": "success",
            "character": character_name,
            "relationship_count": len(char_rels),
            "relationships": char_rels
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"查询失败: {str(e)}"})

@tool
def analyze_bazi_compatibility(bazi1: str, bazi2: str) -> str:
    """
    分析两个生辰八字的相生相克关系。
    
    参数:
        bazi1: 角色A的八字
        bazi2: 角色B的八字
    
    返回:
        相性分析结果
    """
    ctx = request_context.get() or new_context(method="analyze_bazi_compatibility")
    
    # 这里调用LLM进行八字分析
    # 由于是命理学分析，需要结合五行理论
    return json.dumps({
        "status": "success",
        "bazi1": bazi1,
        "bazi2": bazi2,
        "analysis": "需要进行五行生克分析",
        "recommendation": "请结合角色性格进行综合判断"
    })
