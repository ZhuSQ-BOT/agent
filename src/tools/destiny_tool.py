"""
命运分析工具
基于生辰八字和性格数据推演角色命运
"""
import json
import re
from datetime import datetime
from typing import Dict, Any, Optional, Tuple
from langchain.tools import tool
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import HumanMessage, SystemMessage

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
def analyze_destiny(analysis_request: str) -> str:
    """
    分析角色命运走向。
    
    参数:
        analysis_request: 分析请求JSON字符串，格式：
            {
                "bazi": "生辰八字（年/月/日/时）",
                "personality_data": "自定义性格数据（可选）",
                "mbti": "MBTI类型（如INTJ、ENFP等）",
                "big_five": "大五人格数据",
                "custom_traits": "其他性格特质描述"
            }
    
    返回:
        命运分析报告，包含：
        - personality_analysis: 性格分析
        - destiny_tendencies: 命运倾向
        - life_cycles: 人生阶段预测
        - fortune_analysis: 财运分析
        - relationship_tendencies: 感情倾向
        - career_tendencies: 事业倾向
        - challenges: 人生挑战
        - opportunities: 机遇
        - key_events: 关键事件预测
    """
    ctx = request_context.get() or new_context(method="analyze_destiny")
    
    try:
        # 解析请求数据
        if isinstance(analysis_request, str):
            request_data = json.loads(analysis_request)
        else:
            request_data = analysis_request
        
        # 提取参数
        bazi = request_data.get("bazi", "")
        personality_data = request_data.get("personality_data", "")
        mbti = request_data.get("mbti", "")
        big_five = request_data.get("big_five", "")
        custom_traits = request_data.get("custom_traits", "")
        
        # 解析性格数据
        personality = {}
        if personality_data:
            if isinstance(personality_data, str):
                try:
                    personality = json.loads(personality_data)
                except json.JSONDecodeError:
                    personality = {"custom": personality_data}
            else:
                personality = personality_data
        
        # 整合性格信息
        if mbti:
            personality["mbti"] = mbti
        if big_five:
            personality["big_five"] = big_five
        if custom_traits:
            personality["custom_traits"] = custom_traits
        
        # 调用LLM进行命运分析
        client = LLMClient(ctx=ctx)
        
        prompt = f"""你是一位精通八字命理和性格分析的专家。请对以下角色进行综合命运分析。

生辰八字：{bazi}

性格信息：
{json.dumps(personality, ensure_ascii=False, indent=2)}

请进行深度分析，结合八字命理与性格心理学，输出JSON格式的命运报告：

```json
{{
    "bazi_analysis": {{
        "birth_info": "八字信息解读",
        "wuxing_balance": "五行强弱分析",
        "day_master": "日主特性",
        "lucky_elements": "喜用神",
        "unlucky_elements": "忌神"
    }},
    "personality_analysis": {{
        "core_traits": ["核心特质1", "核心特质2"],
        "strengths": ["优势1", "优势2"],
        "weaknesses": ["弱点1", "弱点2"],
        "psychological_patterns": "心理模式分析"
    }},
    "destiny_tendencies": {{
        "overall_trend": "命运总趋势",
        "life_themes": ["人生主题1", "人生主题2"],
        "growth_potential": "成长潜力"
    }},
    "fortune_analysis": {{
        "money_tendency": "财运走向",
        "financial_behavior": "理财特点",
        "wealth_cycles": ["财运高峰", "财运低谷"]
    }},
    "relationship_tendencies": {{
        "love_pattern": "感情模式",
        "ideal_partner_traits": "理想伴侣特质",
        "relationship_challenges": "感情挑战",
        "marriage_timing": "婚恋时机"
    }},
    "career_tendencies": {{
        "suitable_fields": ["适合领域1", "适合领域2"],
        "career_challenges": "事业挑战",
        "leadership_style": "领导风格",
        "career_cycles": ["事业高峰", "事业低谷"]
    }},
    "life_challenges": [
        {{
            "stage": "人生阶段",
            "challenge": "挑战描述",
            "severity": "困难程度"
        }}
    ],
    "opportunities": [
        {{
            "stage": "出现时机",
            "opportunity": "机遇描述",
            "prepared_trait": "需要的关键特质"
        }}
    ],
    "key_events_prediction": [
        {{
            "age_range": "年龄段",
            "event_type": "事件类型",
            "description": "事件描述",
            "significance": "重要性"
        }}
    ],
    "growth_advice": "成长建议"
}}
```"""
        
        response = client.invoke(
            messages=[
                SystemMessage(content="你是一位融合八字命理与性格心理学的命运分析师。"),
                HumanMessage(content=prompt)
            ],
            model="doubao-seed-2-0-pro-260215",
            temperature=0.7,
            max_completion_tokens=12000
        )
        
        result_text = _get_text_content(response.content)
        
        # 解析JSON结果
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
                report = json.loads(result_text)
        except json.JSONDecodeError:
            return json.dumps({
                "status": "error",
                "message": "命运分析解析失败，请重试",
                "raw_result": result_text
            })
        
        # 添加元数据
        report["analyzed_at"] = datetime.now().isoformat()
        report["bazi"] = bazi
        
        return json.dumps(report, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"命运分析失败: {str(e)}"
        })

@tool
def analyze_character_compatibility(comparison_request: str) -> str:
    """
    分析两个角色的契合度。
    
    参数:
        comparison_request: 比较请求JSON字符串，格式：
            {
                "char1_info": 角色1的信息,
                "char2_info": 角色2的信息
            }
    
    返回:
        契合度分析报告
    """
    ctx = request_context.get() or new_context(method="analyze_character_compatibility")
    
    try:
        if isinstance(comparison_request, str):
            request_data = json.loads(comparison_request)
        else:
            request_data = comparison_request
        
        char1 = request_data.get("char1_info", {})
        char2 = request_data.get("char2_info", {})
        
        if isinstance(char1, str):
            char1 = json.loads(char1)
        if isinstance(char2, str):
            char2 = json.loads(char2)
        
        client = LLMClient(ctx=ctx)
        
        prompt = f"""你是一位角色关系分析师。请分析以下两个角色的契合度和潜在关系。

角色1：
{json.dumps(char1, ensure_ascii=False, indent=2)}

角色2：
{json.dumps(char2, ensure_ascii=False, indent=2)}

请输出JSON格式的契合度分析报告：
```json
{{
    "compatibility_score": 0-100,
    "relationship_potential": {{
        "positive_aspects": ["契合点1", "契合点2"],
        "challenging_aspects": ["冲突点1", "冲突点2"],
        "growth_opportunities": ["共同成长机会"]
    }},
    "interaction_analysis": {{
        "communication_style": "沟通风格分析",
        "conflict_resolution": "冲突解决方式",
        "emotional_exchange": "情感交流模式"
    }},
    "relationship_recommendations": {{
        "best_relationship_type": "推荐关系类型",
        "potential_dynamics": ["可能的关系动态"],
        "relationship_advice": "关系建议"
    }},
    "foreshadowing": {{
        "key_moments": ["关键互动预测"],
        "relationship_turning_points": ["关系转折点"]
    }}
}}
```"""
        
        response = client.invoke(
            messages=[
                SystemMessage(content="你是一位专业的角色关系分析师。"),
                HumanMessage(content=prompt)
            ],
            model="doubao-seed-2-0-pro-260215",
            temperature=0.7,
            max_completion_tokens=8000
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
        
        # 添加角色名称
        report["char1_name"] = char1.get("name", "未知")
        report["char2_name"] = char2.get("name", "未知")
        
        return json.dumps(report, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"契合度分析失败: {str(e)}"
        })

@tool
def generate_character_psychology_report(char_info: str) -> str:
    """
    生成角色心理画像报告。
    
    参数:
        char_info: 角色信息JSON字符串
    
    返回:
        心理画像报告
    """
    ctx = request_context.get() or new_context(method="generate_character_psychology_report")
    
    try:
        if isinstance(char_info, str):
            char = json.loads(char_info)
        else:
            char = char_info
        
        client = LLMClient(ctx=ctx)
        
        prompt = f"""你是一位角色心理分析师。请为以下角色生成详细的心理画像。

角色信息：
{json.dumps(char, ensure_ascii=False, indent=2)}

请输出JSON格式的心理画像报告：
```json
{{
    "inner_world": {{
        "core_fears": ["核心恐惧1", "核心恐惧2"],
        "deepest_desires": ["深层渴望1", "深层渴望2"],
        "secret_motivations": ["隐秘动机1", "隐秘动机2"],
        "inner_conflicts": ["内心冲突1", "内心冲突2"]
    }},
    "behavioral_patterns": {{
        "under_pressure": "压力下的行为模式",
        "in_comfort": "舒适状态下的行为模式",
        "social_behavior": "社交行为特征",
        "decision_making": "决策风格"
    }},
    "relationship_model": {{
        "attachment_style": "依恋风格",
        "trust_pattern": "信任模式",
        "intimacy_capacity": "亲密能力",
        "conflict_response": "冲突应对方式"
    }},
    "psychological_evolution": {{
        "starting_state": "初始心理状态",
        "trauma_or_wounds": "心理创伤",
        "defense_mechanisms": "防御机制",
        "growth_arc": "心理成长路径"
    }},
    "dialogue_tendencies": {{
        "speaking_style": "说话风格",
        "common_phrases": ["常用语"],
        "communication_strengths": ["沟通优势"],
        "communication_weaknesses": ["沟通劣势"]
    }},
    "character_complexity": {{
        "contradictions": ["角色矛盾点"],
        "paradoxes": ["角色悖论"],
        "hidden_sides": ["隐藏面"]
    }}
}}
```"""
        
        response = client.invoke(
            messages=[
                SystemMessage(content="你是一位专业的角色心理分析师。"),
                HumanMessage(content=prompt)
            ],
            model="doubao-seed-2-0-pro-260215",
            temperature=0.7,
            max_completion_tokens=10000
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
        
        report["character_name"] = char.get("name", "未知")
        
        return json.dumps(report, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"心理画像生成失败: {str(e)}"
        })
