"""
故事一致性验证工具
检查创作内容与角色设定、情节大纲的一致性
"""
import os
import json
import re
from datetime import datetime
from typing import Dict, Any, List, Tuple, Optional
from langchain.tools import tool
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import HumanMessage, SystemMessage

# 故事章节存储
STORIES_DIR = "assets/stories"

def _ensure_stories_dir():
    """确保故事目录存在"""
    os.makedirs(STORIES_DIR, exist_ok=True)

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
def validate_consistency(validation_request: str) -> str:
    """
    验证故事内容的一致性。
    
    参数:
        validation_request: 验证请求JSON字符串，格式：
            {
                "story_content": "待验证的故事内容",
                "check_characters": 是否检查角色一致性,
                "check_plot": 是否检查情节一致性,
                "check_relationships": 是否检查关系一致性,
                "outline_id": 相关大纲ID（可选）
            }
    
    返回:
        一致性检查报告，包含：
        - issues: 发现的问题列表
        - warnings: 警告列表
        - character_consistency: 角色一致性评分
        - plot_consistency: 情节一致性评分
        - overall_score: 综合评分
    """
    ctx = request_context.get() or new_context(method="validate_consistency")
    
    try:
        if isinstance(validation_request, str):
            request_data = json.loads(validation_request)
        else:
            request_data = validation_request
        
        # 提取参数
        story_content = request_data.get("story_content", "")
        check_characters = request_data.get("check_characters", True)
        check_plot = request_data.get("check_plot", True)
        check_relationships = request_data.get("check_relationships", True)
        outline_id = request_data.get("outline_id")
        # 加载角色数据
        characters = _load_all_characters()
        
        # 加载关系数据
        relationships = _load_relationships()
        
        # 加载大纲（如果指定）
        outline = None
        if outline_id:
            outline = _load_outline(outline_id)
        
        # 使用LLM进行深度一致性检查
        client = LLMClient(ctx=ctx)
        
        check_items = []
        if check_characters:
            check_items.append("角色特征一致性（外貌、性格、说话方式）")
        if check_plot:
            check_items.append("情节逻辑连贯性")
        if check_relationships:
            check_items.append("角色关系一致性")
        
        prompt = f"""你是一位专业的小说编辑，负责检查故事内容的一致性。

待检查内容：
---
{story_content}
---

检查重点：
{chr(10).join(f"- {item}" for item in check_items)}

已知角色信息：
{json.dumps(characters, ensure_ascii=False, indent=2)}

已知角色关系：
{json.dumps(relationships, ensure_ascii=False, indent=2)}

{f"已知故事大纲：\n{json.dumps(outline, ensure_ascii=False, indent=2)}" if outline else ""}

请进行严格的一致性检查，输出JSON格式报告：
```json
{{
    "summary": "检查总述",
    "character_consistency": {{
        "score": 0-100,
        "issues": [
            {{
                "severity": "high/medium/low",
                "location": "问题位置",
                "description": "问题描述",
                "suggestion": "修改建议"
            }}
        ]
    }},
    "plot_consistency": {{
        "score": 0-100,
        "issues": [
            {{
                "severity": "high/medium/low",
                "location": "问题位置",
                "description": "问题描述",
                "suggestion": "修改建议"
            }}
        ]
    }},
    "relationship_consistency": {{
        "score": 0-100,
        "issues": [
            {{
                "severity": "high/medium/low",
                "location": "问题位置",
                "description": "问题描述",
                "suggestion": "修改建议"
            }}
        ]
    }},
    "overall_score": 0-100,
    "warnings": ["警告1", "警告2"],
    "recommendations": ["建议1", "建议2"]
}}
```"""
        
        response = client.invoke(
            messages=[
                SystemMessage(content="你是一位专业的小说编辑，擅长发现故事中的逻辑漏洞和一致性问题。"),
                HumanMessage(content=prompt)
            ],
            model="doubao-seed-2-0-pro-260215",
            temperature=0.3,  # 降低温度以保持严谨
            max_completion_tokens=8000
        )
        
        result_text = _get_text_content(response.content)
        
        # 解析结果
        report: Dict[str, Any] = {"status": "success"}
        try:
            if "```json" in result_text:
                start = result_text.find("```json") + 7
                end = result_text.find("```", start)
                report = json.loads(result_text[start:end].strip())
            elif "```" in result_text:
                start = result_text.find("```") + 3
                end = result_text.find("```", start)
                report = json.loads(result_text[start:end].strip())
            else:
                report = {"status": "success", "raw_result": result_text}
        except json.JSONDecodeError:
            report = {"status": "success", "raw_result": result_text}
        
        report["checked_at"] = datetime.now().isoformat()
        report["issues_count"] = sum([
            len(report.get("character_consistency", {}).get("issues", [])),
            len(report.get("plot_consistency", {}).get("issues", [])),
            len(report.get("relationship_consistency", {}).get("issues", []))
        ])
        
        return json.dumps(report, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"一致性检查失败: {str(e)}"
        })

def _load_all_characters() -> List[Dict[str, Any]]:
    """加载所有角色概要"""
    characters_dir = "assets/characters"
    characters = []
    
    if os.path.exists(characters_dir):
        for filename in os.listdir(characters_dir):
            if filename.endswith("_summary.json"):
                with open(os.path.join(characters_dir, filename), "r", encoding="utf-8") as f:
                    characters.append(json.load(f))
    
    return characters

def _load_relationships() -> List[Dict[str, Any]]:
    """加载角色关系"""
    rel_file = "assets/characters/relationships.json"
    
    if os.path.exists(rel_file):
        with open(rel_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("relationships", [])
    
    return []

def _load_outline(outline_id: str) -> Optional[Dict[str, Any]]:
    """加载大纲"""
    outline_path = os.path.join("assets/outlines", f"{outline_id}.json")
    
    if os.path.exists(outline_path):
        with open(outline_path, "r", encoding="utf-8") as f:
            return json.load(f)
    
    return None

@tool
def track_foreshadowing(foreshadow_request: str) -> str:
    """
    追踪故事中的伏笔设置。
    
    参数:
        foreshadow_request: 伏笔追踪请求JSON字符串，格式：
            {
                "story_segment": "新增的故事片段",
                "outline_id": 相关大纲ID（可选）
            }
    
    返回:
        伏笔追踪报告
    """
    ctx = request_context.get() or new_context(method="track_foreshadowing")
    
    try:
        if isinstance(foreshadow_request, str):
            request_data = json.loads(foreshadow_request)
        else:
            request_data = foreshadow_request
        
        # 提取参数
        story_segment = request_data.get("story_segment", "")
        outline_id = request_data.get("outline_id")
        
        # 加载大纲中的伏笔
        existing_foreshadowing = []
        if outline_id:
            outline = _load_outline(outline_id)
            if outline and outline.get("foreshadowing"):
                existing_foreshadowing = outline.get("foreshadowing", [])
        
        client = LLMClient(ctx=ctx)
        
        prompt = f"""分析以下故事片段中的伏笔设置和线索。

故事片段：
---
{story_segment}
---

{"已知伏笔：\n" + json.dumps(existing_foreshadowing, ensure_ascii=False, indent=2) if existing_foreshadowing else ""}

请输出JSON格式的伏笔追踪报告：
```json
{{
    "new_setup": [
        {{
            "setup_text": "伏笔文字",
            "setup_location": "设置位置",
            "expected_payoff": "预期回收方式",
            "confidence": 0-100
        }}
    ],
    "potential_payoff": [
        {{
            "existing_setup": "已有伏笔",
            "new_potential_payoff": "可能回收位置"
        }}
    ],
    "foreshadowing_arcs": [
        {{
            "setup": "伏笔起点",
            "development": "发展",
            "payoff": "回收点"
        }}
    ]
}}
```"""
        
        response = client.invoke(
            messages=[
                SystemMessage(content="你是一位擅长埋伏笔和设置悬念的小说家。"),
                HumanMessage(content=prompt)
            ],
            model="doubao-seed-2-0-pro-260215",
            temperature=0.7,
            max_completion_tokens=6000
        )
        
        result_text = _get_text_content(response.content)
        
        try:
            if "```json" in result_text:
                start = result_text.find("```json") + 7
                end = result_text.find("```", start)
                report = json.loads(result_text[start:end].strip())
            elif "```" in result_text:
                start = result_text.find("```") + 3
                end = result_text.find("```", start)
                report = json.loads(result_text[start:end].strip())
            else:
                report = {"status": "success", "raw_result": result_text}
        except json.JSONDecodeError:
            report = {"status": "success", "raw_result": result_text}
        
        return json.dumps(report, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"伏笔追踪失败: {str(e)}"
        })

@tool
def save_chapter(chapter_request: str) -> str:
    """
    保存故事章节。
    
    参数:
        chapter_request: 章节保存请求JSON字符串，格式：
            {
                "chapter_content": "章节内容",
                "chapter_title": "章节标题",
                "chapter_number": 章节序号,
                "outline_id": 相关大纲ID
            }
    
    返回:
        保存结果
    """
    ctx = request_context.get() or new_context(method="save_chapter")
    
    try:
        _ensure_stories_dir()
        
        if isinstance(chapter_request, str):
            request_data = json.loads(chapter_request)
        else:
            request_data = chapter_request
        
        # 提取参数
        chapter_content = request_data.get("chapter_content", "")
        chapter_title = request_data.get("chapter_title", "未命名章节")
        chapter_number = request_data.get("chapter_number", 1)
        outline_id = request_data.get("outline_id")
        
        # 创建章节元数据
        chapter_meta = {
            "chapter_number": chapter_number,
            "chapter_title": chapter_title,
            "outline_id": outline_id,
            "created_at": datetime.now().isoformat(),
            "word_count": len(chapter_content)
        }
        
        # 保存章节内容
        story_id = outline_id or "story"
        chapter_file = os.path.join(STORIES_DIR, f"{story_id}_chapter_{chapter_number:03d}.txt")
        meta_file = os.path.join(STORIES_DIR, f"{story_id}_chapter_{chapter_number:03d}_meta.json")
        
        with open(chapter_file, "w", encoding="utf-8") as f:
            f.write(chapter_content)
        
        with open(meta_file, "w", encoding="utf-8") as f:
            json.dump(chapter_meta, f, ensure_ascii=False, indent=2)
        
        return json.dumps({
            "status": "success",
            "message": f"章节「{chapter_title}」已保存",
            "chapter_file": chapter_file,
            "word_count": chapter_meta["word_count"]
        })
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"保存失败: {str(e)}"
        })

@tool
def get_story_progress(outline_id: str) -> str:
    """
    获取故事创作进度。
    
    参数:
        outline_id: 大纲ID
    
    返回:
        创作进度报告
    """
    ctx = request_context.get() or new_context(method="get_story_progress")
    
    try:
        _ensure_stories_dir()
        
        # 加载大纲
        outline = _load_outline(outline_id)
        if not outline:
            return json.dumps({
                "status": "error",
                "message": f"大纲 {outline_id} 不存在"
            })
        
        # 统计已有章节
        chapters = []
        total_words = 0
        
        for filename in os.listdir(STORIES_DIR):
            if filename.startswith(outline_id) and filename.endswith(".txt"):
                chapter_num = int(filename.split("_")[-1].replace(".txt", ""))
                meta_file = filename.replace(".txt", "_meta.json")
                meta_path = os.path.join(STORIES_DIR, meta_file)
                
                if os.path.exists(meta_path):
                    with open(meta_path, "r", encoding="utf-8") as f:
                        meta = json.load(f)
                        chapters.append(meta)
                        total_words += meta.get("word_count", 0)
        
        chapters.sort(key=lambda x: x.get("chapter_number", 0))
        
        # 估算完成度
        key_events = outline.get("key_events", [])
        progress = len(chapters) / max(len(key_events), 1) * 100 if key_events else 0
        
        return json.dumps({
            "status": "success",
            "outline_id": outline_id,
            "outline_title": outline.get("title", "未命名"),
            "chapters_completed": len(chapters),
            "total_words": total_words,
            "estimated_progress": round(progress, 1),
            "chapters": chapters
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"获取进度失败: {str(e)}"
        })
