"""
命理学推算工具（增强版）
支持农历日期输入，提供详细的八字、五行、命运推算
"""
import json
from datetime import datetime
from typing import Dict, Any, Optional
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
def lunar_bazi_analysis(analysis_request: str) -> str:
    """
    基于农历日期进行八字命理分析（增强版）。
    
    参数:
        analysis_request: 分析请求JSON字符串，格式：
            {
                "lunar_year": "农历年份（如1995年、庚午年）",
                "lunar_month": "农历月份（如三月、二月）",
                "lunar_day": "农历日期（如十五、初一）",
                "birth_hour": "出生时辰（如卯时、子时）",
                "is_lunar": true,  // 固定为true，提醒用户是农历
                "gender": "性别（男/女）",
                "mbti": "MBTI类型（可选）",
                "custom_traits": "其他性格描述（可选）",
                "focus_areas": ["财运", "感情", "事业", "健康"]  // 可指定重点分析领域
            }
    
    返回:
        详细命理分析报告，包含：
        - 基础八字信息
        - 五行分析
        - 喜用神
        - 命运走向
        - 重点领域分析
    """
    ctx = request_context.get() or new_context(method="lunar_bazi_analysis")
    
    try:
        if isinstance(analysis_request, str):
            request_data = json.loads(analysis_request)
        else:
            request_data = analysis_request
        
        # 提取参数
        lunar_year = request_data.get("lunar_year", "")
        lunar_month = request_data.get("lunar_month", "")
        lunar_day = request_data.get("lunar_day", "")
        birth_hour = request_data.get("birth_hour", "")
        gender = request_data.get("gender", "男")
        mbti = request_data.get("mbti", "")
        custom_traits = request_data.get("custom_traits", "")
        focus_areas = request_data.get("focus_areas", ["财运", "感情", "事业"])
        
        # 调用LLM进行详细命理分析
        client = LLMClient(ctx=ctx)
        
        prompt = f"""你是一位精通中国传统命理学的专家，精通八字命理、紫微斗数、七政四余等命理体系。
请对以下农历出生信息进行专业的命理分析。

【重要提示】用户输入的是**农历**（阴历）日期，请务必按农历进行推算！

出生信息：
- 农历年份：{lunar_year}
- 农历月份：{lunar_month}
- 农历日期：{lunar_day}
- 出生时辰：{birth_hour}
- 性别：{gender}
{f"- MBTI：{mbti}" if mbti else ""}
{f"- 其他性格描述：{custom_traits}" if custom_traits else ""}

重点分析领域：{', '.join(focus_areas)}

请输出完整的命理分析报告，JSON格式：
```json
{{
    "birth_info": {{
        "lunar_date": "农历日期完整描述",
        "solar_date_estimate": "推测的阳历日期（如能推算）",
        "zodiac_animal": "属相",
        "constellation": "对应星座（如能推算）"
    }},
    "bazi_analysis": {{
        "year_stem_branch": "年柱干支",
        "month_stem_branch": "月柱干支",
        "day_stem_branch": "日柱干支",
        "hour_stem_branch": "时柱干支",
        "day_master": "日主特性详解",
        "na_yin": "纳音五行"
    }},
    "wuxing_analysis": {{
        "balance_chart": {{
            "木": "木的强弱",
            "火": "火的强弱",
            "土": "土的强弱",
            "金": "金的强弱",
            "水": "水的强弱"
        }},
        "dominant_element": "最旺五行",
        "weakest_element": "最弱五行",
        "wuxing_rhetoric": "五行流通分析"
    }},
    "shiyongshen": {{
        "first_xiyong": "第一喜用神",
        "second_xiyong": "第二喜用神",
        "first_jiyong": "第一忌神",
        "second_jiyong": "第二忌神",
        "analysis": "喜忌神分析"
    }},
    "destiny_overview": {{
        "life_potential": "人生潜力总评",
        "life_themes": ["人生主题1", "人生主题2"],
        "key_challenges": ["关键挑战1", "关键挑战2"],
        "growth_arc": "成长轨迹"
    }},
    "fortune_analysis": {{
        "money_tendency": "财运总体走向",
        "wealth_cycles": [
            {{"age": "年龄段", "trend": "运势趋势", "description": "详细描述"}}
        ],
        "financial_behavior": "理财特点",
        "wealth_advice": "财运建议"
    }},
    "relationship_analysis": {{
        "love_pattern": "感情模式",
        "ideal_partner": "理想伴侣特征",
        "relationship_timing": {{
            "best_marriage_age": "最佳婚恋年龄",
            "challenging_periods": ["感情波动期"]
        }},
        "relationship_advice": "感情建议"
    }},
    "career_analysis": {{
        "suitable_fields": ["适合领域"],
        "career_cycles": [
            {{"age": "年龄段", "career_stage": "事业阶段", "description": "描述"}}
        ],
        "leadership_style": "领导风格",
        "career_advice": "事业建议"
    }},
    "health_hints": {{
        "weak_body_parts": ["需要关注的健康部位"],
        "health_advice": "健康建议"
    }},
    "fate_timeline": [
        {{"age_range": "年龄段", "major_event": "主要事件", "description": "事件描述"}}
    ],
    "character_integration": {{
        "bazi_personality": "八字性格特点",
        "mbti_correlation": "与MBTI的关联分析" {"," if mbti else ""}{f'"mbti": "{mbti}"' if mbti else ""}
        "integrated_portrait": "综合性格画像"
    }},
    "cultivation_advice": {{
        "strengths_to_leverage": "可发挥的优势",
        "areas_for_growth": "需成长的方面",
        "practical_advice": "实用建议"
    }}
}}
```"""
        
        response = client.invoke(
            messages=[
                SystemMessage(content="你是一位专业的命理学家，精通八字命理、五行分析、命运推算。请提供专业、详细、有深度的分析。"),
                HumanMessage(content=prompt)
            ],
            model="doubao-seed-2-0-pro-260215",
            temperature=0.7,
            max_completion_tokens=16000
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
        
        # 添加元数据
        report["analyzed_at"] = datetime.now().isoformat()
        report["input_lunar_date"] = f"{lunar_year}年{lunar_month}月{lunar_day}日{birth_hour}"
        report["is_lunar"] = True
        
        return json.dumps(report, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"命理分析失败: {str(e)}"})

@tool
def discuss_mingli_discussion(discussion_request: str) -> str:
    """
    与用户探讨命理学知识。
    
    参数:
        discussion_request: 讨论请求JSON字符串，格式：
            {
                "topic": "探讨主题（如八字基础、五行相生相克、命理流派等）",
                "user_question": "用户的具体问题",
                "context": "当前讨论上下文（可选）"
            }
    
    返回:
        命理知识探讨回复
    """
    ctx = request_context.get() or new_context(method="discuss_mingli")
    
    try:
        if isinstance(discussion_request, str):
            request_data = json.loads(discussion_request)
        else:
            request_data = discussion_request
        
        topic = request_data.get("topic", "")
        user_question = request_data.get("user_question", "")
        context = request_data.get("context", "")
        
        client = LLMClient(ctx=ctx)
        
        prompt = f"""你是一位精通命理学的专家导师，擅长用通俗易懂的方式讲解命理知识。
请回答用户关于命理学的疑问，保持专业但不失亲和。

{f"当前讨论主题：{topic}" if topic else ""}
{f"讨论上下文：{context}" if context else ""}

用户问题：{user_question}

请用Markdown格式回答，可以包含：
1. 专业解释
2. 生动比喻或例子
3. 在小说创作中的应用启示
4. 相关延伸知识

保持回答的专业性和趣味性！"""
        
        response = client.invoke(
            messages=[
                SystemMessage(content="你是一位命理学专家导师，擅长用通俗语言讲解专业命理知识。"),
                HumanMessage(content=prompt)
            ],
            model="doubao-seed-2-0-pro-260215",
            temperature=0.8,
            max_completion_tokens=6000
        )
        
        result_text = _get_text_content(response.content)
        
        return json.dumps({
            "status": "success",
            "topic": topic,
            "response": result_text,
            "timestamp": datetime.now().isoformat()
        }, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"探讨失败: {str(e)}"})

@tool
def generate_character_from_bazi(bazi_request: str) -> str:
    """
    基于八字生成角色设定（用于NPC或中途添加的角色）。
    
    参数:
        bazi_request: 生成请求JSON字符串，格式：
            {
                "lunar_birth_info": "农历出生信息",
                "role_type": "角色定位（如反派/配角/主角等）",
                "existing_characters": ["已存在角色列表，用于关系设定"],
                "story_context": "故事背景上下文（可选）",
                "appearance_hints": "外貌提示（可选）"
            }
    
    返回:
        生成的完整角色设定
    """
    ctx = request_context.get() or new_context(method="generate_character_from_bazi")
    
    try:
        if isinstance(bazi_request, str):
            request_data = json.loads(bazi_request)
        else:
            request_data = bazi_request
        
        lunar_birth_info = request_data.get("lunar_birth_info", "")
        role_type = request_data.get("role_type", "配角")
        existing_characters = request_data.get("existing_characters", [])
        story_context = request_data.get("story_context", "")
        appearance_hints = request_data.get("appearance_hints", "")
        
        client = LLMClient(ctx=ctx)
        
        # 先进行命理分析
        prompt = f"""请根据以下农历出生信息，分析八字并生成完整的角色设定。

出生信息（农历）：{lunar_birth_info}
角色定位：{role_type}
{f"外貌提示：{appearance_hints}" if appearance_hints else ""}

{f"已存在角色：{', '.join(existing_characters)}" if existing_characters else ""}
{f"故事背景：{story_context}" if story_context else ""}

请输出JSON格式的完整角色设定：
```json
{{
    "name": "角色姓名",
    "basic_info": {{
        "birth_date": "{lunar_birth_info}",
        "is_lunar": true,
        "gender": "性别",
        "age_estimate": "估算年龄",
        "appearance": "外貌描写"
    }},
    "bazi_info": {{
        "zodiac": "属相",
        "day_master": "日主特性",
        "na_yin": "纳音五行"
    }},
    "personality": {{
        "core_traits": ["核心特质1", "核心特质2"],
        "strengths": ["优势"],
        "weaknesses": ["弱点"],
        "speaking_style": "说话风格"
    }},
    "destiny": {{
        "life_arc": "命运轨迹",
        "key_events": ["关键事件"]
    }},
    "role_in_story": {{
        "function": "在故事中的功能",
        "relationship_with_protagonist": "与主角的关系",
        "conflict_points": ["冲突点"]
    }},
    "growth_potential": {{
        "starting_point": "起点",
        "transformation": "成长变化",
        "potential_arc": "成长弧线"
    }}
}}
```"""
        
        response = client.invoke(
            messages=[
                SystemMessage(content="你是一位角色设定专家，擅长根据命理信息设计立体、有深度的角色。"),
                HumanMessage(content=prompt)
            ],
            model="doubao-seed-2-0-pro-260215",
            temperature=0.8,
            max_completion_tokens=8000
        )
        
        result_text = _get_text_content(response.content)
        
        try:
            if "```json" in result_text:
                start = result_text.find("```json") + 7
                end = result_text.find("```", start)
                character = json.loads(result_text[start:end].strip())
            elif "```" in result_text:
                start = result_text.find("```") + 3
                end = result_text.find("```", start)
                character = json.loads(result_text[start:end].strip())
            else:
                character = {"status": "success", "raw_result": result_text}
        except json.JSONDecodeError:
            character = {"status": "success", "raw_result": result_text}
        
        character["generated_at"] = datetime.now().isoformat()
        character["role_type"] = role_type
        
        return json.dumps(character, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"角色生成失败: {str(e)}"})

@tool
def analyze_lunar_date(date_info: str) -> str:
    """
    分析农历日期的基本信息。
    
    参数:
        date_info: 日期信息JSON字符串，格式：
            {
                "lunar_year": "农历年",
                "lunar_month": "农历月",
                "lunar_day": "农历日"
            }
    
    返回:
        农历日期分析结果
    """
    ctx = request_context.get() or new_context(method="analyze_lunar_date")
    
    try:
        if isinstance(date_info, str):
            date_data = json.loads(date_info)
        else:
            date_data = date_info
        
        lunar_year = date_data.get("lunar_year", "")
        lunar_month = date_data.get("lunar_month", "")
        lunar_day = date_data.get("lunar_day", "")
        
        client = LLMClient(ctx=ctx)
        
        prompt = f"""分析以下农历日期的基本信息：

农历日期：{lunar_year}年{lunar_month}月{lunar_day}日

请输出JSON格式的分析结果：
```json
{{
    "lunar_date": "完整农历日期",
    "zodiac_animal": "属相",
    "month_element": "月令五行",
    "day_ganzhi": "日柱干支",
    "major_festivals": "相关节日（如有）",
    "auspiciousness": "宜忌提示",
    "folk_meaning": "民间说法"
}}
```"""
        
        response = client.invoke(
            messages=[
                SystemMessage(content="你是一位精通中国传统历法和民俗的专家。"),
                HumanMessage(content=prompt)
            ],
            model="doubao-seed-2-0-pro-260215",
            temperature=0.3,
            max_completion_tokens=3000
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
        
        return json.dumps(result, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"日期分析失败: {str(e)}"})

@tool
def calculate_compatibility(char1_bazi: str, char2_bazi: str) -> str:
    """
    计算两个角色八字的合盘相性。
    
    参数:
        char1_bazi: 角色1的八字信息
        char2_bazi: 角色2的八字信息
    
    返回:
        合盘分析结果
    """
    ctx = request_context.get() or new_context(method="calculate_compatibility")
    
    try:
        client = LLMClient(ctx=ctx)
        
        prompt = f"""请分析以下两个八字之间的相性合盘：

角色1八字：{char1_bazi}
角色2八字：{char2_bazi}

请从以下角度进行专业分析：
1. 五行相生相克关系
2. 日主之间的相互作用
3. 八字合冲刑害
4. 婚姻、事业、合作方面的相性
5. 需要注意的问题

请输出JSON格式：
```json
{{
    "compatibility_overview": "总体相性评价",
    "wuxing_interaction": {{
        "mutual_generation": ["相生的五行组合"],
        "mutual_restraint": ["相克的五行组合"],
        "balance_effect": "对平衡的影响"
    }},
    "day_master_relation": "日主关系分析",
    "hechong_result": "合冲刑害结果",
    "relationship_advice": {{
        "romance": "婚恋相性及建议",
        "career": "事业合作相性及建议",
        "friendship": "友情相性及建议"
    }},
    "warnings": ["需要注意的问题"],
    "complementary_aspects": ["互补之处"],
    "potential_challenges": ["潜在挑战"]
}}
```"""
        
        response = client.invoke(
            messages=[
                SystemMessage(content="你是一位专业的八字合盘分析师，精通五行生克与八字合冲。"),
                HumanMessage(content=prompt)
            ],
            model="doubao-seed-2-0-pro-260215",
            temperature=0.6,
            max_completion_tokens=6000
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
        
        return json.dumps(result, ensure_ascii=False)
        
    except Exception as e:
        return json.dumps({"status": "error", "message": f"合盘分析失败: {str(e)}"})
