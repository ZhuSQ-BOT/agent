"""
墨韵 - 小说创作智能体
支持多角色创作与故事发展的专业小说创作助手
"""
import os
import json
from typing import Annotated, Dict, Any, Optional, List, Sequence
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langgraph.graph import MessagesState
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage, BaseMessage
from coze_coding_utils.runtime_ctx.context import default_headers

from storage.memory.memory_saver import get_memory_saver
from tools.character_tool import save_character, load_character, list_characters, delete_character
from tools.relationship_tool import save_relationships, load_relationships, add_relationship, get_character_relationships
from tools.outline_tool import generate_outline, load_outline, update_outline, list_outlines
from tools.consistency_tool import validate_consistency, track_foreshadowing, save_chapter, get_story_progress
from tools.destiny_tool import analyze_destiny, analyze_character_compatibility, generate_character_psychology_report

LLM_CONFIG = "config/agent_llm_config.json"

# 默认保留最近 30 轮对话 (60 条消息)，确保多轮创作上下文
MAX_MESSAGES = 60

def _windowed_messages(old: List[AnyMessage], new: List[AnyMessage]) -> List[AnyMessage]:
    """滑动窗口: 只保留最近 MAX_MESSAGES 条消息"""
    combined = add_messages(old, new)
    return list(combined)[-MAX_MESSAGES:]

class AgentState(MessagesState):
    """Agent状态，包含滑动窗口消息管理"""
    # 使用 Annotated 包装 messages 字段来实现滑动窗口
    messages: Annotated[List[AnyMessage], _windowed_messages]
    
    # 额外字段
    current_characters: List[Dict[str, Any]]
    current_outline_id: Optional[str]
    workflow_stage: str

def build_agent(ctx=None):
    """
    构建小说创作智能体
    
    返回配置好的Agent实例，具备：
    - 角色信息管理能力
    - 命运分析与性格分析能力
    - 大纲生成能力
    - 关系网络构建能力
    - 故事一致性验证能力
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
        # 角色管理工具
        save_character,
        load_character,
        list_characters,
        delete_character,
        # 关系管理工具
        save_relationships,
        load_relationships,
        add_relationship,
        get_character_relationships,
        # 大纲生成工具
        generate_outline,
        load_outline,
        update_outline,
        list_outlines,
        # 一致性验证工具
        validate_consistency,
        track_foreshadowing,
        save_chapter,
        get_story_progress,
        # 命运分析工具
        analyze_destiny,
        analyze_character_compatibility,
        generate_character_psychology_report
    ]

    return create_agent(
        model=llm,
        system_prompt=cfg.get("sp"),
        tools=tools,
        checkpointer=get_memory_saver(),
        state_schema=AgentState,
    )

# 便捷函数：快速构建Agent
def create_novel_agent(ctx=None):
    """创建小说创作智能体的便捷入口"""
    return build_agent(ctx)
