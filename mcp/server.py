"""运镜库 MCP 插件（不依赖第三方包，标准输入输出 JSON-RPC）。检索逻辑和 tools/search.py 是同一套。

注册（Claude Code / Claude 桌面版 Code 页）：
  claude mcp add --scope user camera-move-library -- python -I -X utf8 C:\\Users\\langh\\repos\\camera-move-library\\mcp\\server.py
"""
import io, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import search as S  # noqa: E402

sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", newline="\n")

INSTRUCTIONS = ("运镜库：写镜头表的「运镜」栏、写视频提示词里镜头怎么动时用。先 search_moves 按情绪 / 内容 / 模型挑候选，"
                "再 get_move 取提示词（中英）、翻车点、各模型写法和用户提过的意见；换模型前用 model_camera_guide 查那个模型官方怎么控运镜。"
                "生成任何视频前先报哪几段、怎么做、多少钱，等用户明确同意。")
STR = {"type": "string"}
TOOLS = [
    {"name": "search_moves", "description": "搜运镜。query 是关键词（中文名、英文名、别名、用途、情绪，空格分开）；其余是筛选，都可不填。只填筛选不填 query 时基础的、广告里最常用的排前面；什么都不填不返回结果。单个字只在名字、别名里找；多个词没有全中时给部分命中的并标「中了」；筛选词填错会列出能填的词。",
     "inputSchema": {"type": "object", "properties": {
         "query": STR, "type": {**STR, "description": "运动类型，如 推拉、环绕、跟拍、升降、变焦、转场式运镜、界面与代码运镜、景别、角度机位（list_facets 看全部）"},
         "level": {**STR, "description": "基础 / 进阶 / 组合 / 转场 / 角度景别"},
         "content": {**STR, "description": "适合拍什么，如 产品特写、口播真人、人物/时尚、界面录屏"},
         "genre": {**STR, "description": "片种，如 产品宣传片（宣传广告）、产品发布片、品牌片、数字人口播、解说片；旧叫法也认"},
         "model": {**STR, "description": "只留这个模型有专门叫法 / 按钮的条目，键如 seedance、kling、veo、hailuo、wan、runway、higgsfield、code（后期 / 代码做）。运镜名是通用的，不填也行：任何模型都能照通用提示词写"},
         "intent": {**STR, "description": "用途，如 开场抓眼球、展示产品细节、交代环境和场面、突出人物和情绪、跟着动作走、揭晓、转场、结尾收住、口播画面不呆板"},
         "mood": {**STR, "description": "稳定克制 / 高级舒缓 / 沉浸代入 / 紧张冲击 / 真实随性 / 炫技眩晕"},
         "has_video": {"type": "boolean", "description": "true 只要有示例片的"}, "limit": {"type": "integer"}}}},
    {"name": "get_move", "description": "按卡号（或准确的中文名 / 英文名 / 别名）取一条运镜的全部内容：怎么动、感觉、适用、搭配、翻车点、中英提示词、各模型写法、用户意见、相近条目、来源。",
     "inputSchema": {"type": "object", "properties": {"id": STR}, "required": ["id"]}},
    {"name": "list_facets", "description": "运镜库有哪些分类、各多少条，模型键对照。", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "model_camera_guide", "description": "某个视频模型官方怎么控制运镜：参数、预设 / 指令全表、官方点名的运镜词、推荐句式、限制、出处和查的日期。key 不填列出全部模型。",
     "inputSchema": {"type": "object", "properties": {"key": STR}}},
]
CALL = {"search_moves": S.search, "get_move": S.get, "list_facets": S.facets, "model_camera_guide": S.model_info}


def handle(req):
    m, p = req.get("method"), req.get("params") or {}
    if m == "initialize":
        return {"protocolVersion": p.get("protocolVersion", "2024-11-05"), "capabilities": {"tools": {}},
                "serverInfo": {"name": "camera-move-library", "version": "1.0"}, "instructions": INSTRUCTIONS}
    if m == "tools/list":
        return {"tools": TOOLS}
    if m == "tools/call":
        try:
            a = p.get("arguments") or {}
            r = CALL[p["name"]](**a)
            if p["name"] == "search_moves": r = S.sou.finish(r, a.get("query", ""))
            return {"content": [{"type": "text", "text": S.sou.dump(r)}]}
        except Exception as e:
            return {"content": [{"type": "text", "text": f"出错：{e!r}"}], "isError": True}
    if m == "ping":
        return {}
    return None


for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        req = json.loads(line)
    except Exception:
        continue
    if "id" not in req:
        continue
    res = handle(req)
    out = {"jsonrpc": "2.0", "id": req["id"]}
    out.update({"result": res} if res is not None else {"error": {"code": -32601, "message": "method not found"}})
    sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
    sys.stdout.flush()
