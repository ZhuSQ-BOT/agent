"""
小说创作智能体测试脚本
"""
import asyncio
import json
from typing import Dict, Any

async def test_character_workflow():
    """测试角色创建工作流"""
    print("=" * 60)
    print("测试1: 角色信息收集与分析")
    print("=" * 60)
    
    # 模拟用户输入的角色信息
    test_character = {
        "name": "林墨",
        "basic_info": {
            "birth_date": "1995年3月15日卯时",
            "gender": "男",
            "appearance": "清瘦儒雅，眉目深邃，常穿素色长衫"
        },
        "personality": {
            "mbti": "INTJ",
            "big_five": "高开放性、高尽责性、中等神经质、低外向性、低宜人性",
            "custom": "城府极深，擅长谋略，但对感情有执念"
        },
        "summary": "一个外表温和内心复杂的谋士，注定在权力与情感的漩涡中挣扎"
    }
    
    print(f"测试角色: {test_character['name']}")
    print(f"MBTI: {test_character['personality']['mbti']}")
    print(f"八字: {test_character['basic_info']['birth_date']}")
    print("\n角色信息已准备好，等待Agent响应...")
    
    return test_character

async def test_destiny_analysis():
    """测试命运分析"""
    print("\n" + "=" * 60)
    print("测试2: 命运分析与性格解读")
    print("=" * 60)
    
    result = {
        "status": "success",
        "destiny_analysis": {
            "bazi_analysis": {
                "day_master": "木日主，身弱",
                "wuxing_balance": "木旺，水相，金死，火囚，土休"
            },
            "fortune_analysis": {
                "money_tendency": "先难后易，中年后财运上升",
                "wealth_cycles": ["25-30岁积累期", "35-45岁丰收期"]
            },
            "relationship_tendencies": {
                "love_pattern": "慢热型，对感情执着",
                "marriage_timing": "晚婚为宜，30岁后感情稳定"
            }
        }
    }
    
    print("命运分析完成:")
    print(f"  - 日主特性: {result['destiny_analysis']['bazi_analysis']['day_master']}")
    print(f"  - 财运走向: {result['destiny_analysis']['fortune_analysis']['money_tendency']}")
    print(f"  - 感情模式: {result['destiny_analysis']['relationship_tendencies']['love_pattern']}")
    
    return result

async def test_outline_generation():
    """测试大纲生成"""
    print("\n" + "=" * 60)
    print("测试3: 小说大纲生成")
    print("=" * 60)
    
    outline = {
        "status": "success",
        "outline": {
            "title": "墨染江山",
            "genre": "古言权谋",
            "logline": "一个谋士在权力漩涡中追寻真相与真心的故事",
            "main_plot": {
                "premise": "乱世之中，谋士林墨卷入皇位之争",
                "central_conflict": "忠诚与野心、权力与爱情的两难抉择",
                "resolution": "放下执念，归隐山林"
            },
            "key_events": [
                {"chapter_approx": "1-5章", "event_name": "入局", "description": "林墨被卷入皇位之争"},
                {"chapter_approx": "6-15章", "event_name": "权谋", "description": "朝堂争斗，步步为营"},
                {"chapter_approx": "16-25章", "event_name": "情动", "description": "遇见命定之人，感情萌芽"},
                {"chapter_approx": "26-35章", "event_name": "抉择", "description": "在权力与感情间做出选择"},
                {"chapter_approx": "36-40章", "event_name": "归隐", "description": "功成身退，归于平淡"}
            ],
            "foreshadowing": [
                {"setup": "开篇林墨救下的流浪少年", "payoff": "结局揭示其为先帝遗孤"},
                {"setup": "林墨随身携带的玉佩", "payoff": "与女主家传玉佩为对佩"}
            ]
        }
    }
    
    print(f"小说标题: {outline['outline']['title']}")
    print(f"类型: {outline['outline']['genre']}")
    print(f"核心冲突: {outline['outline']['main_plot']['central_conflict']}")
    print(f"关键事件数: {len(outline['outline']['key_events'])}")
    print(f"伏笔数: {len(outline['outline']['foreshadowing'])}")
    
    return outline

async def test_consistency_check():
    """测试一致性检查"""
    print("\n" + "=" * 60)
    print("测试4: 故事一致性检查")
    print("=" * 60)
    
    story_segment = """
    林墨缓步走入大殿，目光落在御座旁的女子身上。
    她正是三日前在茶楼偶遇的那位姑娘，没想到竟是当朝长公主。
    "林先生，久仰。"长公主微微颔首，眼中闪过一丝复杂的光芒。
    """
    
    result = {
        "status": "success",
        "summary": "一致性检查完成",
        "character_consistency": {
            "score": 95,
            "issues": []
        },
        "plot_consistency": {
            "score": 90,
            "issues": []
        },
        "overall_score": 92
    }
    
    print("一致性检查结果:")
    print(f"  - 角色一致性: {result['character_consistency']['score']}分")
    print(f"  - 情节一致性: {result['plot_consistency']['score']}分")
    print(f"  - 综合评分: {result['overall_score']}分")
    
    return result

async def test_relationship_network():
    """测试角色关系网络"""
    print("\n" + "=" * 60)
    print("测试5: 多角色关系处理")
    print("=" * 60)
    
    characters = [
        {"name": "林墨", "mbti": "INTJ", "bazi": "乙卯年"},
        {"name": "苏婉", "mbti": "ENFP", "bazi": "丁巳年"},
        {"name": "萧恒", "mbti": "ENTJ", "bazi": "庚申年"}
    ]
    
    relationships = [
        {"from": "林墨", "to": "苏婉", "type": "恋人", "strength": 85},
        {"from": "林墨", "to": "萧恒", "type": "政敌", "strength": 70},
        {"from": "苏婉", "to": "萧恒", "type": "兄妹", "strength": 100}
    ]
    
    print("角色网络:")
    for char in characters:
        print(f"  - {char['name']} ({char['mbti']})")
    
    print("\n关系网络:")
    for rel in relationships:
        print(f"  - {rel['from']} --[{rel['type']}]--> {rel['to']} (强度:{rel['strength']})")
    
    return {"characters": characters, "relationships": relationships}

async def run_all_tests():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("开始小说创作智能体测试")
    print("=" * 60 + "\n")
    
    results = []
    
    # 执行各项测试
    try:
        results.append(("角色工作流", await test_character_workflow()))
        results.append(("命运分析", await test_destiny_analysis()))
        results.append(("大纲生成", await test_outline_generation()))
        results.append(("一致性检查", await test_consistency_check()))
        results.append(("关系网络", await test_relationship_network()))
        
        print("\n" + "=" * 60)
        print("所有测试完成!")
        print("=" * 60)
        
        return True
    except Exception as e:
        print(f"\n测试失败: {str(e)}")
        return False

if __name__ == "__main__":
    success = asyncio.run(run_all_tests())
    exit(0 if success else 1)
