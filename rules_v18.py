# -*- coding: utf-8 -*-
"""V18.2 original game rules, extracted without desktop Tkinter UI.
All 50 card definitions, career skills, AI strategy and settlement functions
are from the uploaded original file.
"""
import random
import math
import time
from collections import Counter

ROLES = ["团子", "栗子", "石头", "啾啾", "泡泡", "锦仔", "慢慢"]


ROLE_PROFILES = {
    "团子": {
        "animal": "兔子", "faction": "烟", "job": "安梦师", "flavor": "梦境防守 / 体力经营",
        "motto": "梦可以做很久，但天总是会亮的。",
        "intro": "栖在天空小院的软耳兔，替疲惫的旅人保管好梦。她诞生于一个未实现的梦想，却悄悄寻找愿意主动醒来的人。",
        "difficulty": "入门", "play_tip": "休息积累体力，回合结束可主动决定把超过10点的体力兑换为金币。",
        "skill": "体力上限高，休息获益；能把多余体力折现为金币。",
        "accent": "#9B84C7", "icon": "☾",
    },
    "栗子": {
        "animal": "鹿", "faction": "烟", "job": "调饮师", "flavor": "醉意增收 / 高效恢复",
        "motto": "有些真心，也许不必借酒才能说出口。",
        "intro": "喜欢在石屋招待旅人的小鹿，总能听懂话语间的犹豫。诞生于一场未说出口的告白，最在意人们是否敢为真心负责。",
        "difficulty": "进阶", "play_tip": "先利用石屋饮酒状态，再安排工作赚取倍率收益。",
        "skill": "饮酒成本低；醉酒时工作增收，休息时恢复更多体力。",
        "accent": "#BE8E62", "icon": "☾",
    },
    "石头": {
        "animal": "鹰", "faction": "帆", "job": "善后师", "flavor": "核损交涉 / 精准判定",
        "motto": "不是所有破损之物，都应该被修好。",
        "intro": "在帆顶整理账册和处理事故的鹰，诞生于一座没有修完的桥。擅长核算损失，却也在学习何时该放手。",
        "difficulty": "进阶", "play_tip": "利用工作保底积累资源，再在合适时机发动俯冲。",
        "skill": "低点保底、准备状态提高胜利收益，可发动俯冲挑战。",
        "accent": "#7493C0", "icon": "➤",
    },
    "啾啾": {
        "animal": "喜鹊", "faction": "帆", "job": "驻唱歌者", "flavor": "演奏增收 / 伙伴协作",
        "motto": "没人听见的歌声，也值得好好唱完。",
        "intro": "住在大树枝间的喜鹊，是帆顶最受欢迎的小歌者。她想唱给所有人听，却更想找回自己真正喜欢的歌。",
        "difficulty": "入门", "play_tip": "优先寻找帆顶演奏机会，利用较低费用获得稳定收入。",
        "skill": "演奏费用更低，演奏和待客收入更高。",
        "accent": "#C07596", "icon": "➤",
    },
    "泡泡": {
        "animal": "贝", "faction": "江", "job": "司候师", "flavor": "天气掌控 / 出行改骰",
        "motto": "雨可能会来，却未必是一件坏事。",
        "intro": "藏在三生广场三块石头旁的贝精灵，能听见天气变化。她善于预知，却迟迟不敢替别人决定人生该走哪条路。",
        "difficulty": "进阶", "play_tip": "利用±1微调的移动骰控制地点，并调整天气倍率。",
        "skill": "能选择天气，并在回合移动骰揭晓后强制微调±1。",
        "accent": "#5CA5AB", "icon": "≈",
    },
    "锦仔": {
        "animal": "锦鲤", "faction": "江", "job": "寻缘向导", "flavor": "求缘增益 / 羁绊联动",
        "motto": "没有命中注定，也可以主动走向彼此。",
        "intro": "爱在石上画框附近游荡的小锦鲤，相信相遇会改变人生。即使缘分不够，他也想试着自己创造重逢。",
        "difficulty": "进阶", "play_tip": "先在三生广场求缘，再把缘的收益优势带入工作或战斗。",
        "skill": "求缘不耗体力；缘状态增加工作与对决收益。",
        "accent": "#5CA5AB", "icon": "≈",
    },
    "慢慢": {
        "animal": "螺", "faction": "屿", "job": "驿站侍者", "flavor": "稳定营收 / 长线发展",
        "motto": "今天如果不忙，我也想喝杯茶。",
        "intro": "背着小屋的螺精灵，总记得每位客人的习惯。很擅长照顾别人，正在练习为自己留下一个休息的下午。",
        "difficulty": "入门", "play_tip": "优先安排服务与休息，用稳定的工作加成积累金币。",
        "skill": "每次工作稳定获得额外金币，专属牌偏重续航与分红。",
        "accent": "#819A77", "icon": "⌂",
    },
}


WEATHER_MULT = {"晴": 2.5, "阴": 2, "雨": 1.5}


WEATHER_BG = {"晴": "#FFD700", "阴": "#9E9E9E", "雨": "#4A90D9"}


LOCATION_NAMES = {1: "江景驿站", 2: "帆顶", 3: "三生广场",
                  4: "石屋", 5: "石屋", 6: "宠物乐园"}


LOCATION_ICONS = {1: "🏠", 2: "⛵", 3: "🔮", 4: "🏚", 5: "🏚", 6: "🐾"}


FONT = "微软雅黑"


ASK_BATTLE_EVERY_TURN = False


WIN_COINS = 120


INIT_COINS = 40


TURN_COST = 2


CARD_TYPE_LABELS = {"battle": "战斗", "work": "工作", "rest": "休息", "op": "运营"}


RARITY_SLOTS = ("common", "rare", "epic", "legend")


TIMING_LABELS = {
    "pre_battle": "战前", "settle": "结算", "post_roll": "掷骰后",
    "pre_work": "工作前", "pre_rest": "休息前", "any": "任意时",
    "buy_card": "购卡时", "counter": "反制", "low_coins": "低金时",
    "pre_settle": "结算前", "post_rest": "休息后", "post_battle": "战后",
    "turn_start": "回合初", "pre_roll": "掷骰前", "draw": "平局时",
    "work": "工作时", "rest": "休息时",
}


RARITY_HEAD_BG = {"common": "#757575", "rare": "#1976D2",
                  "epic": "#7B1FA2", "legend": "#EF6C00"}


RARITY_TEXT = {"common": "#5F6368", "rare": "#1565C0",
               "epic": "#7B1FA2", "legend": "#D95B00"}


RARITY_ICON = {"common": "●", "rare": "◆", "epic": "✦", "legend": "★"}


RARITY_COLOR = {"common": "#9E9E9E", "rare": "#2196F3",
                "epic": "#9C27B0", "legend": "#FF9800"}


RARITY_NAME = {"common": "普通", "rare": "稀有",
               "epic": "史诗", "legend": "传说"}


PACK_PRICES = {"common": 2, "rare": 4, "epic": 7, "legend": 11}


CARD_DB = {
    101: {"name": "干粮食粮", "rarity": "common", "persist": True, "trigger": "auto",
          "timing": "pre_battle", "role": None, "type": "battle",
          "desc": "每场战斗开始时，己方全体参战者恢复1点体力。"},
    102: {"name": "麻绳结", "rarity": "common", "persist": True, "trigger": "auto",
          "timing": "settle", "role": None, "type": "battle",
          "desc": "战斗失败时，己方支付的金币减少3枚，最低为0。"},
    103: {"name": "铜哨子", "rarity": "common", "persist": True, "trigger": "active",
          "timing": "post_roll", "cd": "battle", "role": None, "type": "battle",
          "desc": "永久（每场1次）：重掷己方1人的骰子。"},
    104: {"name": "迎客铃", "rarity": "common", "persist": True, "trigger": "auto",
          "timing": "work", "role": None, "type": "work",
          "desc": "可以在帆顶选择「简易待客」，获得正常待客基础收入的75%；石屋正常待客额外+1金币。"},
    105: {"name": "棉软垫", "rarity": "common", "persist": True, "trigger": "auto",
          "timing": "rest", "role": None, "type": "rest",
          "desc": "每次驿站休息或帆顶小憩，额外恢复1点体力。"},
    106: {"name": "零钱袋", "rarity": "common", "persist": True, "trigger": "auto",
          "timing": "turn_start", "role": None, "type": "op",
          "desc": "永久：每回合开始自动获得1枚金币。"},
    107: {"name": "旧传单", "rarity": "common", "persist": True, "trigger": "auto",
          "timing": "buy_card", "role": None, "type": "op",
          "desc": "永久：卡包价格-1金币；工作收入-30%。获得未曾收藏的卡牌时，按普通/稀有/史诗/传说获得2/4/6/8金币，每回合收藏收入最多8金币。"},
    108: {"name": "平安符", "rarity": "common", "persist": True, "trigger": "active",
          "timing": "counter", "cd": "battle", "role": None, "type": "battle",
          "desc": "每场战斗可抵消敌方一次普通或稀有卡效果；若本场未反制，战败时少支付2金币。"},
    201: {"name": "精铁哨", "rarity": "rare", "persist": True, "trigger": "active",
          "timing": "post_roll", "cd": "battle", "role": None, "type": "battle",
          "desc": "永久（每场1次）：全队重掷，只有当结果更好时才替换。"},
    202: {"name": "加厚护符", "rarity": "rare", "persist": True, "trigger": "active",
          "timing": "counter", "cd": "battle", "role": None, "type": "battle",
          "desc": "永久（每场1次）：抵消敌方一次非传说卡效果。"},
    203: {"name": "待客手册", "rarity": "rare", "persist": True, "trigger": "auto",
          "timing": "work", "role": None, "type": "work",
          "desc": "每回合首次工作不消耗体力且额外+1金币，开始工作仍需要至少1体力。"},
    204: {"name": "安眠香", "rarity": "rare", "persist": True, "trigger": "auto",
          "timing": "rest", "role": None, "type": "rest",
          "desc": "驿站休息免除费用；驿站休息或帆顶小憩的恢复量翻倍。"},
    205: {"name": "商会券", "rarity": "rare", "persist": True, "trigger": "auto",
          "timing": "buy_card", "role": None, "type": "op",
          "desc": "石屋购卡展示4张候选，并可免费刷新其中1张，然后选择1张。"},
    206: {"name": "应急钱袋", "rarity": "rare", "persist": True, "trigger": "auto",
          "timing": "low_coins", "role": None, "type": "op",
          "desc": "自己回合开始若金币少于20，自动获得4金币；每局最多触发3次。"},
    301: {"name": "决胜骰子", "rarity": "epic", "persist": True, "trigger": "auto",
          "timing": "post_roll", "role": None, "type": "battle",
          "desc": "永久：每场战斗己方最高点数+1（最多算到6）。"},
    302: {"name": "保底契约", "rarity": "epic", "persist": True, "trigger": "auto",
          "timing": "settle", "role": None, "type": "battle",
          "desc": "战斗失败最多支付5金币；每回合首次战败后，额外获得普通卡二选一机会。"},
    303: {"name": "金字招牌", "rarity": "epic", "persist": True, "trigger": "auto",
          "timing": "work", "role": None, "type": "work",
          "desc": "所有工作金币收益+25%；累计完成2次工作，下次石屋购卡额外展示1张候选卡。"},
    304: {"name": "休整指令", "rarity": "epic", "persist": True, "trigger": "auto",
          "timing": "rest", "role": None, "type": "rest",
          "desc": "每次休息后获得2金币；累计休息2次后，获得一次普通或稀有卡二选一机会。"},
    401: {"name": "梦中偷闲", "rarity": "rare", "persist": True, "trigger": "auto",
          "timing": "rest", "role": "团子", "type": "rest",
          "desc": "永久：每次休息额外获得3枚金币。"},
    402: {"name": "云朵蹬步", "rarity": "rare", "persist": True, "trigger": "auto",
          "timing": "rest", "role": "团子", "type": "rest",
          "desc": "永久：团子自主兑换体力时，兑换比例由每1体力获得1金币提高至2金币；未兑换的体力可保留。"},
    403: {"name": "余粮囤积", "rarity": "epic", "persist": True, "trigger": "auto",
          "timing": "rest", "role": "团子", "type": "rest",
          "desc": "永久：体力上限+4（20→24），每次休息额外+2体力。"},
    404: {"name": "大梦初醒", "rarity": "legend", "persist": False, "trigger": "active",
          "timing": "turn_start", "role": "团子", "type": "op",
          "desc": "一次性：立刻将当前全部体力按 1:2 折现为金币（无阈值），随后体力清零。"},
    501: {"name": "醒酒一口", "rarity": "rare", "persist": True, "trigger": "auto",
          "timing": "work", "role": "栗子", "type": "work",
          "desc": "永久：醉酒时所有工作收益再 +25%（与醉酒被动叠加）。"},
    502: {"name": "回甘暖饮", "rarity": "rare", "persist": True, "trigger": "auto",
          "timing": "rest", "role": "栗子", "type": "rest",
          "desc": "永久：每次休息额外+2体力（醉酒时翻倍为+4）。"},
    503: {"name": "醉意上头", "rarity": "epic", "persist": True, "trigger": "auto",
          "timing": "pre_battle", "role": "栗子", "type": "battle",
          "desc": "永久：醉酒时战斗骰+2；若输则多赔3枚金币。"},
    504: {"name": "醉里乾坤", "rarity": "legend", "persist": False, "trigger": "active",
          "timing": "turn_start", "role": "栗子", "type": "op",
          "desc": "须处于醉酒。立即获得12金币；本回合与下回合的工作收入提高40%。"},
    601: {"name": "鹰眼", "rarity": "rare", "persist": True, "trigger": "auto",
          "timing": "work", "role": "石头", "type": "work",
          "desc": "永久：待客骰与战斗骰＜4视为4（将石头鹰眼保底3提升至4）。"},
    602: {"name": "俯冲训练", "rarity": "rare", "persist": True, "trigger": "auto",
          "timing": "any", "role": "石头", "type": "battle",
          "desc": "石头在帆顶或石屋发动俯冲只消耗1体力；每回合最多发动一次。"},
    603: {"name": "猎杀本能", "rarity": "epic", "persist": True, "trigger": "auto",
          "timing": "post_battle", "cd": "battle", "role": "石头", "type": "battle",
          "desc": "石头每回合首次主动战斗获胜后，获得一次稀有卡二选一机会。"},
    604: {"name": "鹰击长空", "rarity": "legend", "persist": False, "trigger": "active",
          "timing": "turn_start", "role": "石头", "type": "battle",
          "desc": "立即强制挑战一名对手，不消耗体力且对方不可付费免战；本次战斗点数+2，获胜战利品×1.5。"},
    701: {"name": "合唱起拍", "rarity": "rare", "persist": True, "trigger": "auto",
          "timing": "work", "role": "啾啾", "type": "work",
          "desc": "啾啾每次工作额外获得2金币；若有盟友，再额外获得2金币。"},
    702: {"name": "余音不散", "rarity": "rare", "persist": True, "trigger": "auto",
          "timing": "work", "role": "啾啾", "type": "work",
          "desc": "啾啾每次工作后随机获得1—2金币小费；累计工作2次，下次石屋购卡额外展示1张。"},
    703: {"name": "满堂喝彩", "rarity": "epic", "persist": True, "trigger": "auto",
          "timing": "work", "role": "啾啾", "type": "battle",
          "desc": "啾啾演奏额外获得3金币；累计演奏2次后，获得一次稀有卡二选一机会。"},
    704: {"name": "群星演唱会", "rarity": "legend", "persist": False, "trigger": "active",
          "timing": "turn_start", "role": "啾啾", "type": "op",
          "desc": "直到下次自己回合开始，其他玩家每次工作收入的20%转给你；累计至多获得15金币。"},
    801: {"name": "听潮识风", "rarity": "rare", "persist": True, "trigger": "auto",
          "timing": "pre_battle", "role": "泡泡", "type": "battle",
          "desc": "永久：晴天战斗己方+1，雨天战斗敌方-1。主动改天气后，获得他人待客减少收入的50%（每轮最多6币）；主动改成雨天后他人休息，你最多恢复2体力。"},
    802: {"name": "潮汐停泊", "rarity": "rare", "persist": True, "trigger": "active",
          "timing": "draw", "cd": "battle", "role": "泡泡", "type": "battle",
          "desc": "阴天或雨天被挑战时，敌方最终点数−1；平局时可结束战斗并将天气改为阴。"},
    803: {"name": "三石问天", "rarity": "epic", "persist": True, "trigger": "active",
          "timing": "pre_battle", "cd": "battle", "role": "泡泡", "type": "battle",
          "desc": "永久（每场1次）：自选一种天气效果（晴+1点/阴消对方修正/敌-1点）。"},
    804: {"name": "命定骰子", "rarity": "legend", "persist": False, "trigger": "active",
          "timing": "turn_start", "role": "泡泡", "type": "op",
          "desc": "本回合自己的工作骰及战斗骰结果按6计算；不影响移动骰。"},
    901: {"name": "缘线牵引", "rarity": "rare", "persist": True, "trigger": "auto",
          "timing": "work", "role": "锦仔", "type": "work",
          "desc": "永久：有缘时工作+2币；结盟时工作+2币。"},
    902: {"name": "锦鳞护缘", "rarity": "rare", "persist": True, "trigger": "auto",
          "timing": "settle", "role": "锦仔", "type": "battle",
          "desc": "锦仔获胜额外+3金币，失败减少3金币损失；持有缘时效果翻倍。"},
    903: {"name": "并肩同游", "rarity": "epic", "persist": True, "trigger": "active",
          "timing": "any", "cd": "turn", "role": "锦仔", "type": "op",
          "desc": "永久（每回合1次）：可免费重掷自己的一次掷骰。"},
    904: {"name": "缘定三生", "rarity": "legend", "persist": False, "trigger": "active",
          "timing": "turn_start", "role": "锦仔", "type": "op",
          "desc": "一次性：立刻获得缘；本局剩余时间缘的固定加成翻倍（+2→+4）。"},
    1001: {"name": "稳步前行", "rarity": "rare", "persist": True, "trigger": "auto",
           "timing": "post_roll", "role": "慢慢", "type": "battle",
           "desc": "永久：每场战斗若己方最高≤4点，则+1点。"},
    1002: {"name": "壳中余粮", "rarity": "rare", "persist": True, "trigger": "auto",
           "timing": "post_battle", "role": "慢慢", "type": "rest",
           "desc": "慢慢每回合首次工作后恢复1体力；战斗获胜恢复2体力，失败恢复1体力。"},
    1003: {"name": "小费罐", "rarity": "epic", "persist": True, "trigger": "auto",
           "timing": "work", "role": "慢慢", "type": "work",
           "desc": "慢慢每次工作额外获得3金币；累计工作2次后，下次石屋可免费获取普通卡二选一。"},
    1004: {"name": "宾至如归", "rarity": "legend", "persist": False, "trigger": "active",
           "timing": "turn_start", "role": "慢慢", "type": "op",
           "desc": "接下来3个自己的回合，结束时获得其他存活玩家金币总和的3%，每次最多10金币。"},
    1101: {"name": "百业兴隆", "rarity": "legend", "persist": False, "trigger": "active", "timing": "turn_start", "role": None, "type": "work", "desc": "下一次和再下一次工作收入各提高50%；完成第二次工作时获稀有卡二选一。"},
    1102: {"name": "万物回春", "rarity": "legend", "persist": False, "trigger": "active", "timing": "turn_start", "role": None, "type": "rest", "desc": "立刻恢复全部体力；若发动前体力已满额外+4金币；之后两次休息各额外+4金币。"},
    1103: {"name": "凯旋之约", "rarity": "legend", "persist": False, "trigger": "active", "timing": "turn_start", "role": None, "type": "battle", "desc": "立即无消耗强制挑战一名合法目标，己方本场点数+1；获胜得史诗卡二选一，战败得普通卡二选一。"},
    1104: {"name": "星河秘藏", "rarity": "legend", "persist": False, "trigger": "active", "timing": "turn_start", "role": None, "type": "op", "desc": "选择两个不同的非传说稀有度，各展示3张候选，并分别获得其中1张。"},
}


COMMON_POOL = [101, 102, 103, 104, 105, 106, 107, 108]


SHARED_LEGEND_POOL = [1101, 1102, 1103, 1104]


RARE_COMMON_POOL = [201, 202, 203, 204, 205, 206]


EPIC_COMMON_POOL = [301, 302, 303, 304]


ROLE_RARE_POOL = {
    "团子": [401, 402], "栗子": [501, 502], "石头": [601, 602],
    "啾啾": [701, 702], "泡泡": [801, 802], "锦仔": [901, 902],
    "慢慢": [1001, 1002],
}


ROLE_EPIC_POOL = {
    "团子": [403], "栗子": [503], "石头": [603], "啾啾": [703],
    "泡泡": [803], "锦仔": [903], "慢慢": [1003],
}


ROLE_LEGEND_POOL = {
    "团子": [404], "栗子": [504], "石头": [604], "啾啾": [704],
    "泡泡": [804], "锦仔": [904], "慢慢": [1004],
}


FACTION_ROLES = {
    "江": ("泡泡", "锦仔"), "帆": ("石头", "啾啾"),
    "烟": ("团子", "栗子"), "屿": ("慢慢",),
}


BOT_IDENTITIES = {
    "江": ("AI·澜澜", "善用天气与缘，关注资源窗口"),
    "帆": ("AI·小帆", "喜欢演奏、进攻与团队配合"),
    "烟": ("AI·雾芽", "偏向体力经营与时机爆发"),
    "屿": ("AI·小屿", "偏向稳健收益和风险控制"),
}


class GameClosed(Exception):
    """Expected interruption when the player confirms leaving the game."""


class Player:
    _next_id = 100

    def __init__(self, name, role, is_bot=False):
        self.is_bot = bool(is_bot)
        self.brain = None
        Player._next_id += 1
        self.id = Player._next_id
        self.name = name
        self.role = role
        self.coins = INIT_COINS
        self.max_stamina = 20 if role == "团子" else 8
        self.stamina = 12 if role == "团子" else self.max_stamina
        self.ally_id = None
        self.has_yuan = False
        self.drunk = False
        self.repair = False
        self.alive = True
        self.location_id = None
        self.quest_attempts = 0
        self.qiuyuan_used = False
        self.quest_this_round = 0
        self.last_break_round = -999
        self.pet_used_this_turn = False
        self.hand_cards = []
        self.max_hand = len(RARITY_SLOTS)  # 普通/稀有/史诗/传说各一张；不限制效果类型
        self.used_legend = False
        self.loan_debt = 0
        self.double_weather = False
        self.cards_used_this_battle = set()
        self.card_cd_turn = set()
        self.month_dream_active = False
        self.weather_free = False
        self.zui_active_turns = 0
        self.zui_active_now = False
        self.bin_active_turns = 0
        self.qunxing_active = False
        self.mingding_active = False
        self.bought_card_this_turn = False
        self.dive_used_this_turn = 0
        self.ascend_used_this_turn = False
        self.yuan_doubled = False
        self.perm_403_applied = False
        self.pray_used_this_turn = False
        self.free_discovery_this_turn = False
        self.work_used_this_turn = 0
        self.work_total = 0
        self.rest_total = 0
        self.play_total = 0
        self.battle_won_this_turn = 0
        self.collection_seen = set()
        self.collection_reward_this_turn = 0
        self.shop_credit = 0
        self.store_bonus_choices = 0
        self.emergency_uses = 0
        self.prosper_remaining = 0
        self.rebirth_rest_remaining = 0
        self.legend_challenge_kind = None
        self.tide_coins_this_round = 0
        self.tide_stamina_this_round = 0
        self.tide_rewarded_victims = set()
        self.in_work_payment = False


class BotBrain:
    """轻量、可解释的状态评估 AI；不偷看未揭示的骰点或玩家私有选项。"""

    def __init__(self, app, player):
        self.app = app
        self.p = player
        self.rng = random.Random(random.randrange(1 << 30))
        self.faction = ROLE_PROFILES[player.role]["faction"]
        self.risk = {"帆": 0.80, "江": 0.64, "烟": 0.48, "屿": 0.33}[self.faction]
        self.risk = min(.95, max(.10, self.risk + self.rng.uniform(-.12, .12)))
        self.last_reason = ""
        self.nights_this_turn = 0
        self.last_market_visit = -1
        self.purchase_goal = "work"

    @property
    def opponents(self):
        return [q for q in self.app.players if q.alive and q is not self.p]

    def on_turn_start(self):
        self.nights_this_turn = 0
        p = self.p
        deficit = max(0, p.max_stamina-p.stamina)
        human = getattr(self.app, "human_player", None)
        leading = max((o.coins for o in self.opponents), default=p.coins)
        if p.stamina < 3 or (p.role == "团子" and deficit >= 6):
            self.purchase_goal = "rest"
        elif leading >= 95 and (self.faction in ("帆", "江") or (human and human.coins >= 100)):
            self.purchase_goal = "battle"
        elif len(p.hand_cards) <= 2:
            self.purchase_goal = "op"
        else:
            self.purchase_goal = "work"

    def _noise(self, scale=1.0):
        return self.rng.uniform(-scale, scale)

    def _leader(self):
        return max((o.coins for o in self.opponents), default=0)

    def _reason(self, reason):
        self.last_reason = reason
        return reason

    def card_value(self, cid):
        p = self.p
        info = CARD_DB.get(cid, {})
        if not info:
            return -99.0
        rarity = {"common": 2.0, "rare": 3.8, "epic": 5.6, "legend": 6.6}.get(info.get("rarity"), 1)
        t = info.get("type")
        bonus = {"work": 1.5, "rest": .8, "battle": .7, "op": 1.4}.get(t, 0)
        if t == self.purchase_goal:
            bonus += 2.1
        if p.stamina <= 3 and t == "rest":
            bonus += 2.5
        if self._leader() >= 100 and t == "battle":
            bonus += 1.0
        if p.role == "团子" and cid in (105, 204, 401, 402, 403, 404):
            bonus += 3.5
        elif p.role == "栗子" and cid in (501, 502, 503, 504, 104, 203, 303):
            bonus += 2.6
        elif p.role == "石头" and cid in (103, 201, 301, 601, 602, 603, 604):
            bonus += 3.0
        elif p.role == "啾啾" and cid in (104, 203, 303, 701, 702, 703, 704):
            bonus += 3.0
        elif p.role == "泡泡" and cid in (801, 802, 803, 804, 107, 205):
            bonus += 2.5
        elif p.role == "锦仔" and cid in (901, 902, 903, 904, 103, 205):
            bonus += 2.7
        elif p.role == "慢慢" and cid in (106, 104, 203, 303, 1001, 1002, 1003, 1004):
            bonus += 3.0
        # 不让机器人只追逐稀有度，而完全忽视廉价联动卡。
        if cid == 104:
            bonus += 4.0 if p.role in ('啾啾','慢慢','栗子') else 2.0
        if cid == 203:
            bonus += 4.3
        elif cid == 204:
            bonus += 2.9
        elif cid == 205 and len(p.hand_cards) <= 4:
            bonus += 3.0
        elif cid == 107 and self.app.round <= 5:
            bonus += 3.0 if p.coins>=25 else 1.5
        if not info.get("persist", True):
            bonus -= 1.3
        if cid in p.hand_cards:
            bonus -= 7.0
        if cid==205 and 107 in p.hand_cards:
            bonus += 3.5
        if cid==303 and 104 in p.hand_cards:
            bonus += 3.0
        if len(p.hand_cards) >= p.max_hand:
            bonus -= 0.25  # 四个稀有度卡槽已满，仍可通过同稀有度替换优化牌组
        return rarity + bonus

    def target(self, candidates, purpose="battle"):
        if not candidates:
            return None
        p = self.p
        leader = max((q.coins for q in self.app.players if q.alive), default=0)
        human = getattr(self.app, "human_player", None)
        ranked = []
        for q in candidates:
            if purpose == "ally":
                score = 5 + (65-q.coins)*.05 + (q.stamina/max(1,q.max_stamina)) * 2
                if q.coins >= WIN_COINS-10:
                    score -= 25  # 不轻易让领先者通过结盟直接获胜。
                if q is human:
                    score += .5
            else:
                score = 3 + q.coins*.10 + (leader <= q.coins)*2.5
                if q.stamina <= 2:
                    score += 1.7
                if p.stamina <= 2 and q.stamina >= 6:
                    score -= 1.1
                if q is human:
                    score += .8  # 偶尔挑战玩家，但不强制围攻。
                if q.ally_id is not None:
                    score -= 1.0
            ranked.append((score + self._noise(2.2), q))
        ranked.sort(key=lambda x: -x[0])
        return ranked[0][1]

    def _action_score(self, prompt, key):
        p = self.p
        stamina_need = max(0, p.max_stamina-p.stamina)
        hand_n = len(p.hand_cards)
        coins = p.coins
        leader = self._leader()
        reserve = 12 if coins < 60 else (15 if leader >= 95 else 9)
        if prompt == "江景驿站":
            scores = {
                "rest": (-4 if stamina_need == 0 else 2.5) + stamina_need*1.65 + (4 if p.role == "团子" and stamina_need > 0 else 0)
                        + (2 if 204 in p.hand_cards else 0) - (6 if coins < reserve and 204 not in p.hand_cards else 0),
                "stay": (5 + self.risk*4 if p.stamina >= 6 and self.nights_this_turn == 0
                         else -20),
                "idle": 0.8 + (4 if p.stamina>=p.max_stamina and coins<=5 else 0),
            }
            return scores.get(key, -40), "根据体力储备评估休息或再行动的收益"
        if prompt == "帆顶":
            scores = {
                "serve_simple": 10.0 + (3 if 203 in p.hand_cards else 0) + (3 if p.stamina<=2 else 0),
                "dive_sail": 10.0 + self.risk*4,
                "rest": 1.8 + min(5, stamina_need)*2.2 + (2 if p.role == "团子" else 0),
                "play": 11 + (4 if p.role == "啾啾" else 0) + (1 if 203 in p.hand_cards else 0)
                        - (4 if coins < reserve else 0) - (5 if p.stamina <= 1 else 0),
                "repair": 6.4 + (2 if leader >= 60 else 0) - (5 if p.stamina <= 2 else 0),
            }
            return scores.get(key, -40), "比较演奏收入、恢复体力和预备状态的价值"
        if prompt == "三生广场":
            scores = {
                "divine": 3.0 + (9.5 if p.role == "泡泡" and self.app.weather == "雨"
                                  else 6.0 if p.role == "泡泡" and self.app.weather == "阴" else 0),
                "quest": (16.5 if p.role == "锦仔" else 5.2) + (2 if p.coins >= 60 else 0)
                         - (4 if p.stamina <= 4 and p.role != "锦仔" else 0),
                "pray": 6.8 + (5 if hand_n < 2 else 2 if hand_n < 4 else -3)
                        + (1 if p.stamina >= 5 else -2)
                        - (7 if p.stamina <= 1 else 0),
            }
            return scores.get(key, -40), "在求缘收益、天气控制与祈福补牌之间权衡"
        if prompt == "石屋":
            cash_need = 6 if leader >= 100 else 0
            scores = {
                "chat": 1.5 + stamina_need*1.9 + (1 if p.role == "团子" else 0),
                "serve": 11 + (3 if 203 in p.hand_cards else 0) + cash_need
                         - (8 if p.stamina <= 1 else 0),
                "buy_card": (9 if hand_n < 2 else 6.5 if hand_n < 4 else 2.0)
                            + (3 if self.app.round <= 3 and hand_n < 4 else 0)
                            - (5 if coins < 18 else 0) - (7 if coins >= 105 else 0),
                "drink": (12.7 + (2 if 501 in p.hand_cards or 503 in p.hand_cards else 0)
                          if not p.drunk and self.app.round <= 8 else -4)
                         - (6 if coins < 18 else 0),
                "dive": 8.5 + self.risk*4 + (3 if leader >= 85 else 0)
                         - (7 if p.stamina <= 3 else 0),
            }
            return scores.get(key, -40), "根据金币领先情况、体力与卡组成型进度决策"
        if prompt == "宠物乐园":
            scores = {
                "battle": 8 + self.risk*4 + (3 if leader >= 94 else 0)
                          - (5 if p.stamina <= 2 else 0),
                "ally": 8.2 + (2.1 if self.app.round <= 4 else -1.6)
                        + (1.3 if p.role in ("啾啾", "锦仔") else 0)
                        - (3 if leader >= 112 else 0),
                "break": 2.5 + (4 if self.app.get_ally(p) is not None
                                  and self.app.get_ally(p).coins >= 110 else 0),
                "pass": 1.8 + (4 if p.stamina < 2 else 0),
            }
            return scores.get(key, -40), "评估对手威胁、体力风险及联盟机会"
        if prompt == "石屋卡牌商店":
            costs = {r:max(1,cost-(1 if 107 in p.hand_cards else 0)) for r,cost in PACK_PRICES.items()}
            if key == "back":
                return -1, "暂时不购买，保留金币"
            if key not in PACK_PRICES:
                return -30, "无效选项"
            if coins < costs[key] or (key == "legend" and p.used_legend):
                return -40, "支付条件不满足"
            score = {"common":2.0, "rare":5.0, "epic":5.8, "legend":4.2}[key]
            score += {"common":2.0, "rare":2.2, "epic":.9, "legend":.0}[key] if hand_n <= 2 else 0
            if key == "legend" and self.app.round >= 3 and not p.used_legend:
                score += 1.4
            if key == "rare" and (self.faction == "烟" or self.faction == "屿"):
                score += 1.0
            if key == "epic" and p.coins >= 50:
                score += 1.0
            if key in ("epic", "legend") and p.coins < 50:
                score -= 2.8
            if coins-costs[key] < reserve:
                score -= 10
            owned = {CARD_DB[cid]["rarity"] for cid in p.hand_cards}
            if key not in owned:
                score += 3.0  # 优先填补尚未装备的稀有度槽
            else:
                score -= 1.8  # 槽位已占用，只能购买来比较与替换
            if hand_n >= p.max_hand:
                score -= 0.7  # 满槽也允许优化，但不要盲目花钱
            if coins >= 110:
                score -= 8
            return score, "优先补齐缺失的普通/稀有/史诗/传说槽，再按价格与流派评估替换"
        if "泡泡预知" in prompt:
            try:
                dest = int(key)
            except ValueError:
                return -15, "无法判断地点"
            options = {1:3, 2:8, 3:8.5 if p.role in ("锦仔","泡泡") else 6,
                       4:10, 5:10, 6:8.5}
            if p.stamina <= 2:
                options[1] += 5; options[2] += 5; options[4] -= 2; options[5] -= 2
            if len(p.hand_cards) <= 2 and p.coins >= 16:
                options[4] += 3; options[5] += 3
            if leader >= 110 and p.stamina >= 2:
                options[6] += 4
            return options.get(dest, 0), "利用预知改骰选择更合适的目的地"
        if "泡泡选择天气" in prompt:
            weather = {"晴": 9, "阴": 4.7, "雨": 2.5}
            if leader >= 100 and p.coins <= 70:
                weather = {"晴": 6.5, "阴": 6.0, "雨": 4.2}
            return weather.get(key, 0), "选择更适合当前经营形势的天气"
        if "三石问天" in prompt:
            return {"晴": 7, "阴": 6.2, "雨": 6.4}.get(key, 0), "压制敌方优势或增强自身骰点"
        # 常规二选一的逻辑由 decide_yes_no 处理。
        return (0.0 if key in ("back", "none") else 1.0), "依据当前资源与风险作出选择"

    def decide_choice(self, prompt, options, context=None):
        if not options:
            return None, self._reason("没有可操作选项")
        keys = {str(k) for k,_ in options}
        if keys == {"y", "n"}:
            yes, why = self.decide_yes_no(prompt, context)
            return ("y" if yes else "n"), self._reason(why)
        if "目标" in prompt and all(str(key).isdigit() for key,_ in options):
            candidates = [q for q in self.app.players if str(q.id) in keys]
            target = self.target(candidates, "ally" if "结盟" in prompt else "battle")
            if target:
                return str(target.id), self._reason("根据可获得战利品与风险评估目标")
        scored=[]
        for key,label in options:
            value, why=self._action_score(prompt, str(key))
            scored.append((value+self._noise(1.6), str(key), why))
        scored.sort(reverse=True)
        choice=scored[0]
        if prompt == "江景驿站" and choice[1] == "stay":
            self.nights_this_turn += 1
        return choice[1], self._reason(choice[2])

    def decide_yes_no(self, prompt, context=None):
        p=self.p
        ctx=context or {}
        if '石屋交易' in prompt:
            return (not p.bought_card_this_turn and p.coins>=12 and (len(p.hand_cards)<3 or self.app.round<=5)), '优先完善稀有度装备槽'
        if "抵消" in prompt:
            info=CARD_DB.get(ctx.get("incoming_card"), {})
            important=info.get("rarity") in ("rare", "epic", "legend")
            return self.rng.random() < (.94 if important else .70), "衡量对方卡牌的威胁后决定是否消耗反制次数"
        if "应战" in prompt:
            # 守方也有出牌能力和同盟援护；低体力时更偏向付钱撤退。
            strength=(1.2 if p.role=="石头" else 0) + (1.3 if 301 in p.hand_cards else 0)
            strength+=(1 if 103 in p.hand_cards or 201 in p.hand_cards else 0)
            strength+=(1.2 if self.app.get_ally(p) is not None else 0)
            chance=.64 + strength*.08 + self.risk*.08 - (0.35 if p.stamina==0 else 0)
            if p.coins >= 95:
                chance += .1
            return self.rng.random()<min(.95,max(.1,chance)), "综合手牌、同盟与体力决定迎战或付费避战"
        if "接受结盟" in prompt:
            gain=10
            return self.rng.random()<(.92 if p.coins+gain < WIN_COINS else .75), "比较结盟收益和后续合作价值"
        if "加入战斗" in prompt:
            return self.rng.random()<(.96 if p.stamina < 5 else .70), "根据同盟责任和自身体力决定是否支援"
        if "并肩同游" in prompt:
            # 允许机器人在被挑战时也合理使用自己的一次免费重投。
            values=ctx.get("shown_values", [])
            if not values:
                return False, "暂无需重投的骰子"
            mx=max(values)
            chance={1:.98,2:.92,3:.75,4:.42,5:.18,6:.01}.get(mx, .3)
            if ctx.get("phase") == "battle" and ctx.get("enemy_max",0)>=mx:
                chance+=.16
            return self.rng.random()<min(1,chance), "点数偏低时尝试重投，保留高点数"
        if "潮汐停泊" in prompt:
            return self.rng.random()<(.45 if p.coins>=65 else .18), "评估平局止损是否优于继续冒险"
        return self.rng.random()<.55, "采用带有一定随机性的保守决策"

    def decide_card(self, prompt, card_ids, allow_none=False, context=None):
        ids=list(card_ids)
        if not ids:
            return None, self._reason("无卡可选")
        p=self.p
        ctx=context or {}
        if "同稀有度卡替换" in prompt and len(ids) >= 2:
            old, new = ctx.get("swap_old", ids[0]), ctx.get("swap_new", ids[1])
            old_score = self.card_value(old) + (7.0 if old in p.hand_cards else 0.0)
            new_score = self.card_value(new)
            # 已生效的稳定牌略有惯性；急需资金/体力时，仍会换成有用的新牌。
            threshold = (0.8 if CARD_DB[old].get("persist") else 0.2)
            if new_score > old_score + threshold + self._noise(0.35):
                return new, self._reason(f"同稀有度替换：新卡适配 {new_score:.1f} > 旧卡 {old_score:.1f}，决定替换")
            return old, self._reason(f"同稀有度替换：现有卡更适合当前流派，保留旧卡")
        if "弃" in prompt or "手牌已满" in prompt:
            # 牌满时弃掉最低协同收益的卡，优先去重。
            ranked=sorted(ids, key=lambda cid: (self.card_value(cid) - (4 if ids.count(cid)>1 else 0), self._noise(.7)))
            cid=ranked[0]
            return cid, self._reason("手牌已满：舍弃与当前流派协同最弱的牌")
        if ("商会券" in prompt or "卡包" in prompt or "奖励" in prompt
                or "祈福" in prompt or "开局" in prompt or "星河" in prompt):
            cid=max(ids,key=lambda k:self.card_value(k)+self._noise(.6))
            return cid, self._reason("商会券二选一：保留更符合自身职业与资源需求的牌")
        if allow_none:
            timing=ctx.get("timing","")
            scored=[]
            for cid in ids:
                info=CARD_DB.get(cid,{})
                score=1.0+self._noise(.8)
                if timing == "turn_start":
                    if cid==404:
                        score = 12 if p.stamina>=12 else 5 if p.stamina>=8 else -9
                        if p.coins>=110 and p.stamina>=5:
                            score=30
                    elif cid==504:
                        score=9 if p.drunk and p.coins<95 else -15
                    elif cid==604:
                        score=9 if self._leader()>=55 else 2 if self._leader()>=30 else -8
                    elif cid==704:
                        score=8.4 if len(self.opponents)>=2 and self.app.round>=2 else 4
                    elif cid==804:
                        score=8.0 if self.app.round>=2 or self._leader()>=70 else 5
                    elif cid==904:
                        score=8 if not p.has_yuan else -9
                    elif cid==1004:
                        score=9.2 if self.app.round<=12 else 5
                elif timing == "pre_battle":
                    score=7 if cid==803 else (5.2 if cid in (101,801) else 2.2)
                elif timing == "post_roll":
                    own=ctx.get("max_val",0); enemy=ctx.get("enemy_max",0)
                    if cid==103:
                        score=8.0 if own<=3 or (own<enemy and own<=4) else -7
                    elif cid==201:
                        score=10 if own<=3 or (own<enemy and own<=5) else -8
                    elif cid==903:
                        score=8 if own<=3 else -8
                    else:
                        score=5.5 if own<enemy else 2.0
                elif timing in ("pre_settle", "settle"):
                    score=9 if ctx.get("is_win") is not None else 5
                elif timing in ("pre_work", "pre_rest"):
                    score=6
                if info.get("rarity")=="legend" and not info.get("persist", True):
                    score-=1.0 if p.coins<80 else 0
                scored.append((score,cid))
            scored.sort(reverse=True)
            if scored and scored[0][0]>=3.3:
                return scored[0][1], self._reason("选择能在当前时机提升胜率或收益的技能卡")
            return None, self._reason("本次暂不出牌，保留技能留待更有价值的时机")
        cid=max(ids,key=lambda k:self.card_value(k)+self._noise(.4))
        return cid, self._reason("选择匹配当前职业流派的卡牌")


def roll():
    return random.randint(1, 6)


class MobileRules:

    def _take_snapshot(self):
        return {id(q):(q.coins,q.stamina,list(q.hand_cards),q.alive) for q in self.players}


    def _record_calc(self,message):
        if self._turn_logging:
            self._calculation_lines.append(str(message))


    def _turn_receipt(self,p):
        if not self._turn_before:return
        before=self._turn_before
        lines=[]
        for q in self.players:
            if id(q) not in before:continue
            c,s,cards,alive=before[id(q)]
            dc=q.coins-c
            ds=q.stamina-s
            gained=Counter(q.hand_cards)-Counter(cards)
            lost=Counter(cards)-Counter(q.hand_cards)
            added=[CARD_DB.get(cid,{}).get("name",str(cid)) for cid,n in gained.items() for _ in range(n)]
            gone=[CARD_DB.get(cid,{}).get("name",str(cid)) for cid,n in lost.items() for _ in range(n)]
            part=f"{q.name}（{q.role}）：金币 {c}→{q.coins} ({dc:+d})；体力 {s}→{q.stamina} ({ds:+d})"
            if added:part+=f"；获得卡 {'、'.join(added)}"
            if gone:part+=f"；失去卡 {'、'.join(gone)}"
            if not q.alive and alive:part+="；本回合破产"
            lines.append(part)
        detail=[]
        if self._calculation_lines:
            detail.append("【逐项公式/结算明细】")
            detail.extend(self._calculation_lines)
        detail.append("【本回合事件记录】")
        detail.extend(self._turn_log_lines[-36:])
        self.last_settlement=(f"第{self.round}轮 · {p.role}（{p.name}）回合结算",lines,detail)
        if self.single_challenge and getattr(p, "is_bot", False):
            baseline=self._turn_before.get(id(p))
            if baseline:
                summary=(f"第{self.round}轮 · 🤖 {p.name}（{p.role}）结束："
                         f"金币 {baseline[0]}→{p.coins} ({p.coins-baseline[0]:+d})；"
                         f"体力 {baseline[1]}→{p.stamina} ({p.stamina-baseline[1]:+d})；"
                         f"卡槽 {len(p.hand_cards)}/4")
                self.log(summary + "；顶部可查看最近结算")
                self._push_ai_event(summary)
                self.show_status(f"🤖 {p.name} 回合结果",
                                 f"金币 {p.coins-baseline[0]:+d} · 体力 {p.stamina-baseline[1]:+d} · 已装 {len(p.hand_cards)}/4")
                self._ai_delay({"慢速":1700,"标准":1200,"快速":630}.get(self.ai_speed,1200))
            return
        self._open_settlement(self.last_settlement)


    def choose_target(self, prompt, candidates, actor=None):
        if not candidates:
            return None
        actor = actor if actor is not None else self.focus_player
        if self.single_challenge and actor is not None and getattr(actor, "is_bot", False):
            purpose = "ally" if "结盟" in prompt else "battle"
            chosen = actor.brain.target(candidates, purpose)
            self._announce_bot(actor, f"目标：{chosen.name}",
                               "综合对手金币、体力、同盟和胜利威胁选择目标",prompt)
            return chosen
        if len(candidates) == 1:
            self.log(f"自动选择目标：{candidates[0].name}")
            return candidates[0]
        opts = [(str(x.id), f"{x.name}（{x.role}）") for x in candidates]
        chosen = self.wait_for_choice(prompt, opts)
        for x in candidates:
            if str(x.id) == chosen:
                return x
        return None


    def get_card_info(self, card_id):
        return CARD_DB.get(card_id, {})


    def get_usable_cards(self, p, timing, context=None):
        usable = []
        for cid in p.hand_cards:
            info = self.get_card_info(cid)
            if info.get("timing") != timing:
                continue
            if info.get("trigger") == "auto":
                continue
            if cid == 504 and not p.drunk:
                continue
            ally = self.get_ally(p)
            if cid == 604 and not any(q is not p and q.alive
                                      and (ally is None or q is not ally)
                                      for q in self.players):
                continue
            if info["rarity"] == "legend" and p.used_legend and not info.get("persist"):
                continue
            cd = info.get("cd")
            if cd == "battle" and cid in p.cards_used_this_battle:
                continue
            if cd == "turn" and cid in p.card_cd_turn:
                continue
            usable.append(cid)
        return usable


    def add_card_to_hand(self,p,card_id):
        if card_id not in CARD_DB:return False
        if card_id in self.used_unique_cards:return False
        if any(card_id in q.hand_cards for q in self.players):
            self.log(f'🎴 唯一卡【{CARD_DB[card_id]["name"]}】已被其他玩家占有')
            return False
        if card_id in self.card_cooldowns and self.round<self.card_cooldowns[card_id]:
            return False
        info=CARD_DB[card_id]
        old=next((cid for cid in p.hand_cards if CARD_DB[cid]['rarity']==info['rarity']),None)
        if old is not None:
            result=self.wait_for_card_choice(f'{RARITY_NAME[info["rarity"]]}卡槽替换',
                          [old,card_id],values=['keep','replace'],
                          header='保留旧卡 / 装备新卡（放弃新卡得购卡优惠）',actor=p,
                          context={'swap_old':old,'swap_new':card_id})
            if result!='replace':
                p.shop_credit=min(4,p.shop_credit+2)
                self.log(f'🎴 {p.name}保留旧卡，放弃{info["name"]}，下次购卡优惠累计{p.shop_credit}金币')
                return False
            p.hand_cards.remove(old)
            self.card_cooldowns[old]=self.round+2
        p.hand_cards.append(card_id)
        self._sync_inventory_effects(p)
        self._collection_reward(p,card_id)
        self.audio.play('legend' if info['rarity']=='legend' else 'card')
        self.log(f'🎴 {p.name}获得唯一卡【{info["name"]}】')
        self.update_display()
        return True


    def _sync_inventory_effects(self, p):
        """拥有403期间+4体力上限，弃掉最后一张后立即撤销。"""
        should_apply = (p.role == "团子" and 403 in p.hand_cards)
        if should_apply != p.perm_403_applied:
            p.max_stamina += (4 if should_apply else -4)
            p.perm_403_applied = should_apply
            p.stamina = min(p.stamina, p.max_stamina)
            self.log(f"🎴 余粮囤积：体力上限调整为 {p.max_stamina}")


    def discard_card_manual(self, p):
        if len(p.hand_cards) == 0:
            return
        chosen = self.wait_for_card_choice(
            "主动卸下卡牌，点击要移除的卡", list(p.hand_cards),
            values=[str(cid) for cid in p.hand_cards],
            header=f"🎴 {p.name} · 点击卸下一个卡槽", actor=p)
        cid = int(chosen)
        p.hand_cards.remove(cid)
        self.card_cooldowns[cid]=self.round+2
        self._sync_inventory_effects(p)
        self.log(f"🗑 {p.name} 弃置了 {self.get_card_info(cid)['name']}")


    def use_card_by_id(self, p, card_id, context=None):
        if card_id not in p.hand_cards:
            return False
        info = self.get_card_info(card_id)
        if context is None:
            context = {}
        if info["rarity"] == "legend" and not info.get("persist"):
            if p.used_legend:
                self.log(f"⚠ {p.name} 本局已使用过传说卡")
                return False
        cd = info.get("cd")
        if cd == "battle" and card_id in p.cards_used_this_battle:
            self.log(f"⚠ {card_id} 本场已使用过")
            return False
        if cd == "turn" and card_id in p.card_cd_turn:
            self.log(f"⚠ {card_id} 本回合已使用过")
            return False
        if (info.get("timing") in ("pre_battle", "post_roll", "pre_settle")
                and info.get("rarity") != "legend"):
            opponents = context.get("opponents", [])
            for opp in opponents:
                for cid in (108, 202):
                    if cid not in opp.hand_cards:
                        continue
                    if cid in opp.cards_used_this_battle:
                        continue
                    oinfo = self.get_card_info(cid)
                    if cid == 108 and info["rarity"] not in ("common", "rare"):
                        continue
                    if self.wait_for_yes_no(
                            f"{opp.name} 用【{oinfo['name']}】抵消 {info['name']}？",
                            actor=opp, context={"incoming_card":card_id}):
                        opp.cards_used_this_battle.add(cid)
                        self.last_item_effect = (
                            f"{opp.name} 使用 → [{RARITY_NAME[oinfo['rarity']]}] "
                            f"{oinfo['name']}：抵消 {info['name']}")
                        self.log(f"🛡 {oinfo['name']} 抵消了 {info['name']}")
                        if hasattr(self, "_battle_action_notes"):
                            self._battle_action_notes.append(
                                f"{opp.name}的{oinfo['name']}抵消了{p.name}的{info['name']}")
                        self.update_display()
                        return False
        effect_ok = self._apply_card_effect(p, card_id, context)
        if effect_ok is False:
            self.update_display()
            return False
        if getattr(self, "_battle_action_notes", None) is not None:
            self._battle_action_notes.append(f"{p.name}发动【{info['name']}】")
        if info["rarity"] == "legend" and not info.get("persist"):
            p.used_legend = True
        if info.get("persist"):
            if cd == "battle":
                p.cards_used_this_battle.add(card_id)
            elif cd == "turn":
                p.card_cd_turn.add(card_id)
        else:
            p.hand_cards.remove(card_id)
            self.used_unique_cards.add(card_id)
            self._sync_inventory_effects(p)
        rarity = RARITY_NAME.get(info.get("rarity", "common"), "")
        tag = "永久" if info.get("persist") else "一次性"
        effect_text = f"[{rarity}·{tag}] {info['name']}：{info.get('desc', '')}"
        self.last_item_effect = f"{p.name} 使用 → {effect_text}"
        self.log(f"🎴 {effect_text}")
        self.audio.play('legend' if info.get('rarity') == 'legend' else 'card')
        self.feedback(f'{p.role}发动卡牌：{info["name"]}')
        self.update_display()
        return True


    def _apply_post_battle_autos(self, winner_team, loser_team):
        for m in winner_team:
            if 1002 in m.hand_cards:
                m.stamina = min(m.max_stamina, m.stamina + 2)
        for m in loser_team:
            if 1002 in m.hand_cards:
                m.stamina = min(m.max_stamina, m.stamina + 1)


    def _apply_settle_autos(self, winner_team, loser_team, total, B):
        self._settle_notes = []
        if any(102 in m.hand_cards for m in loser_team):
            before = total
            total = max(0, total - 3)
            self.log("🎴 麻绳结：失败少赔 3 币")
            self._settle_notes.append(f"麻绳结减免{before - total}币")
        if any(302 in m.hand_cards for m in loser_team):
            before = total
            total = min(total, 5)
            self.log("🎴 保底契约：失败最多赔 5 币")
            if before > total:
                self._settle_notes.append(f"保底契约再减免{before - total}币")
        for m in loser_team:
            if 902 in m.hand_cards:
                total = max(0,total-(6 if m.has_yuan else 3))
                self.log('锦鳞护缘：失败减损生效')
            if 108 in m.hand_cards and 108 not in m.cards_used_this_battle:
                total = max(0,total-2)
        # 醉意上头的额外损失在战前 ctx.extra_loss 中已经登记，不能重复累加。
        return total


    def _apply_post_roll_autos(self, atk_team, def_team,
                               max_a, max_d, max_a_raw, max_d_raw,
                               suppress_a=False, suppress_d=False):
        batchnotes = getattr(self, "_battle_action_notes", [])
        if not suppress_a and any(301 in m.hand_cards for m in atk_team):
            h = next(m for m in atk_team if 301 in m.hand_cards)
            batchnotes.append(f"{h.name}的决胜骰子：己方骰点+1")
            max_a = min(6, max_a + 1)
        if not suppress_d and any(301 in m.hand_cards for m in def_team):
            h = next(m for m in def_team if 301 in m.hand_cards)
            batchnotes.append(f"{h.name}的决胜骰子：己方骰点+1")
            max_d = min(6, max_d + 1)
        if not suppress_a and any(1001 in m.hand_cards for m in atk_team) and max_a_raw <= 4:
            h = next(m for m in atk_team if 1001 in m.hand_cards)
            batchnotes.append(f"{h.name}的稳步前行：己方骰点+1")
            max_a = min(6, max_a + 1)
        if not suppress_d and any(1001 in m.hand_cards for m in def_team) and max_d_raw <= 4:
            h = next(m for m in def_team if 1001 in m.hand_cards)
            batchnotes.append(f"{h.name}的稳步前行：己方骰点+1")
            max_d = min(6, max_d + 1)
        return max_a, max_d


    def _apply_pre_battle_autos(self, team, ctx):
        batchnotes = getattr(self, "_battle_action_notes", [])
        if any(101 in m.hand_cards for m in team):
            batchnotes.append("干粮食粮：全队回复1体力（不超过上限）")
            for m in team:
                m.stamina = min(m.max_stamina, m.stamina + 1)
            self.log("🎴 干粮食粮：全队 +1 体力")
        for m in team:
            if 503 in m.hand_cards and m.drunk:
                batchnotes.append(f"{m.name}醉意上头：骰点+2，战败额外赔3币")
                ctx["final_bonus"] += 2
                ctx["extra_loss"] = ctx.get("extra_loss", 0) + 3
                self.log(f"🎴 醉意上头（{m.name}）：醉酒 +2")
        for m in team:
            if 801 in m.hand_cards:
                if self.weather == "晴":
                    batchnotes.append(f"{m.name}听潮识风：晴天己方骰点+1")
                    ctx["final_bonus"] += 1
                elif self.weather == "雨":
                    batchnotes.append(f"{m.name}听潮识风：雨天敌方骰点−1")
                    ctx["enemy_penalty"] += 1


    def _apply_card_effect(self, p, card_id, context):
        if context is None:
            context = {}
        if card_id == 101:
            for m in context.get("team", []):
                m.stamina = min(m.max_stamina, m.stamina + 1)
        elif card_id == 102:
            context["loss_reduce"] = context.get("loss_reduce", 0) + 3
        elif card_id == 103:
            rolls = context.get("rolls", [])
            if rolls:
                idx = next((i for i, (mate, _) in enumerate(rolls)
                            if mate is p), 0)
                target = rolls[idx][0]
                rolls[idx][1] = self.roll_dice(
                    1, title=f"🎴 铜哨子 · 重掷 {target.name}",
                    subtitle="新点数将作为该成员的结果",
                    labels=[target.name], owners=[target])[0]
        elif card_id == 104:
            context["bonus"] = context.get("bonus", 0) + 1
        elif card_id == 105:
            context["stamina_bonus"] = context.get("stamina_bonus", 0) + 1
        elif card_id == 106:
            self._award_coins(p, 1)
        elif card_id == 107:
            context["discount"] = context.get("discount", 0) + 1
        elif card_id == 201:
            rolls = context.get("rolls", [])
            if rolls:
                old_max = max(v for _, v in rolls)
                fresh = self.roll_dice(
                    len(rolls), title="🎴 精铁哨 · 全体重掷",
                    subtitle="若全队新最高点更高则采用新结果",
                    labels=[m.name for m, _ in rolls],
                    owners=[m for m, _ in rolls])
                new_rolls = [[m, val] for (m, _), val in zip(rolls, fresh)]
                if max(v for _, v in new_rolls) > old_max:
                    context["rolls"][:] = new_rolls
        elif card_id == 203:
            if p.work_used_this_turn == 0:
                context["no_stamina_cost"] = True
                context["bonus"] = context.get("bonus", 0) + 1
        elif card_id == 204:
            context["double_rest"] = True
            context["free_rest"] = True
        elif card_id == 206:
            pass
        elif card_id == 301:
            context["final_bonus"] = context.get("final_bonus", 0) + 1
        elif card_id == 302:
            context["cap_change"] = 5
        elif card_id == 303:
            context["mult"] = context.get("mult", 1) * 1.25
        elif card_id == 304:
            pass
        elif card_id == 404:
            gain = p.stamina * 2
            old_stamina = p.stamina
            got = self._award_coins(p, gain)
            self.log(f"🌙 大梦初醒：{old_stamina} 体力 → {gain} 币（实际 +{got}）")
            p.stamina = 0
        elif card_id == 504:
            if p.drunk:
                self._award_coins(p, 12)
                p.zui_active_now = True
                p.zui_active_turns = 1
                self.log('🍺 醉里乾坤：+12币，本回合及下回合工作收益×1.4')
            else:
                self.log("⚠ 醉里乾坤需要醉酒状态")
                return False
        elif card_id == 603:
            pass
        elif card_id == 604:
            options=[q for q in self.players if q.alive and q is not p and q is not self.get_ally(p)]
            if not options: return False
            target=self.choose_target('鹰击长空·选择强制挑战目标',options,actor=p)
            if target is None: return False
            p.legend_challenge_kind='eagle'
            try: self.battle(p,target,eagle_dive=True)
            finally: p.legend_challenge_kind=None
        elif card_id == 704:
            p.qunxing_active = True
            p.qunxing_gain = 0
            self.log('🎤 群星演唱会：其他玩家工作收入的20%归你，总额至多15金币')
        elif card_id == 802:
            self._set_weather(p,'阴')
            self.log("🌊 潮汐停泊：平局结束，天气改阴")
        elif card_id == 803:
            opts = [("晴", "晴（己方+1）"), ("阴", "阴（消敌修正）"),
                    ("雨", "雨（敌方-1）")]
            c = self.wait_for_choice("三石问天：选择效果", opts, actor=p)
            if c == "晴":
                context["final_bonus"] = context.get("final_bonus", 0) + 1
            elif c == "阴":
                context["suppress_enemy_bonus"] = True
            elif c == "雨":
                context["enemy_penalty"] = context.get("enemy_penalty", 0) + 1
        elif card_id == 804:
            p.mingding_active = True
            self.log("🔮 命定骰子：本回合所有掷骰 = 6")
        elif card_id == 903:
            self.log("🎴 并肩同游：可重掷一次（具体时机由系统处理）")
        elif card_id == 904:
            for o in self.players:
                if o is not p and o.has_yuan:
                    o.has_yuan = False
                    self.log(f"{o.name} 失去缘")
            p.has_yuan = True
            p.yuan_doubled = True
            self.log("✨ 缘定三生：立刻获得缘，缘加成翻倍")
        elif card_id == 1004:
            p.bin_active_turns = 3
            self.log('🎁 宾至如归：3回合，每回合其他玩家金币总和3%，上限10')
        elif card_id == 1101:
            p.prosper_remaining=2
            p.prosper_started=True
            p.prosper_redeemed=False
            self.log('百业兴隆：下两次工作收入+50%，完成后获稀有选卡')
        elif card_id == 1102:
            if p.stamina>=p.max_stamina:self._award_coins(p,4)
            p.stamina=p.max_stamina
            p.rebirth_rest_remaining=2
        elif card_id == 1103:
            options=[q for q in self.players if q.alive and q is not p and q is not self.get_ally(p)]
            if not options:return False
            target=self.choose_target('凯旋之约·选择挑战目标',options,actor=p)
            if target is None:return False
            p.legend_challenge_kind='victory'
            try:self.battle(p,target,eagle_dive=True)
            finally:p.legend_challenge_kind=None
        elif card_id == 1104:
            options=[('common','普通'),('rare','稀有'),('epic','史诗')]
            first=self.wait_for_choice('星河秘藏·选择第一种稀有度',options,actor=p)
            second=self.wait_for_choice('星河秘藏·选择第二种稀有度',[(k,v) for k,v in options if k!=first],actor=p)
            for rarity in (first,second):
                self._give_discovery(p,rarity,3,'星河秘藏')


    def open_card_menu(self, p, timing, context=None):
        if context is None:
            context = {}
        usable = self.get_usable_cards(p, timing, context)
        if not usable:
            return False
        timing_text = TIMING_LABELS.get(timing, timing)
        chosen = self.wait_for_card_choice(
            "选择使用卡牌", usable, values=[str(cid) for cid in usable],
            allow_none=True,
            header=f"🎴 {p.name} · 可用手牌（{timing_text}）",
            actor=p, context={**context, "timing": timing})
        if chosen == "none":
            return False
        self.use_card_by_id(p, int(chosen), context)
        return True


    def buy_card_menu(self,p):
        if p.bought_card_this_turn:return
        opts=[]
        for name,label in [('common','普通'),('rare','稀有'),('epic','史诗'),('legend','传说')]:
            price=max(1,PACK_PRICES[name]-(1 if 107 in p.hand_cards else 0)-p.shop_credit)
            if name=='legend' and (self.round<3 or p.used_legend):continue
            if self._available_cards(p,name):opts.append((name,f'{label}卡包 · {price}金币 · 展示3选1'))
        opts.append(('back','暂不购卡'))
        choice=self.wait_for_choice('石屋卡牌商店',opts,actor=p)
        if choice=='back' or choice not in PACK_PRICES:return
        price=max(1,PACK_PRICES[choice]-(1 if 107 in p.hand_cards else 0)-p.shop_credit)
        if p.coins<price:
            self.log(f'{p.name}金币不足，无法购买卡包')
            return
        extra=(1 if 205 in p.hand_cards else 0) + min(1,p.store_bonus_choices)
        ids=self._draw_candidates(p,choice,3+extra)
        if not ids:return
        p.coins-=price
        p.shop_credit=0
        if p.store_bonus_choices:p.store_bonus_choices-=1
        p.bought_card_this_turn=True
        self.audio.play('spend')
        self.log(f'🛒 {p.name}花{price}金币开启{RARITY_NAME[choice]}卡包，展示{len(ids)}张')
        if 205 in p.hand_cards and len(ids)>1:
            # 商会券仅重抽未持有的候选，刷新过程不占用公共卡牌。
            opts=[(str(cid),CARD_DB[cid]['name']) for cid in ids]
            decision=self.wait_for_choice('商会券：选择一张候选进行刷新，或不刷新',
                                           opts+[('skip','不刷新')],actor=p)
            if decision!='skip':
                old=int(decision)
                fresh=[k for k in self._available_cards(p,choice) if k not in ids]
                if fresh:ids[ids.index(old)]=random.choice(fresh)
        if not (self.single_challenge and p.is_bot):
            # 展示牌面：动画只用浏览尺寸，超过3张时直接进入多卡选择，以免画面越界。
            if len(ids)<=3:self.play_pack_opening_animation(p,choice,ids)
        cid=self._choose_one_card(p,ids,f'{RARITY_NAME[choice]}卡包 · 请选择一张')
        if cid is not None:self.add_card_to_hand(p,cid)
        self.update_display()


    def get_ally(self, p):
        if p.ally_id is None:
            return None
        for x in self.players:
            if x.id == p.ally_id:
                if not x.alive:
                    p.ally_id = None
                    x.ally_id = None
                    return None
                return x
        p.ally_id = None
        return None


    def pair_key(self, a, b):
        return (min(a.id, b.id), max(a.id, b.id))


    def can_ally_list(self, p, candidates):
        result = []
        for x in candidates:
            if self.get_ally(x) is not None:
                continue
            if self.pair_key(p, x) in self.allied_pairs:
                continue
            if self.round - p.last_break_round < 2:
                continue
            if self.round - x.last_break_round < 2:
                continue
            result.append(x)
        return result


    def _award_coins(self, player, amount, taxable=True):
        if player is None or not player.alive or amount <= 0:
            return 0
        amount = int(amount)
        actual = min(amount, max(0, WIN_COINS - player.coins))
        if actual <= 0:
            return 0
        owner = None
        if taxable:
            for q in self.players:
                if (q is not player and q.alive
                        and getattr(q, "qunxing_active", False)):
                    owner = q
                    break
        tax = (min(int(actual * .2),max(0,15-getattr(owner,'qunxing_gain',0)))
               if owner is not None and getattr(player,'in_work_payment',False) else 0)
        if tax > 0:
            room = max(0, WIN_COINS - owner.coins)
            tax = min(tax, room)
        player.coins += actual - tax
        if actual - tax > 0:
            self.audio.play("coin")
            if actual - tax >= 3:
                self.feedback(f"{player.role}获得 {actual-tax} 枚金币")
        if tax > 0:
            owner.coins += tax
            owner.qunxing_gain = getattr(owner,'qunxing_gain',0)+tax
            self.log(f"🎤 群星演唱会：{player.name} 收益 {actual} 币，"
                     f"其中 {tax} 币归 {owner.name}")
        return actual - tax


    def _settle_end_of_turn_effects(self, p):
        if p.bin_active_turns > 0:
            total_all = sum(q.coins for q in self.players if q.alive and q is not p)
            tip = min(10,int(total_all * 0.03))
            got = self._award_coins(p, tip)
            p.bin_active_turns -= 1
            self.log(f"🎁 宾至如归：全场 5% 小费 = {tip} 币"
                     f"（实际 +{got}，剩余 {p.bin_active_turns} 回合）")


    def run_game_loop(self):
        while not self.game_over:
            for p in self.players:
                if not p.alive:
                    continue
                self.play_turn(p)
                if self.game_over:
                    break
            self.round += 1


    def play_turn(self, p):
        self._turn_before=self._take_snapshot()
        self._turn_log_lines=[]
        self._calculation_lines=[]
        self._turn_logging=True
        p.quest_this_round = 0
        p.pet_used_this_turn = False
        p.double_weather = False
        p.card_cd_turn.clear()
        p.bought_card_this_turn = False
        p.dive_used_this_turn = 0
        p.ascend_used_this_turn = False
        p.pray_used_this_turn = False
        p.guarantee_lost_round = False
        p.free_discovery_this_turn = False
        p.work_used_this_turn = 0
        p.collection_reward_this_turn = 0
        p.tide_coins_this_round = 0
        p.tide_stamina_this_round = 0
        p.tide_rewarded_victims.clear()
        # 传说技能只在本回合/本轮内生效。群星演唱会持续到再次轮到自己时为止。
        p.mingding_active = False
        p.qunxing_active = False
        p.zui_active_now = False
        if p.zui_active_turns > 0:
            p.zui_active_now = True
            p.drunk = True
            p.zui_active_turns -= 1
            self.log(f"🍺 醉里乾坤：延续本回合的自动醉酒与收益倍率")
        self.focus_player = p
        if getattr(self, 'stage', None) is not None:
            self.stage.begin_turn(p, self.round)
        if self.single_challenge and p.is_bot and p.brain:
            p.brain.on_turn_start()
        self.turn_avatar.config(image=self.artwork.photo(p.role, 48))
        self.turn_label.config(text=(f"🤖 {p.role} · {p.name} 正在行动" if p.is_bot
                                     else f"当前：{p.role} · {p.name}"))
        self._refresh_goal()
        self.update_display()
        self._start_focus_animation()
        self.log(f"\n── 第 {self.round} 轮 · {p.name} 回合 ──")

        # 106 零钱袋
        if 106 in p.hand_cards:
            self._award_coins(p, 1)
            self.log("💰 零钱袋（自动）：+1 币")
        # 206 应急钱袋
        if p.coins < 20 and 206 in p.hand_cards and p.emergency_uses < 3:
            self._award_coins(p, 4)
            p.emergency_uses += 1
            self.log(f"💰 应急钱袋：救急+4金币（本局{p.emergency_uses}/3次）")
        if p.coins < 5:
            self.show_status(f"{p.name} 破产", f"金币 {p.coins} < 5")
            self.log(f"💀 {p.name} 金币不足 5，破产")
            self.bankrupt(p)
            self.update_display()
            self.check_victory()
            self._turn_logging=False
            self._turn_receipt(p)
            return

        # 回合开始传说卡
        self.open_card_menu(p, "turn_start", {"used_persist": set()})
        # 回合初发放的零钱袋/传说卡也能直接达成胜利，无须再强行投骰。
        self.check_victory()
        if self.game_over:
            self.update_display()
            self._turn_logging=False
            self._turn_receipt(p)
            return

        # 404 大梦初醒的延迟标记（现已在 _apply_card_effect 里立即执行）
        if p.month_dream_active:
            p.month_dream_active = False

        # 504 醉里乾坤：当前回合/下一回合是否增收由 zui_active_now 标记，
        # 未来回合计数在回合开头递减，保证恰好两个自己的回合有效。
        # 1004 宾至如归（在处理完采购等之前先不扣）
        # 扣回合费
        p.coins -= TURN_COST
        self.audio.play("spend")
        self.show_status(f"{p.name} 的回合",
                         f"扣 {TURN_COST} 币，当前 {p.coins} 币 / {p.stamina} 体力")
        self.log(f"{p.name} 回合开始扣 {TURN_COST} 币，剩 {p.coins}")
        self.update_display()
        if not p.alive:
            return

        # 移动骰
        d = self.roll_dice(
            1, title=f"🎲 {p.name} · 回合投骰",
            subtitle="骰点决定前往的地点", labels=[p.name],
            owners=[p])[0]

        # ★ 泡泡预知：强制 ±1
        if p.role == "泡泡" and not p.ascend_used_this_turn:
            opts = []
            if d > 1:
                opts.append((str(d - 1),
                             f"改为 {d - 1}（{LOCATION_ICONS[d - 1]} "
                             f"{LOCATION_NAMES[d - 1]}）"))
            if d < 6:
                opts.append((str(d + 1),
                             f"改为 {d + 1}（{LOCATION_ICONS[d + 1]} "
                             f"{LOCATION_NAMES[d + 1]}）"))
            if opts:
                chosen = self.wait_for_choice(
                    f"🔮 泡泡预知：当前掷骰 {d}，必须 ±1 微调（每回合1次）",
                    opts)
                old_d = d
                d = int(chosen)
                p.ascend_used_this_turn = True
                self.log(f"🔮 泡泡预知：{old_d} → {d}"
                         f"（{LOCATION_NAMES[d]}）")

        # 命定骰子：本回合所有骰子按 6（roll_dice 内已处理，此处作为说明）
        self.show_status(f"{p.name} 投出 {d}",
                         f"前往 {LOCATION_ICONS[d]} {LOCATION_NAMES[d]}",
                         dice=d)
        self.log(f"🎲 {p.name} 投骰：{d} → {LOCATION_NAMES[d]}")
        self.execute_location(p, d)

        # 还欠款
        if p.loan_debt > 0:
            pay = min(p.loan_debt, max(0,p.coins))
            p.coins -= pay
            p.loan_debt -= pay
            self.log(f"{p.name} 归还欠款 {pay} 金币，尚欠 {p.loan_debt} 金币")

        # 团子：可保存体力，不再强制自动折现；手动选择本次要兑换的数量。
        if p.role == "团子" and p.stamina > 10:
            excess = p.stamina - 10
            ratio = 2 if 402 in p.hand_cards else 1
            options = [(str(i), f"兑换{i}体力 → 获得{i*ratio}金币") for i in range(excess+1)]
            selected = self.wait_for_choice("团子·梦境储蓄（可不兑换）", options, actor=p)
            quantity = max(0, min(excess, int(selected)))
            if quantity:
                p.stamina -= quantity
                self._award_coins(p, quantity*ratio)
                self.log(f"🌙 团子自主折现：{quantity}体力→{quantity*ratio}金币；保留{p.stamina}体力")
            else:
                self.log(f"🌙 团子储蓄：保留全部{p.stamina}点体力")

        # 1004 宾至如归 回合结束结算
        self._settle_end_of_turn_effects(p)

        if not self.game_over:
            self.check_victory()
        p.mingding_active = False  # 命定骰子不能延续到其他玩家的回合
        self.update_display()
        self._turn_logging=False
        self._turn_receipt(p)


    def execute_location(self, p, d):
        # V16：到达地点即切换场景舞台，并让驿灵徽章从右侧滑入；
        # 熬夜再投同样走这里，所以也会自然更新。
        if getattr(self, 'stage', None) is not None:
            self.stage.show_arrival(p, d)
        if d == 6:
            if p.pet_used_this_turn:
                self.log(f"{p.name} 投到 6 但已用过宠物岛")
            else:
                self.loc_6(p, mandatory=True)
                p.pet_used_this_turn = True
        elif d == 1:
            self.loc_1(p)
        elif d == 2:
            self.loc_2(p)
        elif d == 3:
            self.loc_3(p)
        else:
            self.loc_45(p)
        if not self.game_over:
            self._discover_after_location(p,d)
        self.update_display()
        self.check_victory()


    def loc_1(self, p):
        while True:
            opts = []
            if p.coins >= 5 or 204 in p.hand_cards:
                label = "休息（免费 +3体力）" if 204 in p.hand_cards else "休息（-5币 +3体力）"
                opts.append(("rest", label))
            if p.stamina >= 2:
                opts.append(("stay", "熬夜（-2体力 再行动）"))
            opts.append(("idle", "发呆"))
            c = self.wait_for_choice("江景驿站", opts)
            if c == "rest":
                ctx = {"stamina_bonus": 0, "double_rest": False,
                       "free_rest": False}
                if 105 in p.hand_cards:
                    ctx["stamina_bonus"] += 1
                if 204 in p.hand_cards:
                    ctx["double_rest"] = True
                    ctx["free_rest"] = True
                if p.role == "团子":
                    ctx["stamina_bonus"] += 2
                    self.log("🌙 团子被动：休息额外 +2 体力")
                if 401 in p.hand_cards:
                    self._award_coins(p, 3)
                    self.log("🎴 梦中偷闲（自动）：+3 币")
                if 403 in p.hand_cards:
                    ctx["stamina_bonus"] += 2
                    self.log("🎴 余粮囤积（自动）：+2 体力")
                if 502 in p.hand_cards and p.role == "栗子":
                    extra = 4 if p.drunk else 2
                    ctx["stamina_bonus"] += extra
                    self.log(f"🎴 回甘暖饮：+{extra} 体力")
                self.open_card_menu(p, "pre_rest", ctx)
                if not ctx["free_rest"]:
                    p.coins -= 5
                    self.audio.play('spend')
                gain = 3 + ctx["stamina_bonus"]
                if ctx["double_rest"]:
                    gain *= 2
                if p.drunk:
                    gain *= 2
                    p.drunk = False
                    self.log("🍺 醉酒生效：休息体力翻倍")
                old_stamina=p.stamina
                p.stamina = min(p.max_stamina, p.stamina + gain)
                self._after_rest(p)
                self._record_calc(f"驿站休息：恢复公式为{gain}体力，实际上限后增加{p.stamina-old_stamina}体力；本次付费{0 if ctx['free_rest'] else 5}金币。")
                self.show_status(f"{p.name} 休息",
                                 f"花 {0 if ctx['free_rest'] else 5} 币，"
                                 f"得 {gain} 体力")
                self.log(f"{p.name} 休息，得{gain}体力")
                self.audio.play('rest')
                self.feedback(f'{p.role}休息，恢复{p.stamina-old_stamina}点体力')

                for o in self.players:
                    if o is not p and o.alive and o.role == "团子":
                        o.coins = min(WIN_COINS, o.coins + 2)
                self.update_display()
                return
            elif c == "stay":
                p.stamina -= 2
                self.update_display()
                d = self.roll_dice(1, title=f"{p.name} · 熬夜再投",
                                   subtitle="重新决定去向",
                                   labels=[p.name], owners=[p])[0]
                self.log(f"{p.name} 熬夜再投：{d} → {LOCATION_NAMES[d]}")
                self.show_status(f"{p.name} 熬夜再投出 {d}",
                                 f"前往 {LOCATION_ICONS[d]} {LOCATION_NAMES[d]}",
                                 dice=d)
                self.execute_location(p, d)
                return
            else:
                self.log(f"{p.name} 发呆")
                return


    def loc_2(self, p):
        repaired = False
        while True:
            opts = [("rest", "小憩（+2体力）")]
            cost = 2 if p.role == "啾啾" else 5
            if p.stamina >= 1 and p.coins >= cost:
                opts.append(("play", f"演奏（-{cost}币 -1体力 3d6）"))
            if 104 in p.hand_cards and p.stamina >= 1:
                opts.append(("serve_simple", "迎客铃：简易待客（-1体力，收益75%）"))
            if p.role == "石头" and not repaired and p.stamina >= 1:
                opts.append(("repair", "维修（-1体力 获维修态）"))
            if (p.role == "石头" and 602 in p.hand_cards and p.dive_used_this_turn < 1
                    and p.stamina >= 1 and any(q.alive and q is not p for q in self.players)):
                opts.append(("dive_sail", "俯冲训练：从帆顶发起战斗（-1体力）"))
            c = self.wait_for_choice("帆顶", opts)
            if c == "rest":
                gain = 2
                if p.role == "栗子" and p.drunk:
                    gain = 4
                    p.drunk = False
                    self.log("🍺 醉酒：小憩 +4 体力")
                if 105 in p.hand_cards: gain += 1
                if 204 in p.hand_cards: gain *= 2
                old_stamina=p.stamina
                p.stamina = min(p.max_stamina, p.stamina + gain)
                self._after_rest(p)
                self._record_calc(f"帆顶小憩：应恢复{gain}体力，实际增加{p.stamina-old_stamina}体力（受上限约束）。")
                self.audio.play('rest')
                self.feedback(f'{p.role}小憩，恢复{p.stamina-old_stamina}点体力')
                self.log(f"{p.name} 小憩 +{gain}体力")
                self.update_display()
                return
            elif c == "serve_simple":
                self._simple_serve(p)
                return
            elif c == "dive_sail":
                self._sail_dive(p)
                return
            elif c == "repair":
                p.stamina -= 1
                p.repair = True
                repaired = True
                self.log(f"{p.name} 获得维修状态")
                self.update_display()
                continue
            else:
                cost = 2 if p.role == "啾啾" else 5
                if p.stamina < 1 or p.coins < cost:
                    self.log(f"⛔ {p.name} 体力或金币不足，无法演奏")
                    continue
                ctx = {"bonus": 0, "mult": 1, "no_stamina_cost": False}
                if 104 in p.hand_cards:
                    ctx["bonus"] += 0
                if 203 in p.hand_cards and p.work_used_this_turn == 0:
                    ctx["no_stamina_cost"] = True
                    ctx["bonus"] += 1
                if 303 in p.hand_cards:
                    ctx["mult"] *= 1.25
                self.open_card_menu(p, "pre_work", ctx)
                cost = 2 if p.role == "啾啾" else 5
                p.coins -= cost
                self.audio.play('spend')
                if not ctx["no_stamina_cost"]:
                    p.stamina -= 1
                dices = self.roll_dice(3, title=f"🎲 {p.name} · 演奏 3d6",
                                       subtitle="3 颗骰子合计",
                                       labels=[p.name, p.name, p.name],
                                       owners=[p, p, p])
                total = sum(dices) + 4
                self._record_calc(f"演奏骰子：{' + '.join(map(str,dices))} + 基础4 = {total}金币")
                if p.has_yuan:
                    total += 4 if p.yuan_doubled else 2
                    self.log(f"✨ 缘：+{4 if p.yuan_doubled else 2} 币")
                if p.role == "啾啾":
                    total = int(total * 1.2)
                if p.role == "栗子" and p.drunk:
                    total = int(total * 1.3)
                if 501 in p.hand_cards and p.role == "栗子" and p.drunk:
                    total = int(total * 1.25)

                if 901 in p.hand_cards:
                    if p.has_yuan:
                        total += 2
                    if self.get_ally(p):
                        total += 2
                if 702 in p.hand_cards:
                    tip = random.randint(1, 2)
                    self._award_coins(p, tip)

                if p.role == "慢慢":
                    total += 2
                if p.zui_active_now:
                    total = int(total * 1.4)
                total = int((total + ctx["bonus"]) * ctx["mult"])
                got = self._award_work_coins(p, total, kind='play')
                self._record_calc(f"演奏修正：角色/缘/醉酒/永久卡/前置卡结算后应得 {total}金币；实际到账{got}金币（考虑金币上限与分红等）。")
                self.show_status(f"{p.name} 演奏", f"得 {got} 币")
                self.log(f"{p.name} 演奏得 {got} 币")
                self.update_display()
                return


    def can_quest(self, p):
        if p.has_yuan:
            return False
        if p.role == "锦仔":
            return not p.qiuyuan_used
        return (p.quest_attempts < 4 and p.quest_this_round < 1
                and p.stamina >= 4)


    def loc_3(self, p):
        opts = [("divine", "占卜（改天气）")]
        if self.can_quest(p):
            opts.append(("quest", "求缘（-4体力，逐次提高概率）" if p.role != "锦仔"
                         else "求缘（不耗体力）"))
        # ★ 新增：祈福
        if p.stamina >= 1 and not p.pray_used_this_turn:
            opts.append(("pray", "🙏 祈福（-1体力，掷骰得卡）"))
        c = self.wait_for_choice("三生广场", opts)
        if c == "divine":
            if p.role == "泡泡":
                w = self.wait_for_choice(
                    "泡泡选择天气",
                    [("晴", "晴 ×2.5"), ("阴", "阴 ×2"), ("雨", "雨 ×1.5")])
                self._set_weather(p, w)
            else:
                d = self.roll_dice(1, title=f"{p.name} · 占卜投骰",
                                   subtitle="1-2晴 3-4阴 5-6雨",
                                   labels=[p.name], owners=[p])[0]
                self._set_weather(p, "晴" if d <= 2 else ("阴" if d <= 4 else "雨"))
            self.log(f"天气变为：{self.weather}")
            self.update_display()
        elif c == "pray":
            self.do_pray(p)
        else:
            self.do_quest(p)


    def do_quest(self, p):
        if not p.alive or not self.can_quest(p):
            self.log(f"⛔ {p.name} 当前不满足求缘条件")
            return
        if p.role == "锦仔":
            p.qiuyuan_used = True
            d = self.roll_dice(1, title=f"{p.name}（锦仔）· 求缘投骰",
                               subtitle="1-3成功 4-6失败",
                               labels=[p.name], owners=[p])[0]
            ok = d in (1, 2, 3)
        else:
            p.quest_attempts += 1
            p.quest_this_round += 1
            p.stamina -= 4
            good = min(5, p.quest_attempts + 1)  # 第1次2/6、第2次3/6、第3次4/6、第4次5/6
            d = self.roll_dice(1, title=f"{p.name} · 求缘第{p.quest_attempts}次",
                               subtitle=f"当前成功率 {good}/6 · 消耗4体力",
                               labels=[p.name], owners=[p])[0]
            ok = d <= good
        if ok:
            for o in self.players:
                if o.has_yuan:
                    o.has_yuan = False
                    self.log(f"{o.name} 失去缘")
            p.has_yuan = True
            self.log(f"✨ {p.name} 获得缘！")
        else:
            self.log(f"{p.name} 求缘失败")
        self.update_display()


    def do_pray(self, p):
        """祈福：1体力，当前独占池取一张，保证不出现已持有的唯一卡。"""
        if not p.alive or p.stamina < 1 or p.pray_used_this_turn:
            return
        p.pray_used_this_turn = True
        p.stamina -= 1
        d = self.roll_dice(1, title=f"{p.name}·祈福", subtitle="1空/2-3普通/4稀有/5-6史诗",labels=[p.name],owners=[p])[0]
        rarity = None if d == 1 else ('common' if d <= 3 else 'rare' if d == 4 else 'epic')
        if rarity:
            self._give_discovery(p, rarity, 2, '三生广场祈福')
            if d == 6:
                self._award_coins(p, 2)
        else:
            self.log(f"🙏 {p.name} 祈福：空手而归")
        self.update_display()


    def loc_45(self, p):
        if getattr(p,'extra_free_common',False):
            p.extra_free_common=False
            self._give_discovery(p,'common',2,'小费罐·石屋赠卡')
        if not p.bought_card_this_turn and p.coins >= 2:
            wants = self.wait_for_yes_no('石屋交易：先选购卡包？不影响后续主要行动',actor=p)
            if wants:
                self.buy_card_menu(p)
        opts = [("chat", "闲聊（全员+2，自己+4）")]
        if p.stamina >= 1:
            cost_note = "免扣体力，需有体力" if 203 in p.hand_cards else "-1体力"
            opts.append(("serve", f"待客（{cost_note} 投1d6）"))
        if p.role == "栗子" and p.coins >= 2:
            opts.append(("drink", "喝酒（-2币 获醉酒）"))
        legal_dive_targets = [x for x in self.players
                              if x is not p and x.alive and x is not self.get_ally(p)]
        if p.role == "石头" and legal_dive_targets:
            max_dive = 1
            if p.dive_used_this_turn < max_dive:
                dive_cost = 1 if 602 in p.hand_cards else 2
                if p.stamina >= dive_cost:
                    opts.append(("dive",
                                 f"🦅 俯冲战斗（-{dive_cost}体力）"))
        if not p.bought_card_this_turn:
            opts.append(("buy_card", "选购卡牌（购卡后仍可执行一次主行动）"))
        c = self.wait_for_choice("石屋", opts)
        if c == "chat":
            for o in self.players:
                if not o.alive:
                    continue
                gain = 4 if o is p else 2
                o.stamina = min(o.max_stamina, o.stamina + gain)
            self._record_calc("石屋闲聊：自己恢复最多4体力；其他存活玩家分别恢复最多2体力；体力最多达到上限。")
            self.log(f"{p.name} 闲聊：全员 +2 体力，{p.name} 自己 +4")
            self.audio.play('rest')
            self.feedback('石屋闲聊：全员恢复体力')
        elif c == "drink":
            p.coins -= 2
            self.audio.play('spend')
            p.drunk = True
            self.log(f"{p.name} 喝酒 -2币 获醉酒")
        elif c == "dive":
            dive_cost = 1 if 602 in p.hand_cards else 2
            p.stamina -= dive_cost
            p.dive_used_this_turn += 1
            others = [x for x in self.players
                      if x is not p and x.alive and x is not self.get_ally(p)]
            if not others:
                # 双重检查：即使游戏状态在选择期间变化，也不会白扣体力。
                p.stamina += dive_cost
                p.dive_used_this_turn -= 1
                self.log("没有可俯冲的非盟友目标；已返还体力")
                return
            target = self.choose_target("选择俯冲目标", others)
            if target:
                self.log(f"🦅 {p.name} 俯冲 {target.name}（-{dive_cost} 体力）")
                self.battle(p, target, eagle_dive=True)
                return
        elif c == "buy_card":
            self.buy_card_menu(p)
            return self.loc_45(p) if p.bought_card_this_turn else None
        else:
            if p.stamina < 1:
                self.log(f"⛔ {p.name} 体力不足，不能待客")
                return
            ctx = {"bonus": 0, "mult": 1, "no_stamina_cost": False}
            if 104 in p.hand_cards:
                ctx["bonus"] += 1
            if 203 in p.hand_cards and p.work_used_this_turn == 0:
                ctx["no_stamina_cost"] = True
                ctx["bonus"] += 1
            if 303 in p.hand_cards:
                ctx["mult"] *= 1.25
            self.open_card_menu(p, "pre_work", ctx)
            if not ctx["no_stamina_cost"]:
                p.stamina -= 1
            d = self.roll_dice(1, title=f"🎲 {p.name} · 待客骰",
                               subtitle="骰点 × 天气倍率 + 4 为基本收益",
                               labels=[p.name], owners=[p])[0]
            if p.role == "石头" and d < 3:
                d = 3
                self.log("🦅 鹰眼：待客骰 <3 视为 3")
            if 601 in p.hand_cards and d < 4:
                d = 4
                self.log("🎴 鹰眼：待客骰 <4 视为 4")
            if p.role == "栗子" and p.drunk:
                d = min(6, d + 1)
                self.log("🍺 醉酒：待客骰 +1")
            mult = WEATHER_MULT[self.weather]
            if p.role == "泡泡" and self.weather == "雨":
                mult = WEATHER_MULT["阴"]
                self.log("🔮 泡泡：雨天按阴天倍率")
            if p.double_weather:
                mult *= 2
            base = d * mult + 4
            self._record_calc(f"待客基础：骰子（含鹰眼/醉酒修正）{d} × 天气倍率 {mult} + 固定4 = {base:g}金币")
            if p.has_yuan:
                y = 4 if p.yuan_doubled else 2
                base += y
                self.log(f"✨ 缘：+{y} 币")
            if p.role == "慢慢":
                base += 2
            if p.role == "石头" and p.repair:
                base += 2
            if p.role == "啾啾":
                base = int(base * 1.2)
            if p.role == "栗子" and p.drunk:
                base = int(base * 1.3)
                if 501 in p.hand_cards:
                    base = int(base * 1.25)

            if 901 in p.hand_cards:
                if p.has_yuan:
                    base += 2
                if self.get_ally(p):
                    base += 2
            if 702 in p.hand_cards:
                tip = random.randint(1, 2)
                self._award_coins(p, tip)
                self.log(f"🎴 余音不散：小费 {tip} 币")

            if p.zui_active_now:
                base = int(base * 1.4)
            gain = int((base + ctx["bonus"]) * ctx["mult"])
            got = self._award_work_coins(p, gain, kind='serve', weather_dice=d)
            self._record_calc(f"待客后续：职业/缘/卡牌乘加后应得{gain}金币，实际到账{got}金币（受上限或分红限制）；随机小费单独到账。")
            self.show_status(f"{p.name} 待客投出 {d}",
                             f"得 {got} 币", dice=d)
            self.log(f"{p.name} 待客投骰 {d}，得 {got} 币")
        self.update_display()


    def loc_6(self, p, mandatory=True):
        others = [x for x in self.players if x is not p and x.alive]
        if not others:
            self.log(f"{p.name} 无其他玩家，观望")
            return False
        ally = self.get_ally(p)
        non_ally = [x for x in others if ally is None or x.id != ally.id]
        can_battle = p.stamina >= 1 and len(non_ally) > 0
        can_ally = (ally is None and p.coins >= 5
                    and len(self.can_ally_list(p, others)) > 0)
        can_break = ally is not None and p.stamina >= 5
        opts = []
        if can_battle:
            opts.append(("battle", "⚔ 战斗"))
        if can_ally:
            opts.append(("ally", "🤝 结盟（-5币）"))
        if can_break:
            opts.append(("break", f"毁约（-5体力 与{ally.name}解除）"))
        opts.append(("pass", "观望" if mandatory else "跳过"))
        if not mandatory and len(opts) == 1:
            return False
        c = self.wait_for_choice("宠物乐园", opts)
        if c == "battle":
            target = self.choose_target("选择战斗目标", non_ally)
            if target:
                self.battle(p, target)
                return True
        elif c == "ally":
            target = self.choose_target("选择结盟目标",
                                        self.can_ally_list(p, others))
            if target:
                self.ally(p, target)
                return True
        elif c == "break":
            self.break_ally(p)
            return True
        else:
            self.log(f"{p.name} 观望")
        return False


    def ally(self, p, target):
        p.coins -= 5
        if self.get_ally(target) is not None:
            self.log(f"{target.name} 已有盟友，5币退回")
            p.coins += 5
            return
        if not self.wait_for_yes_no(f"{target.name} 接受结盟？（得10币）",actor=target):
            self.log("对方拒绝，5币退回")
            p.coins += 5
            return
        if target.coins + 10 > WIN_COINS:
            self.log("超过上限，结盟无效")
            p.coins += 5
            return
        target.coins += 10
        p.ally_id = target.id
        target.ally_id = p.id
        self.allied_pairs.add(self.pair_key(p, target))
        self.log(f"🤝 {p.name} 与 {target.name} 结盟成功（发起者-5，目标+10）")
        self.update_display()


    def break_ally(self, p):
        p.stamina -= 5
        ally = self.get_ally(p)
        if ally:
            p.ally_id = None
            ally.ally_id = None
            p.last_break_round = self.round
            ally.last_break_round = self.round
            self.log(f"{p.name} 毁约，与 {ally.name} 解除同盟")
        self.update_display()


    def ask_ally_join(self, ally):
        if ally.stamina == 0:
            return False
        if ally.stamina < 5:
            return True
        return self.wait_for_yes_no(
            f"{ally.name} 加入战斗？（加入-1体力；不加入-5体力）",actor=ally)


    def battle(self, attacker, defender, eagle_dive=False):
        self.show_status(f"⚔ {attacker.name} → {defender.name}", "战斗发起！")
        self.log(f"\n⚔ {attacker.name} → {defender.name} 发起战斗")
        self._battle_action_notes = []

        if not eagle_dive and attacker.stamina < 1:
            self.log("⛔ 发起方体力不足1，无法威胁交战或索取10金币")
            return
        if not eagle_dive and defender.coins >= 10:
            if not self.wait_for_yes_no(
                    f"{defender.name} 应战？（否=付10币）",actor=defender):
                defender.coins -= 10
                attacker.coins += 10
                self.log(f"{defender.name} 不应战，付10币")
                self.update_display()
                self.check_victory()
                return
        if attacker.stamina < 1 and not eagle_dive:
            self.log("发起方体力不足，取消")
            return

        attacker_team = [attacker]
        defender_team = [defender]
        attacker_ally = self.get_ally(attacker)
        if attacker_ally and attacker_ally is not defender:
            if self.ask_ally_join(attacker_ally):
                attacker_team.append(attacker_ally)
            else:
                if attacker_ally.stamina >= 5:
                    attacker_ally.stamina -= 5
        defender_ally = self.get_ally(defender)
        if defender_ally and defender_ally is not attacker:
            if self.ask_ally_join(defender_ally):
                defender_team.append(defender_ally)
            else:
                if defender_ally.stamina >= 5:
                    defender_ally.stamina -= 5

        for p in attacker_team + defender_team:
            p.cards_used_this_battle.clear()

        atk_ctx = {"team": attacker_team, "final_bonus": 0, "enemy_penalty": 0,
                   "used_persist": set(), "opponents": defender_team}
        def_ctx = {"team": defender_team, "final_bonus": 0, "enemy_penalty": 0,
                   "used_persist": set(), "opponents": attacker_team}

        if getattr(attacker,'legend_challenge_kind',None) == 'eagle':
            atk_ctx['final_bonus'] += 2
        elif getattr(attacker,'legend_challenge_kind',None) == 'victory':
            atk_ctx['final_bonus'] += 1
        self._apply_pre_battle_autos(attacker_team, atk_ctx)
        self._apply_pre_battle_autos(defender_team, def_ctx)
        if self.weather in ('阴','雨') and any(802 in q.hand_cards for q in defender_team):
            def_ctx['enemy_penalty']+=1

        self.log("--- 战前卡牌阶段 ---")
        self.open_card_menu(attacker, "pre_battle", atk_ctx)
        self.open_card_menu(defender, "pre_battle", def_ctx)

        for member in attacker_team + defender_team:
            # 俯冲发起者已在石屋付费，其余实际参战者照常耗1体力。
            if member.stamina >= 1 and not (eagle_dive and member is attacker):
                member.stamina -= 1

        while True:
            def eagle_dice(m):
                # 命定骰子本回合对自身所有掷骰有效；也必须覆盖战斗的三维投骰。
                dd = (6 if m is self.focus_player and m.mingding_active else roll())
                if m.role == "石头" and dd < 3:
                    dd = 3
                if 601 in m.hand_cards and dd < 4:
                    dd = 4
                return dd
            # 战斗也走同一三维骰台，保留原有鹰眼/卡牌判定与平局重投。
            everyone=attacker_team+defender_team
            values=self._show_3d_roll(
                len(everyone), "⚔ 双方团队 · 战斗骰",
                "点数揭晓后还将计算卡牌与职业修正",
                [f"{m.role}·{m.name}" for m in everyone],
                lambda: [eagle_dice(m) for m in everyone])
            atk_rolls = [[m, v] for m, v in zip(attacker_team, values[:len(attacker_team)])]
            def_rolls = [[m, v] for m, v in zip(defender_team, values[len(attacker_team):])]
            atk_ctx["rolls"] = atk_rolls
            def_ctx["rolls"] = def_rolls
            atk_ctx["max_val"] = max(v for _, v in atk_rolls)
            def_ctx["max_val"] = max(v for _, v in def_rolls)
            atk_ctx["enemy_max"] = def_ctx["max_val"]
            def_ctx["enemy_max"] = atk_ctx["max_val"]

            self.log("--- 掷骰后卡牌阶段 ---")
            self.open_card_menu(attacker, "post_roll", atk_ctx)
            self.open_card_menu(defender, "post_roll", def_ctx)

            max_a_raw = max(v for _, v in atk_rolls)
            max_d_raw = max(v for _, v in def_rolls)
            suppress_a = bool(def_ctx.get("suppress_enemy_bonus"))
            suppress_d = bool(atk_ctx.get("suppress_enemy_bonus"))
            if suppress_a or suppress_d:
                self.log("🌥 三石问天·阴：抵消目标队伍的正向骰点修正")
            max_a = (max_a_raw + (0 if suppress_a else atk_ctx.get("final_bonus", 0))
                     - def_ctx.get("enemy_penalty", 0))
            max_d = (max_d_raw + (0 if suppress_d else def_ctx.get("final_bonus", 0))
                     - atk_ctx.get("enemy_penalty", 0))
            max_a = max(1, min(6, max_a))
            max_d = max(1, min(6, max_d))
            max_a, max_d = self._apply_post_roll_autos(
                attacker_team, defender_team, max_a, max_d, max_a_raw, max_d_raw,
                suppress_a=suppress_a, suppress_d=suppress_d)
            self.log(f"修正后最高：发起方 {max_a} vs 被发起方 {max_d}")
            if max_a != max_d:
                break
            # 平局：802 潮汐停泊
            for holder in (attacker, defender):
                if (802 in holder.hand_cards
                        and 802 not in holder.cards_used_this_battle):
                    if self.wait_for_yes_no(f"{holder.name} 潮汐停泊？",actor=holder):
                        holder.cards_used_this_battle.add(802)
                        self._apply_card_effect(holder, 802, {})
                        return
            self.log("平局，双方重投")

        if max_a > max_d:
            winner_team, loser_team = attacker_team, defender_team
            win_side = "atk"
            win_name = attacker.name
        else:
            winner_team, loser_team = defender_team, attacker_team
            win_side = "def"
            win_name = defender.name

        settle_ctx = {"is_win": True, "team": winner_team,
                      "win_bonus": 0, "loss_reduce": 0, "extra_loss": 0,
                      "cap_change": None, "reroll": False,
                      "used_persist": set(), "opponents": loser_team}
        lose_ctx = {"is_win": False, "team": loser_team,
                    "win_bonus": 0, "loss_reduce": 0, "extra_loss": 0,
                    "cap_change": None, "reroll": False,
                    "used_persist": set(), "opponents": winner_team}
        for p in winner_team:
            self.open_card_menu(p, "pre_settle", settle_ctx)
        for p in loser_team:
            self.open_card_menu(p, "pre_settle", lose_ctx)

        self.show_status(
            f"⚔ 团队战：发起方 {max_a} vs 被发起方 {max_d}",
            f"{win_name} 方胜")

        B = sum(l.coins for l in loser_team)
        base = B // 4
        mult = 1
        if any(w.role == "石头" and w.repair for w in winner_team):
            mult *= 2
        if any(w.has_yuan for w in winner_team):
            mult *= 2
        total = base * mult + settle_ctx.get("win_bonus", 0)
        total -= lose_ctx.get("loss_reduce", 0)
        total += lose_ctx.get("extra_loss", 0)
        total = self._apply_settle_autos(winner_team, loser_team, total, B)
        if eagle_dive and win_side == "atk":
            total += 3
            self.log("🦅 俯冲猎杀：胜方 +3 币")
        if eagle_dive and getattr(attacker,'legend_challenge_kind',None) not in ('eagle','victory'):
            total *= 2
        if getattr(attacker,'legend_challenge_kind',None) == 'eagle' and win_side=='atk':
            total = int(total*1.5)
        cap = B - 2 * len(loser_team)
        total = max(0, min(total, cap))
        if lose_ctx.get("cap_change"):
            total = min(total, lose_ctx["cap_change"])
        if settle_ctx.get("cap_change"):
            total = min(total, settle_ctx["cap_change"])
        # 战斗获胜金币受上限约束，但不能先扣败方、后凭空丢失金币。
        total = min(total, sum(max(0,WIN_COINS-w.coins) for w in winner_team))

        self._record_calc(f"对决：发起方最高{max_a} vs 防守方最高{max_d}；败方金币池{B}，基础B//4={base}，倍率{mult}，实际战利品（受保底和卡牌限制）{total}金币。")
        self.log(f"败方总币 {B} → 实际掠夺 {total}")


        # 902 锦鳞护缘：个人结算
        for m in winner_team:
            if 902 in m.hand_cards:
                mult_y = 2 if m.has_yuan else 1
                self._award_coins(m, 3 * mult_y)
                self.log(f"🎴 锦鳞护缘（{m.name}）：赢 +{3*mult_y}")

        if total > 0 and winner_team and loser_team:
            # 公平拆分份额；若有人接近120金币，把装不下的部分转给同队队员。
            share, rem = divmod(total,len(winner_team))
            remaining_bonus=0
            for i,w in enumerate(winner_team):
                intended=share+(1 if i<rem else 0)
                got=self._award_coins(w,intended,taxable=False)
                remaining_bonus += intended-got
            for w in winner_team:
                if remaining_bonus<=0:break
                got=self._award_coins(w,remaining_bonus,taxable=False)
                remaining_bonus-=got
            actual_paid=total-remaining_bonus
            outstanding=actual_paid
            for l in sorted(loser_team,key=lambda x:-x.coins):
                if outstanding<=0:break
                amount=min(outstanding,max(0,l.coins-2))
                l.coins-=amount
                outstanding-=amount
            if outstanding:
                # 理论上已受B-2n上限保护，不应走到这里；防御性回收未支付差额。
                for w in reversed(winner_team):
                    if outstanding<=0:break
                    refund=min(outstanding,w.coins)
                    w.coins-=refund
                    outstanding-=refund
            if remaining_bonus:
                self.log(f"💰 胜方金币上限：本次部分战利品无法入账（{remaining_bonus}币）")
            total=actual_paid

        for p in attacker_team + defender_team:
            if p.role == "石头" and p.repair:
                p.repair = False

        self._apply_post_battle_autos(winner_team, loser_team)
        self._new_battle_rewards(attacker, winner_team, loser_team)

        self.show_status(
            f"🏅 胜方：{'、'.join(w.name for w in winner_team)}",
            f"掠夺 {total} 币")
        self.log(f"🏅 掠夺 {total} 币")
        if self.human_player in winner_team or (not self.single_challenge and self.focus_player in winner_team):
            self.audio.play("win")
        elif self.single_challenge and self.human_player in loser_team:
            self.audio.play("lose")
        self.feedback(f"对决结束：{'、'.join(w.role for w in winner_team)}获胜，战利品{total}金币")
        self.update_display()
        self.check_victory()


    def bankrupt(self, p):
        for cid in list(p.hand_cards):
            self.card_cooldowns[cid]=self.round+2
        p.hand_cards.clear()
        p.alive = False
        p.has_yuan = False
        if p.ally_id is not None:
            ally = self.get_ally(p)
            if ally:
                ally.ally_id = None
            p.ally_id = None
        self.log(f"💀 {p.name} 破产")
        self.audio.play("warning")


    def check_victory(self):
        if self.game_over:
            return
        alive = [p for p in self.players if p.alive]
        if len(self.players) >= 2 and len(alive) <= 1:
            self.game_over = True
            self.winner = alive[0] if alive else None
            self.end_game()
            return
        if len(self.players) == 1 and len(alive) == 0:
            self.game_over = True
            self.winner = None
            self.end_game()
            return
        over = [p for p in alive if p.coins >= WIN_COINS]
        if over:
            top_c = max(p.coins for p in over)
            top = [p for p in over if p.coins == top_c]
            if len(top) == 1:
                self.winner = top[0]
            else:
                self.log("平币，重投 1d6 决胜")
                while True:
                    vals=self._show_3d_roll(len(top),"🏆 平币决胜骰",
                                             "金币相同时按原规则掷骰决定胜者",
                                             [p.name for p in top],
                                             lambda:[roll() for _ in top])
                    rs={p.id:v for p,v in zip(top,vals)}
                    mx = max(rs.values())
                    ws = [p for p in top if rs[p.id] == mx]
                    if len(ws) == 1:
                        self.winner = ws[0]
                        break
            self.game_over = True
            self.end_game()


    def _available_cards(self, player, rarity=None):
        occupied={cid for q in self.players for cid in q.hand_cards}
        blocked={cid for cid,until in self.card_cooldowns.items() if self.round<until}
        return [cid for cid,info in CARD_DB.items()
                if (rarity is None or info['rarity']==rarity)
                and (info['role'] is None or info['role']==player.role)
                and cid not in occupied and cid not in self.used_unique_cards and cid not in blocked]


    def _deal_starter_cards(self):
        for p in self.players:
            ids=self._draw_candidates(p,'common',3)
            if ids:
                cid=self._choose_one_card(p,ids,'开局普通卡三选一')
                if cid is not None:self.add_card_to_hand(p,cid)


    def _draw_candidates(self,p,rarity,count):
        avail=self._available_cards(p,rarity)
        return random.sample(avail,min(len(avail),count))


    def _choose_one_card(self,p,ids,prompt):
        if not ids:return None
        if len(ids)==1:return ids[0]
        selected=self.wait_for_card_choice(prompt,ids,
                   values=[str(cid) for cid in ids],
                   header=f'从{len(ids)}张不同卡牌中选择一张；未选中返回公共卡池',actor=p)
        try:
            answer=int(selected)
            return answer if answer in ids else None
        except (ValueError,TypeError):return None


    def _give_discovery(self,p,rarity,n,source):
        ids=self._draw_candidates(p,rarity,n)
        if not ids:
            self.log(f'{source}：{RARITY_NAME[rarity]}卡已无可用牌，补偿2金币')
            self._award_coins(p,2)
            return None
        chosen=self._choose_one_card(p,ids,f'{source}·奖励选卡')
        if chosen is None:return None
        self.add_card_to_hand(p,chosen)
        return chosen


    def _collection_reward(self,p,cid):
        # 收藏记录与装备/换卡分开，同一唯一卡每名玩家一局只能获得一次奖励。
        if cid in p.collection_seen:return
        p.collection_seen.add(cid)
        if 107 not in p.hand_cards and 205 not in p.hand_cards:return
        base={'common':2,'rare':4,'epic':6,'legend':8}[CARD_DB[cid]['rarity']] if 107 in p.hand_cards else 0
        extra=2 if 205 in p.hand_cards else 0
        gain=min(base+extra,max(0,8-p.collection_reward_this_turn))
        if gain:
            p.collection_reward_this_turn+=gain
            self._award_coins(p,gain)
            self.log(f'📚 {p.role}新收藏【{CARD_DB[cid]["name"]}】：+{gain}金币（回合上限8）')


    def _after_rest(self,p):
        p.rest_total+=1
        if self.weather=='雨':
            old=p.stamina
            p.stamina=min(p.max_stamina,p.stamina+1)
            if p.stamina>old:
                self.log(f'🌧 雨天恢复：额外+{p.stamina-old}体力')
                self._tide_recovery(p)
        if 304 in p.hand_cards:
            self._award_coins(p,2)
            if p.rest_total%2==0:
                rarity=random.choice(('common','rare'))
                self._give_discovery(p,rarity,2,'休整指令·休息累计奖励')
        if p.rebirth_rest_remaining>0:
            p.rebirth_rest_remaining-=1
            self._award_coins(p,4)


    def _set_weather(self,p,w):
        if w not in WEATHER_MULT:return
        old=self.weather
        # 每轮只允许一次真正天气更改；同天气不算更改。
        if old!=w and self.last_weather_change_round==self.round:
            self.log('🌤 本轮天气已经改变过一次，本次维持原天气')
            return
        if old!=w:
            self.last_weather_change_round=self.round
            self.weather_change_context={'old':old,'new':w,'owner':p,'round':self.round}
            self.log(f'🌦 {p.name}改变天气：{old}→{w}')
        self.weather=w


    def _tide_recovery(self,resting):
        ctx=self.weather_change_context
        if not ctx or ctx['round']!=self.round or ctx['new']!='雨':return
        owner=ctx['owner']
        if owner is resting or not owner.alive or 801 not in owner.hand_cards:return
        if owner.tide_stamina_this_round>=2:return
        if owner.stamina<owner.max_stamina:
            owner.stamina+=1
            owner.tide_stamina_this_round+=1
            self.log(f'🌊 听潮识风：{owner.role}因雨天共鸣恢复1体力')


    def _tide_work(self,worker,dice):
        ctx=self.weather_change_context
        if not ctx or ctx['round']!=self.round:return
        owner=ctx['owner']
        if owner is worker or not owner.alive or 801 not in owner.hand_cards:return
        if worker.id in owner.tide_rewarded_victims:return
        old_w=WEATHER_MULT[ctx['old']]; new_w=WEATHER_MULT[ctx['new']]
        if old_w<=new_w:return
        gain=min(max(0,6-owner.tide_coins_this_round),int((old_w-new_w)*dice*.5))
        owner.tide_rewarded_victims.add(worker.id)
        if gain>0:
            owner.tide_coins_this_round+=gain
            self._award_coins(owner,gain)
            self.log(f'🌧 听潮识风：天气差额收益+{gain}金币')


    def _award_work_coins(self,p,gain,kind='serve',weather_dice=None):
        gain=int(gain)
        if 701 in p.hand_cards and p.role=='啾啾':
            gain+=2+(2 if self.get_ally(p) else 0)
        if 1003 in p.hand_cards and p.role=='慢慢':
            gain+=3
        if 703 in p.hand_cards and p.role=='啾啾' and kind=='play':
            gain+=3
        if 107 in p.hand_cards:
            gain=int(gain*.70)
            self.log('📚 收藏流：工作收入−30%')
        if p.prosper_remaining>0:
            gain=int(gain*1.5)
            p.prosper_remaining-=1
        p.in_work_payment=True
        try:
            actual=self._award_coins(p,gain)
        finally:
            p.in_work_payment=False
        p.work_used_this_turn+=1
        p.work_total+=1
        if kind=='play':p.play_total+=1
        if weather_dice is not None:self._tide_work(p,weather_dice)
        if 1002 in p.hand_cards and p.role=='慢慢' and p.work_used_this_turn==1:
            p.stamina=min(p.max_stamina,p.stamina+1)
        if 303 in p.hand_cards and p.work_total%2==0:
            p.store_bonus_choices+=1
            self.log('📣 金字招牌：下次石屋购卡候选+1')
        if 702 in p.hand_cards and p.role=='啾啾' and p.work_total%2==0:
            p.store_bonus_choices+=1
        if 1003 in p.hand_cards and p.role=='慢慢' and p.work_total%2==0:
            p.extra_free_common=True
        if 703 in p.hand_cards and p.role=='啾啾' and kind=='play' and p.play_total%2==0:
            self._give_discovery(p,'rare',2,'满堂喝彩·演出累计奖励')
        if p.prosper_remaining==0 and not getattr(p,'prosper_redeemed',False) and getattr(p,'prosper_started',False):
            p.prosper_redeemed=True
            self._give_discovery(p,'rare',2,'百业兴隆·完成两次工作')
        return actual


    def _simple_serve(self,p):
        if 104 not in p.hand_cards or p.stamina<1:return
        work_d=self.roll_dice(1,title=f'{p.name}·简易待客',subtitle='待客收入按基础75%计算',labels=[p.name],owners=[p])[0]
        ctx={'bonus':0,'mult':1,'no_stamina_cost':False}
        if 203 in p.hand_cards and p.work_used_this_turn==0:
            ctx['no_stamina_cost']=True;ctx['bonus']+=1
        if not ctx['no_stamina_cost']:p.stamina-=1
        base=int((work_d*WEATHER_MULT[self.weather]+4)*.75)
        if p.role=='慢慢':base+=2
        if p.role=='啾啾':base=int(base*1.2)
        if 303 in p.hand_cards:base=int(base*1.25)
        if 701 in p.hand_cards and self.get_ally(p):base+=2
        result=self._award_work_coins(p,base+ctx['bonus'],kind='simple',weather_dice=work_d)
        self.log(f'🔔 迎客铃：{p.name}简易待客获得{result}金币')
        self.show_status(f'{p.name}·简易待客',f'工作骰{work_d}，获得{result}金币')
        self.update_display()


    def _sail_dive(self,p):
        targets=[q for q in self.players if q is not p and q.alive and q is not self.get_ally(p)]
        if not targets or p.stamina<1:return
        p.stamina-=1;p.dive_used_this_turn+=1
        target=self.choose_target('帆顶俯冲目标',targets,actor=p)
        if target:self.battle(p,target,eagle_dive=True)
        else:p.stamina+=1;p.dive_used_this_turn-=1


    def _new_battle_rewards(self,attacker,winners,losers):
        for p in losers:
            if 302 in p.hand_cards and not getattr(p,'guarantee_lost_round',False):
                p.guarantee_lost_round=True
                self._give_discovery(p,'common',2,'保底契约·首次战败奖励')
        if attacker in winners:
            if 603 in attacker.hand_cards and attacker.role=='石头' and attacker.battle_won_this_turn<1:
                self._give_discovery(attacker,'rare',2,'猎杀本能·获胜奖励')
            attacker.battle_won_this_turn+=1
        kind=getattr(attacker,'legend_challenge_kind',None)
        if kind=='victory':
            rarity='epic' if attacker in winners else 'common'
            self._give_discovery(attacker,rarity,2,'凯旋之约·挑战奖励')


    def _discover_after_location(self,p,d):
        if p.free_discovery_this_turn or d not in (1,2,6) or not p.alive:return
        p.free_discovery_this_turn=True
        rate={1:.45,2:.40,6:.60}[d]
        if random.random()>=rate:
            self.log(f'🌟 {p.name}在{LOCATION_NAMES[d]}没有发现新卡')
            return
        rarity=random.choices(('common','rare','epic'),weights=(45,40,15),k=1)[0]
        self._give_discovery(p,rarity,2,f'{LOCATION_NAMES[d]}·探索奖励')


    def _maybe_reroll_with_903(self, results, owner_list, title, subtitle,
                               labels, adjust=None):
        if not owner_list:
            return results
        seen = []
        for owner in owner_list:
            if owner is not None and owner not in seen:
                seen.append(owner)
        for owner in seen:
            if not (owner is not None and owner.alive
                    and (owner is self.focus_player or
                         (self.single_challenge and getattr(owner,"is_bot",False)))
                    and owner.role == "锦仔" and 903 in owner.hand_cards
                    and 903 not in owner.card_cd_turn
                    and not getattr(owner, "mingding_active", False)):
                continue
            positions = [i for i, o in enumerate(owner_list)
                         if o is owner and i < len(results)]
            if not positions:
                continue
            shown = " / ".join(str(results[i]) for i in positions)
            if self.wait_for_yes_no(
                    f"🎴 {owner.name}：本次点数 {shown}，"
                    f"使用【并肩同游】免费重掷吗？（每回合1次）",
                    actor=owner, context={"shown_values":[results[i] for i in positions],"phase":"roll"}):
                owner.card_cd_turn.add(903)
                fresh = list(results)
                for i in positions:
                    value = roll()
                    if adjust is not None:
                        value = int(adjust(i, value, owner))
                    fresh[i] = value
                self.log(f"🎴 并肩同游（{owner.name}）：免费重掷 "
                         f"{' / '.join(str(results[i]) for i in positions)} → "
                         f"{' / '.join(str(fresh[i]) for i in positions)}")
                old_auto=self._roll_for_bot
                if self.single_challenge and getattr(owner,"is_bot",False):
                    self._roll_for_bot=True
                try:
                    self._play_roll_animation(
                        fresh, f"🎴 并肩同游 · {owner.name} 免费重掷",
                        "本次重掷免费，结果随机，不保留较高值", labels)
                finally:
                    self._roll_for_bot=old_auto
                return fresh
        return results

