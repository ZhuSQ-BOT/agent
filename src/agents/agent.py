"""
墨韵 - 小说创作智能体（增强版）
支持多角色创作、故事发展、命理学推算、用户偏好学习
"""
import os
import json
from typing import Annotated, Dict, Any, Optional, List
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langgraph.graph import MessagesState
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage
from coze_coding_utils.runtime_ctx.context import default_headers

from storage.memory.memory_saver import get_memory_saver

# 导入所有工具
from tools.character_tool import save_character, load_character, list_characters, delete_character
from tools.relationship_tool import save_relationships, load_relationships, add_relationship, get_character_relationships
from tools.outline_tool import generate_outline, load_outline, update_outline, list_outlines
from tools.consistency_tool import validate_consistency, track_foreshadowing, save_chapter, get_story_progress
from tools.destiny_tool import analyze_destiny, analyze_character_compatibility, generate_character_psychology_report
from tools.memory_tool import (
    save_user_preference, save_learning_interaction, load_user_preferences,
    get_preference_insights, update_style_profile, infer_preferences_from_context,
    get_recent_interactions, clear_preferences
)
from tools.mingli_tool import (
    lunar_bazi_analysis, discuss_mingli_discussion, generate_character_from_bazi,
    analyze_lunar_date, calculate_compatibility
)
from tools.npc_tool import (
    generate_npc, save_npc, list_npcs, load_npc, delete_npc, generate_batch_npcs
)
from tools.timeline_tool import (
    init_timeline, update_timeline_progress, add_character_appearance,
    add_timeline_event, get_timeline_summary, get_character_appearance_time,
    suggest_new_character_timing, reset_timeline
)

LLM_CONFIG = "config/agent_llm_config.json"

# 默认保留最近 40 轮对话 (80 条消息)，支持长程创作
MAX_MESSAGES = 80

def _windowed_messages(old: List[AnyMessage], new: List[AnyMessage]) -> List[AnyMessage]:
    """滑动窗口: 只保留最近 MAX_MESSAGES 条消息"""
    combined = add_messages(old, new)
    return list(combined)[-MAX_MESSAGES:]

class AgentState(MessagesState):
    """Agent状态，包含滑动窗口消息管理"""
    messages: Annotated[List[AnyMessage], _windowed_messages]
    current_characters: List[Dict[str, Any]]
    current_outline_id: Optional[str]
    workflow_stage: str
    learned_preferences: Dict[str, Any]

def build_agent(ctx=None):
    """
    构建增强版小说创作智能体
    
    新增能力：
    - 命理学推算（农历日期）
    - 用户偏好学习与记忆
    - 中途添加角色（支持时间线管理）
    - NPC自动生成
    - 命理学知识探讨
    """
    workspace_path = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")
    config_path = os.path.join(workspace_path, LLM_CONFIG)

    with open(config_path, 'r', encoding='utf-8') as f:
        cfg = json.load(f)

    api_key = os.getenv("COZE_WORKLOAD_IDENTITY_API_KEY")
    base_url = os.getenv("COZE_INTEGRATION_MODEL_BASE_URL")

    llm = ChatOpenAI(
        model=cfg['config'].get("model"),
        api_key=api_key,
        base_url=base_url,
        temperature=cfg['config'].get('temperature', 0.8),
        streaming=True,
        timeout=cfg['config'].get('timeout', 600),
        extra_body={
            "thinking": {
                "type": cfg['config'].get('thinking', 'enabled')
            }
        },
        default_headers=default_headers(ctx) if ctx else {}
    )

    # 收集所有工具
    tools = [
        # 角色管理
        save_character, load_character, list_characters, delete_character,
        # 关系管理
        save_relationships, load_relationships, add_relationship, get_character_relationships,
        # 大纲生成
        generate_outline, load_outline, update_outline, list_outlines,
        # 一致性验证
        validate_consistency, track_foreshadowing, save_chapter, get_story_progress,
        # 命运分析
        analyze_destiny, analyze_character_compatibility, generate_character_psychology_report,
        # 用户偏好学习
        save_user_preference, save_learning_interaction, load_user_preferences,
        get_preference_insights, update_style_profile, infer_preferences_from_context,
        get_recent_interactions, clear_preferences,
        # 命理学推算（增强）
        lunar_bazi_analysis, discuss_mingli_discussion, generate_character_from_bazi,
        analyze_lunar_date, calculate_compatibility,
        # NPC生成
        generate_npc, save_npc, list_npcs, load_npc, delete_npc, generate_batch_npcs,
        # 时间线管理
        init_timeline, update_timeline_progress, add_character_appearance,
        add_timeline_event, get_timeline_summary, get_character_appearance_time,
        suggest_new_character_timing, reset_timeline
    ]

    return create_agent(
        model=llm,
        system_prompt=cfg.get("sp"),
        tools=tools,
        checkpointer=get_memory_saver(),
        state_schema=AgentState,
    )

def create_novel_agent(ctx=None):
    """创建增强版小说创作智能体"""
    return build_agent(ctx)
