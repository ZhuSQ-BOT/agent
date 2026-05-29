"""
NPC角色生成工具
根据故事上下文自动或手动生成NPC角色
"""
import os
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from langchain.tools import tool
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import HumanMessage, SystemMessage

# NPC存储目录
NPC_DIR = "assets/npcs"

def _ensure_npc_dir():
    """确保NPC目录存在"""
    os.makedirs(NPC_DIR, exist_ok=True)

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
def generate_npc(npc_request: str) -> str:
    """
    生成NPC角色。
    
    参数:
        npc_request: 生成请求JSON字符串，格式：
            {
                "role_requirement": "角色需求描述",
                "story_context": "故事背景上下文",
                "existing_characters": ["已有角色列表"],
                "npc_type": "NPC类型（反派/配角/工具人/导师等）",
                "appearance_hints": "外貌提示（可选）",
                "personality_hints": "性格提示（可选）",
                "custom_birth_info": "自定义生辰信息（可选）"
            }
    
    返回:
        生成的NPC角色设定
    """
    ctx = request_context.get() or new_context(method="generate_npc")
    
    try:
        _ensure_npc_dir()
        
        if isinstance(npc_request, str):
            request_data = json.loads(npc_request)
        else:
            request_data = npc_request
        
        role_requirement = request_data.get("role_requirement", "")
        story_context = request_data.get("story_context", "")
        existing_characters = request_data.get("existing_characters", [])
        npc_type = request_data.get("npc_type", "配角")
        appearance_hints = request_data.get("appearance_hints", "")
        personality_hints = request_data.get("personality_hints", "")
        custom_birth_info = request_data.get("custom_birth_info", "")
        
        client = LLMClient(ctx=ctx)
        
        prompt = f"""请根据以下信息生成一个NPC角色设定。

角色需求：{role_requirement}
角色类型：{npc_type}
{f"外貌提示：{appearance_hints}" if appearance_hints else ""}
{f"性格提示：{personality_hints}" if personality_hints else ""}
{f"生辰信息：{custom_birth_info}" if custom_birth_info else ""}

{f"故事背景：{story_context}" if story_context else ""}
{f"已有角色：{', '.join(existing_characters)}" if existing_characters else ""}

请输出JSON格式的NPC设定：
```json
{{
    "name": "角色姓名",
    "basic_info": {{
        "gender": "性别",
        "age": "年龄",
        "appearance": "外貌描写",
        "background": "身份背景"
    }},
    "personality": {{
        "core_traits": ["核心特质"],
        "strengths": ["优势"],
        "weaknesses": ["弱点"],
        "speaking_style": "说话风格"
    }},
    "role_in_story": {{
        "function": "在故事中的功能",
        "relationship_with_others": "与其他角色的关系",
        "story_purpose": "存在的意义"
    }},
    "dialogue_examples": [
        "对话示例1",
        "对话示例2"
    ],
    "growth_potential": "成长潜力"
}}
```"""
        
        response = client.invoke(
            messages=[
                SystemMessage(content="你是一位专业的角色设计师，擅长创作有血有肉的NPC角色。"),
                HumanMessage(content=prompt)
            ],
            model="doubao-seed-2-0-pro-260215",
            temperature=0.8,
            max_completion_tokens=6000
        )
        
        result_text = _get_text_content(response.content)
        
        try:
            if "```json" in result_text:
                start = result_text.find("```json") + 7
                end = result_text.find("```", start)
                npc = json.loads(result_text[start:end].strip())
            elif "```" in result_text:
                start = result_text.find("```") + 3
                end = result_text.find("```", start)
                npc = json.loads(result_text[start:end].strip())
            else:
                npc = {"status": "success", "raw_result": result_text}
        except json.JSONDecodeError:
            npc = {"status": "success", "raw_result": result_text}
        
        # 生成NPC ID并保存
        npc_id = f"npc_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        npc["npc_id"] = npc_id
        npc["npc_type"] = npc_type
        npc["generated_at"] = datetime.now().isoformat()
        npc["role_requirement"] = role_requirement
        
        # 保存NPC
        npc_path = os.path.join(NPC_DIR, f"{npc_id}.json")
        with open(npc_path, "w", encoding="utf-8") as f:
            json.dump(npc, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "npc_id": npc_id,
            "npc": npc,
            "message": f"NPC「{npc.get('name', '未知')}」已生成并保存"
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"NPC生成失败: {str(e)}"})

@tool
def save_npc(npc_data: str) -> str:
    """
    保存手动创建的NPC角色。
    
    参数:
        npc_data: NPC数据JSON字符串
    
    返回:
        保存结果
    """
    ctx = request_context.get() or new_context(method="save_npc")
    
    try:
        _ensure_npc_dir()
        
        if isinstance(npc_data, str):
            npc = json.loads(npc_data)
        else:
            npc = npc_data
        
        # 生成或使用ID
        npc_id = npc.get("npc_id")
        if not npc_id:
            npc_id = f"npc_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            npc["npc_id"] = npc_id
        
        npc["created_at"] = datetime.now().isoformat()
        npc["updated_at"] = datetime.now().isoformat()
        
        # 保存
        npc_path = os.path.join(NPC_DIR, f"{npc_id}.json")
        with open(npc_path, "w", encoding="utf-8") as f:
            json.dump(npc, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "npc_id": npc_id,
            "message": f"NPC「{npc.get('name', '未知')}」已保存"
        })
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"保存失败: {str(e)}"})

@tool
def list_npcs(npc_type: str = "") -> str:
    """
    列出所有NPC。
    
    参数:
        npc_type: NPC类型筛选（可选）
    
    返回:
        NPC列表
    """
    ctx = request_context.get() or new_context(method="list_npcs")
    
    try:
        _ensure_npc_dir()
        
        npcs = []
        for filename in os.listdir(NPC_DIR):
            if filename.endswith(".json"):
                with open(os.path.join(NPC_DIR, filename), "r", encoding="utf-8") as f:
                    npc = json.load(f)
                    if npc_type and npc.get("npc_type") != npc_type:
                        continue
                    npcs.append({
                        "npc_id": npc.get("npc_id"),
                        "name": npc.get("name", "未知"),
                        "npc_type": npc.get("npc_type", "配角"),
                        "core_traits": npc.get("personality", {}).get("core_traits", [])[:3],
                        "created_at": npc.get("created_at")
                    })
        
        npcs.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        
        return json.dumps({
            "status": "success",
            "count": len(npcs),
            "npcs": npcs
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"列表获取失败: {str(e)}"})

@tool
def load_npc(npc_id: str) -> str:
    """
    加载单个NPC详情。
    
    参数:
        npc_id: NPC ID
    
    返回:
        NPC详细信息
    """
    ctx = request_context.get() or new_context(method="load_npc")
    
    try:
        npc_path = os.path.join(NPC_DIR, f"{npc_id}.json")
        
        if not os.path.exists(npc_path):
            return json.dumps({"status": "error", "message": f"NPC {npc_id} 不存在"})
        
        with open(npc_path, "r", encoding="utf-8") as f:
            npc = json.load(f)
        
        return json.dumps({
            "status": "success",
            "npc": npc
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"加载失败: {str(e)}"})

@tool
def delete_npc(npc_id: str) -> str:
    """
    删除NPC。
    
    参数:
        npc_id: NPC ID
    
    返回:
        删除结果
    """
    ctx = request_context.get() or new_context(method="delete_npc")
    
    try:
        npc_path = os.path.join(NPC_DIR, f"{npc_id}.json")
        
        if os.path.exists(npc_path):
            os.remove(npc_path)
            return json.dumps({
                "status": "success",
                "message": f"NPC {npc_id} 已删除"
            })
        else:
            return json.dumps({
                "status": "error",
                "message": f"NPC {npc_id} 不存在"
            })
            
    except Exception as e:
        return json.dumps({"status": "error", "message": f"删除失败: {str(e)}"})

@tool
def generate_batch_npcs(batch_request: str) -> str:
    """
    批量生成NPC（用于丰富世界观）。
    
    参数:
        batch_request: 批量生成请求JSON字符串，格式：
            {
                "story_context": "故事背景",
                "npc_count": 生成数量,
                "npc_types": ["配角", "反派", "路人"]  // 需要的NPC类型
            }
    
    返回:
        生成的NPC列表
    """
    ctx = request_context.get() or new_context(method="generate_batch_npcs")
    
    try:
        _ensure_npc_dir()
        
        if isinstance(batch_request, str):
            request_data = json.loads(batch_request)
        else:
            request_data = batch_request
        
        story_context = request_data.get("story_context", "")
        npc_count = request_data.get("npc_count", 3)
        npc_types = request_data.get("npc_types", ["配角"])
        
        client = LLMClient(ctx=ctx)
        
        prompt = f"""请为以下故事背景批量生成{npc_count}个NPC角色。

故事背景：{story_context}
需要的角色类型：{', '.join(npc_types)}

请生成{npc_count}个不同类型的NPC，每个角色需要有：
- 姓名、性别、年龄、外貌
- 性格特点、说话风格
- 在故事中的功能
- 与主角的关系定位

请输出JSON格式数组：
```json
[
    {{
        "name": "角色1",
        "basic_info": {{...}},
        "personality": {{...}},
        "role_in_story": {{...}},
        "npc_type": "角色类型"
    }},
    ...
]
```"""
        
        response = client.invoke(
            messages=[
                SystemMessage(content="你是一位专业的NPC设计师。"),
                HumanMessage(content=prompt)
            ],
            model="doubao-seed-2-0-pro-260215",
            temperature=0.8,
            max_completion_tokens=10000
        )
        
        result_text = _get_text_content(response.content)
        
        npcs = []
        try:
            if "```json" in result_text:
                start = result_text.find("```json") + 7
                end = result_text.find("```", start)
                npcs = json.loads(result_text[start:end].strip())
            elif "[" in result_text:
                start = result_text.find("[")
                end = result_text.rfind("]") + 1
                npcs = json.loads(result_text[start:end])
            else:
                npcs = json.loads(result_text)
        except json.JSONDecodeError:
            return json.dumps({
                "status": "error",
                "message": "NPC解析失败"
            })
        
        # 保存所有NPC
        saved_ids = []
        for npc in npcs:
            npc_id = f"npc_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(saved_ids)}"
            npc["npc_id"] = npc_id
            npc["created_at"] = datetime.now().isoformat()
            
            npc_path = os.path.join(NPC_DIR, f"{npc_id}.json")
            with open(npc_path, "w", encoding="utf-8") as f:
                json.dump(npc, f, ensure_ascii=False, indent=2)
            
            saved_ids.append(npc_id)
        
        return json.dumps({
            "status": "success",
            "message": f"成功生成并保存 {len(saved_ids)} 个NPC",
            "npc_ids": saved_ids
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"批量生成失败: {str(e)}"})
