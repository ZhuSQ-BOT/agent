"""
小说创作智能体 - 集成测试
测试Agent与工具的完整集成
"""
import os
import sys

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects"), "src"))

from tools.character_tool import save_character, load_character, list_characters
from tools.relationship_tool import save_relationships, load_relationships
from tools.outline_tool import generate_outline, list_outlines
from tools.destiny_tool import analyze_destiny
import json

def test_tools():
    """测试各个工具的功能"""
    print("=" * 60)
    print("工具集成测试")
    print("=" * 60)
    
    # 1. 测试角色保存
    print("\n1. 测试角色保存...")
    test_char = {
        "name": "测试角色",
        "basic_info": {
            "birth_date": "2000年1月1日子时",
            "gender": "男",
            "appearance": "测试外貌"
        },
        "personality": {
            "mbti": "INTJ",
            "custom": "测试性格"
        },
        "destiny": {
            "fortune": "测试命运"
        },
        "summary": "这是一个测试角色"
    }
    
    result = save_character.invoke(json.dumps(test_char))
    print(f"保存结果: {result}")
    
    # 2. 测试角色列表
    print("\n2. 测试角色列表...")
    result = list_characters.invoke("")
    print(f"列表结果: {result}")
    
    # 3. 测试命运分析
    print("\n3. 测试命运分析...")
    result = analyze_destiny.invoke(
        input=json.dumps({
            "bazi": "庚辰年 丙寅月 壬午日 戊申时",
            "mbti": "INTJ",
            "custom_traits": "城府深，善于谋略"
        })
    )
    print(f"分析结果: {result[:500]}..." if len(result) > 500 else f"分析结果: {result}")
    
    # 4. 测试大纲生成
    print("\n4. 测试大纲生成...")
    result = generate_outline.invoke(
        input=json.dumps({
            "character_info": [test_char],
            "novel_type": "玄幻",
            "additional_requirements": "希望有热血成长元素"
        })
    )
    print(f"大纲结果: {result[:500]}..." if len(result) > 500 else f"大纲结果: {result}")
    
    print("\n" + "=" * 60)
    print("工具集成测试完成!")
    print("=" * 60)

if __name__ == "__main__":
    test_tools()
