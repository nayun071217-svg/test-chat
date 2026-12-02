"""나는 어떤 디자이너일까? — Groq BYOK 디자이너 유형 챗봇 (Streamlit)

실행:  streamlit run app.py
"""
import base64
import io
import json
import math
import os
import re

import streamlit as st
from groq import Groq
from PIL import Image, ImageDraw, ImageFilter, ImageFont

st.set_page_config(page_title="나는 어떤 디자이너일까?", page_icon="📸", layout="centered")

N_QUESTIONS = 6
MODELS = ["openai/gpt-oss-120b", "llama-3.3-70b-versatile", "openai/gpt-oss-20b"]
AX = [("X", "P", "탐험형", "정밀형"), ("A", "F", "미학형", "기능형"), ("S", "T", "몰입형", "협업형")]
TYPES = {
    "XAS": dict(name="자유로운 비주얼 몽상가", pc="#ffc4b3", deep="#d9573b", desc="머릿속 이미지를 거침없이 꺼내는 아티스트형",
                tags=["#상상력폭발", "#무드보드장인", "#새벽감성"], fields=["일러스트레이션", "아트워크", "그래픽 아트"], tools=["Procreate", "Illustrator", "Blender"], mate="PAT"),
    "XAT": dict(name="트렌드를 이끄는 무드 메이커", pc="#ffc6dd", deep="#d63f7f", desc="분위기를 읽고 팀의 감각을 끌어올리는 아트디렉터형",
                tags=["#트렌드세터", "#분위기메이커", "#핀터레스트중독"], fields=["브랜드 캠페인", "아트 디렉션", "패션·뷰티"], tools=["Figma", "Pinterest", "After Effects"], mate="PAS"),
    "XFS": dict(name="뚝딱 만드는 프로토타입 발명가", pc="#d6c9ff", deep="#6b4fd6", desc="일단 만들어 보며 답을 찾는 실험가형",
                tags=["#일단만들어봄", "#실험정신", "#인터랙션덕후"], fields=["인터랙션 디자인", "크리에이티브 코딩", "프로토타이핑"], tools=["ProtoPie", "p5.js", "Framer"], mate="PFT"),
    "XFT": dict(name="아이디어를 여는 퍼실리테이터", pc="#ffe39a", deep="#b07d00", desc="사람들의 생각을 모아 문제를 새로 정의하는 촉진자형",
                tags=["#포스트잇부자", "#브레인스토밍", "#질문하는사람"], fields=["서비스 디자인", "UX 리서치", "디자인 씽킹"], tools=["FigJam", "Miro", "Notion"], mate="PFS"),
    "PAS": dict(name="1픽셀도 놓치지 않는 디테일 장인", pc="#c4dbff", deep="#3b6fd1", desc="글자 간격 하나에도 이유가 있는 장인형",
                tags=["#자간집착", "#디테일장인", "#완성도최고"], fields=["타이포그래피", "편집 디자인", "아이콘·폰트"], tools=["InDesign", "Glyphs", "Illustrator"], mate="XAT"),
    "PAT": dict(name="브랜드를 지키는 스타일 가디언", pc="#bdebd9", deep="#2a9d78", desc="일관된 톤을 지키며 팀과 결과물을 맞추는 수호자형",
                tags=["#톤앤매너", "#브랜드수호자", "#가이드라인"], fields=["브랜드 아이덴티티", "BX 디자인", "패키지"], tools=["Illustrator", "Figma 라이브러리", "Frontify"], mate="XAS"),
    "PFS": dict(name="논리로 짓는 시스템 건축가", pc="#d5dde4", deep="#4f6475", desc="규칙과 구조로 흔들리지 않는 틀을 만드는 설계자형",
                tags=["#컴포넌트정리", "#규칙만들기", "#구조덕후"], fields=["디자인 시스템", "정보 구조(IA)", "UI 디자인"], tools=["Figma Variables", "Tokens Studio", "Storybook"], mate="XFT"),
    "PFT": dict(name="모두를 잇는 프로덕트 조율가", pc="#b4e4f2", deep="#1f8fb3", desc="사용자·개발·비즈니스 사이에서 최선을 찾는 전략가형",
                tags=["#소통왕", "#사용자우선", "#팀플리더"], fields=["프로덕트 디자인", "UX 리드", "서비스 기획"], tools=["Figma", "Jira", "Amplitude"], mate="XFS"),
}

# ---------------------------------------------------------------- 스타일 (인스타 감성)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Noto+Sans+KR:wght@400;500;700&display=swap');
.stApp{background:radial-gradient(60vw 50vw at 0% 0%,#ffe3d6,transparent 70%),radial-gradient(55vw 45vw at 100% 15%,#e9e0ff,transparent 70%),#fbf6f1;color:#2b2730}
html,body,.stApp,.stMarkdown,p,li,label,input,textarea,button{font-family:"Noto Sans KR",sans-serif;word-break:keep-all}
h1,h2,h3,.serif{font-family:"Gowun Batang",serif!important;color:#2b2730!important;letter-spacing:0;word-break:keep-all}
.stApp h3{font-size:20px!important;padding-top:.6rem}
.block-container{max-width:760px;padding-top:4.5rem}
header[data-testid=stHeader]{background:transparent}
.hero h1{font-size:clamp(34px,6vw,50px);line-height:1.2;margin:0 0 10px;padding:0}
.hero p{color:#8a8088;font-size:17px;margin:0 0 12px}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0}
.tags span{padding:3px 12px;border-radius:20px;background:#fff;border:1px solid #ece3dc;font-size:14px;color:var(--deep,#d63f7f)}
.wall{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px 12px;padding:18px 4px 8px}
.pol{position:relative;background:#fff;padding:7% 7% 0;border-radius:3px;box-shadow:0 2px 4px rgba(60,40,50,.08),0 12px 28px rgba(60,40,50,.12);transition:transform .3s}
.wall .pol:nth-child(4n+1){transform:rotate(-4deg)}.wall .pol:nth-child(4n+2){transform:rotate(3deg) translateY(10px)}
.wall .pol:nth-child(4n+3){transform:rotate(-2deg)}.wall .pol:nth-child(4n){transform:rotate(5deg) translateY(6px)}
.wall .pol:hover{transform:scale(1.06)}
.pol:before{content:"";position:absolute;top:-9px;left:50%;width:46%;height:18px;transform:translateX(-50%) rotate(-3deg);background:rgba(255,236,170,.8)}
.wall .pol:nth-child(even):before{background:rgba(205,225,255,.8);transform:translateX(-50%) rotate(4deg)}
.pol img{display:block;width:100%;aspect-ratio:1}
.cap{font-family:"Gowun Batang",serif;padding:8px 2px 10px;font-size:12px;line-height:1.35;text-align:center;color:#2b2730}.cap b{display:block}
.no{color:#8a8088;font-size:11px}
.story{aspect-ratio:9/16;border-radius:22px;padding:9% 9% 7%;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 20px 50px rgba(60,40,50,.18)}
.story .top{font:700 13px "Gowun Batang",serif;text-align:center;opacity:.75;color:#2b2730}
.story .pol{margin:10% 6% 0;transform:rotate(-3deg)}
.story .hl{font:700 15px/1.55 "Gowun Batang",serif;text-align:center;margin:auto 0 0;color:#2b2730}
.story .ht{text-align:center;font-size:13px;margin-top:8px}.story .ht span{white-space:nowrap}
.axis{margin:12px 0}.axis .ends{display:flex;justify-content:space-between;font-size:14px;color:#8a8088}.axis .on{color:#2b2730;font-weight:700}
.track{position:relative;height:10px;border-radius:5px;background:#f0e8e2;margin-top:6px}.track i{position:absolute;top:0;bottom:0;border-radius:5px}
/* 버튼 */
.stButton>button,.stDownloadButton>button{border-radius:999px;min-height:46px;padding:0 22px;font-weight:700;border:1px solid #ece3dc;background:#fff;color:#2b2730}
.stButton>button[kind=primary],.stDownloadButton>button[kind=primary]{background:linear-gradient(135deg,#b49bff,#ff8fb8 55%,#ffb38a);border:0;color:#fff;box-shadow:0 6px 18px rgba(255,120,170,.3)}
/* DM 스타일 채팅 */
[data-testid=stChatMessage]{background:transparent;padding:4px 0;gap:10px;align-items:flex-end}
[data-testid=stChatMessageContent]{flex:0 1 auto;width:auto;max-width:86%;margin:0 auto 0 0;background:#f3ece6;border-radius:22px 22px 22px 6px;padding:10px 16px}
[data-testid=stChatMessage]:has([aria-label="Chat message from user"]){flex-direction:row-reverse}
[data-testid=stChatMessageContent][aria-label="Chat message from user"]{margin:0 0 0 auto;background:linear-gradient(135deg,#b49bff,#ff8fb8 55%,#ffb38a);border-radius:22px 22px 6px 22px}
[data-testid=stChatMessageContent][aria-label="Chat message from user"] p{color:#fff}
[data-testid=stChatMessageContent] p{margin:0 0 .5em!important;line-height:1.65}
[data-testid=stChatMessageContent] [data-testid=stMarkdownContainer]{margin-bottom:0!important}
[data-testid=stChatMessageContent] p:last-child,[data-testid=stChatMessageContent] ul:last-child{margin-bottom:0!important}
.bars{display:flex;gap:4px;margin:6px 0 12px}.bars i{flex:1;height:3px;border-radius:2px;background:#ece3dc}.bars i.on{background:#2b2730}
.dmh{display:flex;align-items:center;gap:12px;padding:6px 0 12px;border-bottom:1px solid #ece3dc;margin-bottom:8px}
.ring{width:46px;height:46px;border-radius:50%;padding:2.5px;background:linear-gradient(135deg,#b49bff,#ff8fb8 55%,#ffb38a);flex:none}
.ring i{display:grid;place-items:center;width:100%;height:100%;border-radius:50%;background:#fff;border:2px solid #fff;font:700 17px "Gowun Batang",serif;font-style:normal}
.dmh b{display:block;line-height:1.3}.dmh small{color:#8a8088}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------- 엠블럼 (유형 코드 → 도형)
def blob_points(cx, cy, r, k, steps=12):
    p = []
    for i in range(10):
        a = i / 10 * math.tau
        rr = r * (1 + .13 * math.sin(3 * a + k) + .06 * math.cos(5 * a + k))
        p.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    out = []
    for i in range(10):
        s, c, e = mid(p[i - 1], p[i]), p[i], mid(p[i], p[(i + 1) % 10])
        for t in range(steps):
            t /= steps
            out.append(((1 - t) ** 2 * s[0] + 2 * (1 - t) * t * c[0] + t * t * e[0],
                        (1 - t) ** 2 * s[1] + 2 * (1 - t) * t * c[1] + t * t * e[1]))
    return out


def shapes(code):
    solo = code[2] == "S"
    return [(100, 100, 64)] if solo else [(66, 78, 40), (136, 84, 40), (100, 142, 40)]


def emblem_svg(code):
    ex, ae, solo, ink = code[0] == "X", code[1] == "A", code[2] == "S", "#2b2730"
    g = ""
    if not ae:
        g += (f'<path d="M100 22V178M22 100H178" stroke="{ink}" stroke-opacity=".3" stroke-width="2" stroke-dasharray="4 6"/>' if solo else
              f'<path d="M66 78L136 84L100 142Z" stroke="{ink}" stroke-opacity=".45" stroke-width="2" fill="none"/>')
    for i, (x, y, r) in enumerate(shapes(code)):
        op = .95 if solo else [.95, .8, .65][i]
        st_ = (f'fill="#fff" fill-opacity="{op}" stroke="{ink}" stroke-opacity=".12" stroke-width="2"' if ae else
               f'fill="none" stroke="{ink}" stroke-width="4.5"')
        if ex:
            pts = blob_points(x, y, r, i * 2 + 1, 4)
            g += f'<path d="M{" L".join(f"{a:.1f} {b:.1f}" for a, b in pts)}Z" {st_} stroke-linejoin="round"/>'
        else:
            h = r * .88
            g += f'<rect x="{x-h:.1f}" y="{y-h:.1f}" width="{2*h:.1f}" height="{2*h:.1f}" rx="{r*.2:.1f}" {st_}/>'
            if ae:
                g += f'<path d="M{x-h:.1f} {y}H{x+h:.1f}M{x} {y-h:.1f}V{y+h:.1f}" stroke="{ink}" stroke-opacity=".15" stroke-width="1.5"/>'
        if not ae:
            g += f'<circle cx="{x}" cy="{y}" r="6.5" fill="{ink}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-30 -30 260 260">{g}</svg>'


def pol_html(code):
    t = TYPES[code]
    src = "data:image/svg+xml;base64," + base64.b64encode(emblem_svg(code).encode()).decode()
    return (f'<div class="pol"><img src="{src}" style="background:{t["pc"]}" alt=""><div class="cap">'
            f'<span class="no">designer no. {code}</span><b>{t["name"]}</b></div></div>')


# ---------------------------------------------------------------- Groq 호출 (BYOK)
def client():
    return Groq(api_key=st.session_state.api_key.strip())


def stream_text(messages, temperature=.8):
    resp = client().chat.completions.create(model=st.session_state.model, messages=messages,
                                            temperature=temperature, max_tokens=2048, stream=True)
    for chunk in resp:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content


def ask_json(messages):
    kw = dict(model=st.session_state.model, messages=messages, temperature=.3, max_tokens=2048)
    try:
        text = client().chat.completions.create(response_format={"type": "json_object"}, **kw).choices[0].message.content
    except Exception as e:  # JSON 모드를 지원하지 않는 모델이면 일반 모드로 재시도
        if "response_format" not in str(e) and "json" not in str(e).lower():
            raise
        text = client().chat.completions.create(**kw).choices[0].message.content
    m = re.search(r"\{[\s\S]*\}", text or "")
    if not m:
        raise ValueError("분석 결과를 읽지 못했어요. 다시 시도해 주세요.")
    return json.loads(m.group(0))


def friendly(e):
    s = str(e)
    if "401" in s or "invalid_api_key" in s.lower() or "Invalid API Key" in s:
        return "API 키가 올바르지 않아요. 키를 다시 확인해 주세요."
    if "429" in s or "rate" in s.lower():
        return "무료 사용량 한도에 걸렸어요. 잠시 후 다시 시도하거나 더 가벼운 모델을 골라 보세요."
    return s


# ---------------------------------------------------------------- 상태
ss = st.session_state
for k, v in dict(api_key="", model=MODELS[0], models=MODELS, phase="setup", name="", field="",
                 iv=[], answers=0, result=None, chat=[], pending=None).items():
    ss.setdefault(k, v)


def who():
    return f"이름: {ss.name or '미입력'} / 관심 분야: {ss.field or '미입력'}"


def iv_system(n):
    return f"""당신은 '나는 어떤 디자이너일까?' 테스트의 다정한 AI 면접관이에요. 인스타 DM처럼 가볍고 친근한 존댓말(~요체)로 대화하며 사용자의 디자이너 성향을 세 가지 축에서 알아냅니다.
1) 탐험형 vs 정밀형: 아이디어를 넓게 펼치는가, 완성도를 끝까지 다듬는가
2) 미학형 vs 기능형: 아름다움·감성을 우선하는가, 사용자 문제 해결을 우선하는가
3) 몰입형 vs 협업형: 혼자 깊게 파고드는가, 사람들과 주고받으며 만드는가
규칙:
- 한 번에 질문 딱 하나. 구체적인 디자인 작업 상황을 그리는 시나리오 질문으로, 2~3문장 이내. 메시지 전체를 짧게.
- 비전공자도 답할 수 있게 쉬운 말로. 선택지를 주지 말고 자유롭게 답하게 하세요.
- 이전 답변이 있으면 먼저 한 문장으로 가볍게 공감하고(평가·유형 언급 금지) 다음 질문으로 넘어가세요.
- 아직 덜 드러난 축을 우선 탐색하세요. 답이 모호했다면 같은 축을 다른 상황으로 다시 물어도 됩니다.
- 결과나 유형은 절대 미리 말하지 마세요. 마크다운 제목은 쓰지 마세요. 반드시 한국어로.
지금은 총 {N_QUESTIONS}개 중 {n}번째 질문입니다.{' 첫 인사는 한 문장으로 짧게.' if n == 1 else ''}
사용자 정보 — {who()}"""


def hashtags(R):
    t = TYPES[R["code"]]
    return t["tags"] + ["#" + "".join((a[2] if R["s"][i] > 50 else a[3])[:2] for i, a in enumerate(AX))]


# ---------------------------------------------------------------- 스토리 이미지 (1080×1920, Pillow)
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")


def font(size, bold=True):
    path = os.path.join(FONT_DIR, "GowunBatang-Bold.ttf" if bold else "GowunBatang-Regular.ttf")
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default(size)


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def wrap(text, f, max_w):
    lines, line = [], ""
    for word in text.split(" "):
        trial = (line + " " + word).strip()
        if f.getlength(trial) <= max_w:
            line = trial
            continue
        if line:
            lines.append(line)
        line = ""
        for ch in word:
            if f.getlength(line + ch) > max_w:
                lines.append(line)
                line = ""
            line += ch
    if line:
        lines.append(line)
    return lines


def emblem_png(code, size):
    S = 4  # 4배로 그린 뒤 축소해서 매끄럽게
    im = Image.new("RGBA", (200 * S, 200 * S), (0, 0, 0, 0))
    ex, ae, solo = code[0] == "X", code[1] == "A", code[2] == "S"
    ink = (43, 39, 48)
    d = ImageDraw.Draw(im)
    if not ae:
        if solo:
            d.line([(100 * S, 22 * S), (100 * S, 178 * S)], fill=ink + (70,), width=2 * S)
            d.line([(22 * S, 100 * S), (178 * S, 100 * S)], fill=ink + (70,), width=2 * S)
        else:
            d.line([(66 * S, 78 * S), (136 * S, 84 * S), (100 * S, 142 * S), (66 * S, 78 * S)], fill=ink + (110,), width=2 * S)
    for i, (x, y, r) in enumerate(shapes(code)):
        layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        op = 242 if solo else [242, 204, 166][i]
        h = r * .88
        box = [(x - h) * S, (y - h) * S, (x + h) * S, (y + h) * S]
        pts = [(a * S, b * S) for a, b in blob_points(x, y, r, i * 2 + 1)]
        if ae:
            if ex:
                ld.polygon(pts, fill=(255, 255, 255, op), outline=ink + (30,), width=2 * S)
            else:
                ld.rounded_rectangle(box, r * .2 * S, fill=(255, 255, 255, op), outline=ink + (30,), width=2 * S)
                ld.line([((x - h) * S, y * S), ((x + h) * S, y * S)], fill=ink + (40,), width=int(1.5 * S))
                ld.line([(x * S, (y - h) * S), (x * S, (y + h) * S)], fill=ink + (40,), width=int(1.5 * S))
        else:
            if ex:
                ld.line(pts + [pts[0]], fill=ink + (255,), width=int(4.5 * S), joint="curve")
            else:
                ld.rounded_rectangle(box, r * .2 * S, outline=ink + (255,), width=int(4.5 * S))
            ld.ellipse([(x - 6.5) * S, (y - 6.5) * S, (x + 6.5) * S, (y + 6.5) * S], fill=ink + (255,))
        im = Image.alpha_composite(im, layer)
    return im.resize((size, size), Image.LANCZOS)


def story_png(R):
    t, W, H = TYPES[R["code"]], 1080, 1920
    pc, deep, ink, mute = hex_rgb(t["pc"]), hex_rgb(t["deep"]), (43, 39, 48), (138, 128, 136)
    end = (255, 246, 240)
    grad = Image.new("RGB", (1, H))
    for yy in range(H):
        k = min(1, yy / (H * .78))
        grad.putpixel((0, yy), tuple(int(pc[c] + (end[c] - pc[c]) * k) for c in range(3)))
    img = grad.resize((W, H)).convert("RGBA")
    deco = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(deco)
    dd.ellipse([W * .9 - 260, H * .12 - 260, W * .9 + 260, H * .12 + 260], fill=(255, 255, 255, 90))
    dd.ellipse([W * .05 - 200, H * .55 - 200, W * .05 + 200, H * .55 + 200], fill=(255, 255, 255, 90))
    img = Image.alpha_composite(img, deco)
    d = ImageDraw.Draw(img)
    d.text((W / 2, 190), (f"{ss.name}의 " if ss.name else "") + "디자이너 유형은", font=font(40), fill=ink + (190,), anchor="ms")

    # 폴라로이드
    pw, ph, pad = 720, 880, 48
    pol = Image.new("RGBA", (pw, ph), (255, 255, 255, 255))
    pd = ImageDraw.Draw(pol)
    sq = pw - pad * 2
    pd.rectangle([pad, pad, pad + sq, pad + sq], fill=pc)
    em = emblem_png(R["code"], int(sq * .74))
    pol.alpha_composite(em, (pad + int(sq * .13), pad + int(sq * .13)))
    pd.text((pw / 2, pad + sq + 62), "designer no. " + R["code"], font=font(30, False), fill=mute, anchor="ms")
    name_f = font(46)
    while name_f.getlength(t["name"]) > pw - 60:
        name_f = font(name_f.size - 2)
    pd.text((pw / 2, pad + sq + 124), t["name"], font=name_f, fill=ink, anchor="ms")
    tape = Image.new("RGBA", (300, 48), (255, 236, 170, 215))
    big = Image.new("RGBA", (pw + 200, ph + 200), (0, 0, 0, 0))
    big.alpha_composite(pol, (100, 100))
    big.alpha_composite(tape.rotate(3, expand=True, resample=Image.BICUBIC), (100 + pw // 2 - 152, 72))
    big = big.rotate(3, expand=True, resample=Image.BICUBIC)
    shadow = Image.new("RGBA", big.size, (0, 0, 0, 0))
    shadow.paste((60, 40, 50, 70), mask=big.split()[3].point(lambda a: 255 if a > 200 else 0))
    shadow = shadow.filter(ImageFilter.GaussianBlur(30))
    x0, y0 = (W - big.width) // 2, 280 - 120
    img.alpha_composite(shadow, (x0, y0 + 24))
    img.alpha_composite(big, (x0, y0))
    d = ImageDraw.Draw(img)

    hl_f = font(50)
    lines = wrap(f"“{R.get('headline') or t['desc']}”", hl_f, W - 200)[:3]
    for i, line in enumerate(lines):
        d.text((W / 2, 1300 + i * 74), line, font=hl_f, fill=ink, anchor="ms")
    y = 1300 + len(lines) * 74 + 40
    for line in wrap(" ".join(hashtags(R)), font(36), W - 180):
        d.text((W / 2, y), line, font=font(36), fill=deep, anchor="ms")
        y += 54
    y += 30
    pills = [(a[2] if R["s"][i] > 50 else a[3]) + f" {max(R['s'][i], 100 - R['s'][i])}%" for i, a in enumerate(AX)]
    pf = font(32, False)
    ws = [pf.getlength(p) + 56 for p in pills]
    sx = (W - sum(ws) - 48) / 2
    for p, w in zip(pills, ws):
        d.rounded_rectangle([sx, y, sx + w, y + 70], 35, fill=(255, 255, 255, 220))
        d.text((sx + w / 2, y + 46), p, font=pf, fill=ink, anchor="ms")
        sx += w + 24
    d.text((W / 2, 1790), "찰떡 파트너 · " + TYPES[t["mate"]]["name"], font=font(30, False), fill=mute, anchor="ms")
    d.text((W / 2, 1846), "나는 어떤 디자이너일까?", font=font(26, False), fill=mute, anchor="ms")
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "PNG")
    return buf.getvalue()


# ---------------------------------------------------------------- 사이드바: BYOK
with st.sidebar:
    st.markdown("### 🔑 내 Groq API 키")
    ss.api_key = st.text_input("API 키 (gsk_로 시작)", value=ss.api_key, type="password", placeholder="gsk_...")
    st.caption("키는 이 세션에서만 쓰이고 어디에도 저장되지 않아요. 발급: [console.groq.com/keys](https://console.groq.com/keys)")
    ss.model = st.selectbox("모델", ss.models, index=ss.models.index(ss.model) if ss.model in ss.models else 0)
    if st.button("내 키로 모델 목록 불러오기", use_container_width=True):
        try:
            ids = sorted(m.id for m in client().models.list().data
                         if not re.search(r"whisper|tts|guard|orpheus|playai|prompt|compound", m.id, re.I))
            ss.models = ids or MODELS
            st.success(f"모델 {len(ids)}개를 불러왔어요.")
            st.rerun()
        except Exception as e:
            st.error(friendly(e))


def axis_html(R, deep):
    out = ""
    for i, a in enumerate(AX):
        v = R["s"][i]
        left = v > 50
        pct = v if left else 100 - v
        bar = f"right:50%;width:{v-50}%" if left else f"left:50%;width:{50-v}%"
        out += (f'<div class="axis"><div class="ends"><span class="{"on" if left else ""}">{a[2]}{f" {pct}%" if left else ""}</span>'
                f'<span class="{"" if left else "on"}">{"" if left else f"{pct}% "}{a[3]}</span></div>'
                f'<div class="track"><i style="background:{deep};{bar}"></i></div></div>')
    return out


def avatar(role):
    return "🧑‍🎨" if role == "user" else "✨"


# ---------------------------------------------------------------- 1. 시작 화면
if ss.phase == "setup":
    st.markdown('<div class="hero"><h1>나는 어떤<br>디자이너일까?</h1>'
                '<p>AI 면접관과 DM 하듯 6개의 질문에 답하면, 당신만의 디자이너 폴라로이드를 골라 드려요.</p>'
                '<div class="tags"><span>#AI인터뷰</span><span>#6문항</span><span>#8가지유형</span><span>#스토리공유</span></div></div>',
                unsafe_allow_html=True)
    st.markdown('<div class="wall">' + "".join(pol_html(c) for c in TYPES) + "</div>", unsafe_allow_html=True)
    st.write("")
    c1, c2 = st.columns(2)
    ss.name = c1.text_input("이름 또는 닉네임 (선택)", value=ss.name, placeholder="예: 민지")
    ss.field = c2.text_input("관심 분야 (선택)", value=ss.field, placeholder="예: 시각디자인 2학년, UX 지망")
    if st.button("인터뷰 시작하기", type="primary"):
        if not ss.api_key.strip().startswith("gsk_"):
            st.error("왼쪽 사이드바에 Groq API 키(gsk_...)를 먼저 입력해 주세요. (휴대폰은 왼쪽 위 » 버튼)")
        else:
            ss.update(phase="interview", iv=[], answers=0, result=None, chat=[])
            st.rerun()

# ---------------------------------------------------------------- 2. 인터뷰
elif ss.phase == "interview":
    bars = "".join(f'<i class="{"on" if i < ss.answers else ""}"></i>' for i in range(N_QUESTIONS))
    st.markdown(f'<div class="bars">{bars}</div><div class="dmh"><div class="ring"><i>AI</i></div><div><b>AI 면접관</b>'
                f'<small>질문 {min(ss.answers + 1, N_QUESTIONS)} / {N_QUESTIONS}</small></div></div>', unsafe_allow_html=True)
    for m in ss.iv:
        with st.chat_message(m["role"], avatar=avatar(m["role"])):
            st.markdown(m["content"])

    if ss.answers >= N_QUESTIONS:  # 분석
        with st.spinner("답변을 읽고 폴라로이드를 고르는 중이에요…"):
            try:
                transcript = "\n".join(("질문: " if m["role"] == "assistant" else "답변: ") + m["content"] for m in ss.iv)
                types_list = ", ".join(f"{c} {t['name']}" for c, t in TYPES.items())
                j = ask_json([{"role": "system", "content": f"""당신은 디자이너 성향 분석가입니다. 인터뷰를 읽고 JSON 객체만 출력하세요. 한국어로, 다정한 인스타 감성 말투로.
축 점수(0~100 정수, 50은 금지): explore(높을수록 탐험형, 낮을수록 정밀형), aesthetic(높을수록 미학형, 낮을수록 기능형), solo(높을수록 몰입형, 낮을수록 협업형).
참고 유형: {types_list}
형식: {{"explore":0,"aesthetic":0,"solo":0,"headline":"이 사람만을 위한 30자 안팎의 감성적인 한 문장","evidence":["답변의 구체적 내용 → 어떤 성향으로 본 이유" 3개],"strengths":[3개],"growth":[2개],"advice":"따뜻한 한두 문장 조언"}}"""},
                              {"role": "user", "content": who() + "\n\n" + transcript}])

                def score(k):
                    try:
                        v = round(max(0, min(100, float(j.get(k, 51)))))
                    except (TypeError, ValueError):
                        v = 51
                    return 51 if v == 50 else v
                s = [score("explore"), score("aesthetic"), score("solo")]
                code = "".join(a[0] if s[i] > 50 else a[1] for i, a in enumerate(AX))
                ss.result = dict(j, code=code, s=s)
                ss.phase = "result"
                st.rerun()
            except Exception as e:
                st.error("분석 오류: " + friendly(e))
                if st.button("다시 분석하기", type="primary"):
                    st.rerun()
    else:
        if not ss.iv or ss.iv[-1]["role"] == "user":  # AI가 다음 질문을 할 차례
            with st.chat_message("assistant", avatar=avatar("assistant")):
                try:
                    msgs = [{"role": "system", "content": iv_system(ss.answers + 1)}] + (
                        ss.iv or [{"role": "user", "content": "인터뷰를 시작해 주세요."}])
                    q = st.write_stream(stream_text(msgs))
                    ss.iv.append({"role": "assistant", "content": q})
                except Exception as e:
                    st.error(friendly(e))
                    if st.button("다시 시도"):
                        st.rerun()
        if ss.iv and ss.iv[-1]["role"] == "assistant":
            if ans := st.chat_input("메시지 보내기… 길게 적을수록 정확해져요"):
                ss.iv.append({"role": "user", "content": ans})
                ss.answers += 1
                st.rerun()
    if st.button("처음으로"):
        ss.phase = "setup"
        st.rerun()

# ---------------------------------------------------------------- 3. 결과
else:
    R = ss.result
    t = TYPES[R["code"]]
    st.markdown(f"<style>:root{{--deep:{t['deep']}}}</style>", unsafe_allow_html=True)
    left, right = st.columns([1, 1.25], gap="large")
    with left:
        tags = " ".join(f"<span>{h}</span>" for h in hashtags(R))
        st.markdown(f'<div class="story" style="background:linear-gradient(170deg,{t["pc"]},#fff6f0 78%)">'
                    f'<div class="top">{(ss.name + "의 ") if ss.name else ""}디자이너 유형은</div>{pol_html(R["code"])}'
                    f'<p class="hl">“{R.get("headline") or t["desc"]}”</p><div class="ht" style="color:{t["deep"]}">{tags}</div></div>',
                    unsafe_allow_html=True)
    with right:
        st.markdown(f'<span class="no">designer no. {R["code"]}</span>', unsafe_allow_html=True)
        st.markdown(f"## {t['name']}")
        st.write(t["desc"])
        st.markdown(axis_html(R, t["deep"]), unsafe_allow_html=True)
        st.download_button("스토리 이미지 저장", story_png(R), f"designer-{R['code']}.png", "image/png", type="primary")
        if st.button("다시 하기"):
            ss.update(phase="setup", iv=[], answers=0, result=None, chat=[])
            st.rerun()

    st.divider()
    c1, c2, c3 = st.columns(3)
    for col, title, key in [(c1, "이렇게 판단했어요", "evidence"), (c2, "강점", "strengths"), (c3, "성장 포인트", "growth")]:
        col.markdown(f"### {title}")
        col.markdown("\n".join(f"- {x}" for x in (R.get(key) or [])))
    c1, c2, c3 = st.columns(3)
    c1.markdown("### 어울리는 분야")
    c1.markdown('<div class="tags">' + "".join(f"<span>#{f.replace(' ', '')}</span>" for f in t["fields"]) + "</div>", unsafe_allow_html=True)
    c2.markdown("### 추천 툴")
    c2.markdown('<div class="tags">' + "".join(f"<span>{x}</span>" for x in t["tools"]) + "</div>", unsafe_allow_html=True)
    m = TYPES[t["mate"]]
    c3.markdown("### 찰떡 파트너")
    c3.markdown(f'<span class="no">designer no. {t["mate"]}</span><br><b class="serif">{m["name"]}</b><br><small>{m["desc"]}</small>', unsafe_allow_html=True)
    if R.get("advice"):
        st.info("**AI의 한마디** — " + R["advice"], icon="💌")
    share = f"나는 어떤 디자이너일까? 📸\ndesigner no. {R['code']} — {t['name']}\n“{R.get('headline') or t['desc']}”\n{' '.join(hashtags(R))}\n찰떡 파트너: {m['name']}"
    with st.expander("공유용 텍스트 (오른쪽 위 아이콘으로 복사)"):
        st.code(share, language=None)

    # 결과 코칭 대화
    st.markdown('<div class="dmh" style="margin-top:18px"><div class="ring"><i>AI</i></div><div><b>디자이너 코치</b>'
                '<small>결과에 대해 무엇이든 물어보세요</small></div></div>', unsafe_allow_html=True)
    for msg in ss.chat:
        with st.chat_message(msg["role"], avatar=avatar(msg["role"])):
            st.markdown(msg["content"])
    chips = ["내 유형에 맞는 포트폴리오 구성은?", "파트너 유형과 협업할 때 꿀팁은?", "성장 포인트 키우는 연습법은?", "다른 유형이 나올 수도 있었던 부분은?"]
    if not ss.chat:
        cols = st.columns(2)
        for i, c in enumerate(chips):
            if cols[i % 2].button(c, key=f"chip{i}", use_container_width=True):
                ss.pending = c
                st.rerun()
    question = st.chat_input("메시지 보내기… 예: 제 유형에 맞는 포트폴리오 구성은?") or ss.pending
    if question:
        ss.pending = None
        ss.chat.append({"role": "user", "content": question})
        with st.chat_message("user", avatar=avatar("user")):
            st.markdown(question)
        system = f"""당신은 다정한 디자이너 커리어 코치예요. 인스타 DM처럼 친근한 존댓말로 답하세요. 사용자는 '나는 어떤 디자이너일까?' 테스트에서 {R['code']}({t['name']}) 유형이 나왔어요.
축 점수: 탐험 {R['s'][0]}, 미학 {R['s'][1]}, 몰입 {R['s'][2]} (50 초과면 앞쪽 성향). 강점: {', '.join(R.get('strengths') or [])}. 성장 포인트: {', '.join(R.get('growth') or [])}.
8가지 유형: {', '.join(f"{c} {x['name']}" for c, x in TYPES.items())}.
{who()}
인터뷰 원문:
{chr(10).join(('Q: ' if q['role'] == 'assistant' else 'A: ') + q['content'] for q in ss.iv)}
규칙: 한국어로, 구체적이고 실천 가능한 조언 위주로, 짧은 문단과 목록으로 읽기 쉽게. 유형은 고정된 꼬리표가 아니라 경향이라는 태도를 유지하세요."""
        with st.chat_message("assistant", avatar=avatar("assistant")):
            try:
                answer = st.write_stream(stream_text([{"role": "system", "content": system}] + ss.chat))
                ss.chat.append({"role": "assistant", "content": answer})
            except Exception as e:
                ss.chat.pop()
                st.error(friendly(e))

st.caption("재미로 보는 유형 테스트예요. 디자이너는 한 가지 유형에 갇히지 않아요.")
