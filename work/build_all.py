from pathlib import Path
import base64, html, json, re, xml.etree.ElementTree as ET

PROJ = Path(__file__).resolve().parent.parent
WORK = PROJ / 'work'
SRC_ASSETS = WORK / 'src_assets'
PUB_ASSETS = PROJ / 'assets'

MIME_MAP = {
    '.svg': 'image/svg+xml',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.png': 'image/png',
    '.webp': 'image/webp',
    '.gif': 'image/gif',
}

ASSET_MAP = {
    'ZHAO': SRC_ASSETS / 'zhao-shuang.svg',
    'TERRA': SRC_ASSETS / 'slope-packing.svg',
    'Q04': PROJ / 'Q04.jpg',
    'PEL1': SRC_ASSETS / '01_2024-10_gpt-4o.svg',
    'PEL2': SRC_ASSETS / '02_2025-08_gpt-5.png',
    'PEL3': SRC_ASSETS / '03_2026-04_gpt-5.5.png',
    'PEL4': SRC_ASSETS / '04_2026-12_gpt-6.3-astra.webp',
    'REAL3CAM': PUB_ASSETS / 'real_3cam.gif',
    'BLENDER3CAM': PUB_ASSETS / 'blender_3cam.gif',
}

MEDIA_TEXT_NOTES = {
    'pair': (
        '【媒体内容文本化注释｜并排矢量示意图：七图形不重叠放置的两种解法】\n'
        '- 左图（我的解法，赵爽弦图构造）：在 9×9 正方形外框内，边长为 5 的大正方形（A）倾斜放置于偏左下区域，四个顶点分别落在 (3,0)、(7,3)、(4,7)、(0,4)；两个直角边为 3 和 4 的直角三角形（F、G）分别嵌在左下角与左侧空隙中；边长为 2 的小正方形（B）、5×2 长方形（C）、直角梯形（D）及半径为 2 的圆（E）顺着右边界与上边界排布，七个图形互不重叠。\n'
        '- 右图（GPT 5.6 Terra 的解法）：在同样的 9×9 外框内，边长为 5 的大正方形（A）直接平贴左下角（占据 [0,5]×[0,5]）；原本平放的 5×2 长方形（C）改为倾斜放置，顶点落在 (5.8,4.4)、(7,6)、(3,9)、(1.8,7.4)；两个 3-4-5 直角三角形（F、G）嵌于左上角与大正方形上方空隙，其余三个图形（B、D、E）紧贴右侧排布，七个图形同样互不重叠。'
    ),
    'q04': (
        '【媒体内容文本化注释｜原图：HSR-MMAK-Bench V2 第四题角色剪影图（2560×1440 宽幅宣传画）】\n'
        '- 画面以深红与品红色强背光为主色调，中央由黑色几何悬空阶梯交错成对称的“X / ∞”形结构，背后浮现发光的环形光晕；底部中央印有英文标语「DESTRUCTION OR REBIRTH?」及大号字样「FIGHT FOR TOMORROW」。\n'
        '- 沿阶梯左右两侧及中央上空分布着十余位《崩坏：星穹铁道》角色的纯黑色剪影（上方左右阶梯各 3 人、中央上空悬浮 2 人、下方左侧阶梯 4 人及身旁小体型随行物、下方右侧阶梯 3 人）。所有角色均无五官、肤色或服饰色彩，只能依靠轮廓、发型、姿态以及持伞、长枪、巨镰、长剑、枪械、羽翼光环、猫耳与尾巴等剪影特征逐一辨认并定位头部。'
    ),
    'quad': (
        '【媒体内容文本化注释｜四宫格对比图：四代 GPT 纯代码 SVG「鹈鹕骑自行车」演化】\n'
        '- 同一提示词（“Generate an SVG of a pelican riding a bicycle”）下四代 GPT 的纯代码 SVG 演化，引自 [Simon Willison](https://simonwillison.net/tags/pelican-riding-a-bicycle/)：\n'
        '- 1. 2024.10 · GPT-4o：极简火柴人式几何图，仅用两个黑色圆圈和数条折线表示自行车，上方叠着由椭圆躯干、圆头和黄色尖嘴拼出的抽象小鸟。\n'
        '- 2. 2025.08 · GPT-5：白底矢量图，自行车已具备青绿色三角车架、双轮辐条、黑色车把与脚踏，鹈鹕有了橙色长喙喉囊与双腿，但身体轮廓仍呈生硬的椭圆几何拼贴感。\n'
        '- 3. 2026.04 · GPT-5.5 (xhigh)：带有蓝天、白云与绿草地背景，蓝色自行车比例协调，白色鹈鹕姿态连贯、翅膀扶把、双脚踩踏，并配以速度线，已具备完整扁平卡通造型。\n'
        '- 4. 2026.12 · GPT-6.3 Astra (max)：海天与烈日的圆形背景构图，粗描边矢量插画风格；鹈鹕围着随风飘动的红围巾、表情生动、翅膀握把、双脚分踩踏板，红色自行车具链条、车铃、车座、阴影与速度线细节，已达到商业矢量插画水准。'
    ),
    'gif-pair': (
        '【媒体内容文本化注释｜并排同步循环动图：最后一遍三摄像头实拍 vs Blender 与剪映成片】\n'
        '- 两段动图已对齐相位与周期（均为 4.0 秒 / 48 帧，同时从 K60 后摄正中起算），均采用“上二竖（左为 K60 前摄、右为 K60 后摄）、下一横（笔记本内置摄像头）”的三格布局：\n'
        '- 左图（最后一遍实拍）：竖立的手机居中，人手持蓝色唇膏绕手机俯视顺时针旋转一周。右上「K60 · 后摄」（非镜像）中唇膏自左向右穿过画面；左上「K60 · 前摄」（镜像）中唇膏自右向左穿过画面；下方「笔记本 · 内置摄像头」画面中（人脸与背景已做重度模糊，前景逐帧保留手、蓝色唇膏与手机），唇膏从手机右侧绕经手机背后移至左侧，随后贴近镜头放大并自左向右扫回右侧。\n'
        '- 右图（Blender 与剪映成片）：深灰场景内以蓝色圆柱代表唇膏、竖直灰白薄板代表手机。上方「K60 后摄」与「K60 前摄（镜像）」两路视图中，蓝色圆柱的出现时机与左右运动方向均与实拍完全同步（后摄左→右，前摄右→左）；下方「笔记本」视图中蓝色圆柱的左右位置同步，但“贴近镜头变大”与“绕至手机背后被遮挡”的前后深度顺序与实拍相反。\n'
        '- 注：笔记本前摄也有镜像，但当时未提及并且修正。'
    ),
}


def inline_md(x: str) -> str:
    x = re.sub(r'<a href="([^"]+)">([^<]+)</a>', r'[\2](\1)', x)
    return html.unescape(x.replace('<strong>', '**').replace('</strong>', '**'))


def pack_html(template_html: str, expected_sections: int = 5) -> str:
    s = template_html
    for key, p in ASSET_MAP.items():
        mime = MIME_MAP[p.suffix.lower()]
        b64 = base64.b64encode(p.read_bytes()).decode('ascii')
        s = s.replace('@' + key + '@', f'data:{mime};base64,{b64}')
    for key in ASSET_MAP:
        assert '@' + key + '@' not in s, f'Unreplaced placeholder: {key}'
    assert s.count('<section') == expected_sections
    assert s.count('src="data:image/') == 9
    return s


def export_markdown(packed_html: str, pure_text: bool = False) -> str:
    body = packed_html.split('<section id="arrival">')[1].split('</section></main>')[0]
    out = ['# 2026是神存在的时间', 'XCreeperPa　·　2026年12月　·　2026关于LLM及其产品的年终思考']
    skip_next_fignote = False

    for m in re.finditer(r'<(h2|p|blockquote|div|figure)\b([^>]*)>(.*?)</\1>', body, re.S):
        tag, attrs, x = m.groups()
        if tag == 'h2':
            out.append('## ' + x.replace('<span>', '').replace('</span>', ' '))
        elif tag == 'p':
            if 'class="fig-note"' in attrs:
                if pure_text and skip_next_fignote:
                    skip_next_fignote = False
                    continue
                out.append('*' + inline_md(x) + '*')
            else:
                out.append(inline_md(x))
        elif tag == 'blockquote':
            out.append('> ' + x.replace('</p><p>', '  \n> ').replace('<p>', '').replace('</p>', ''))
        elif tag == 'div':
            if 'gif-pair' in attrs:
                if pure_text:
                    out.append(MEDIA_TEXT_NOTES['gif-pair'])
                    skip_next_fignote = True
                else:
                    out.append(
                        '<table>\n'
                        '<tr><td width="50%"><img src="assets/real_3cam.gif" alt="最后一遍三摄像头实拍动图" width="100%"></td>'
                        '<td width="50%"><img src="assets/blender_3cam.gif" alt="Blender 与剪映三摄像头成片动图" width="100%"></td></tr>\n'
                        '<tr><td align="center">最后一遍实拍</td>'
                        '<td align="center">Blender 与剪映成片</td></tr>\n'
                        '</table>'
                    )
            elif 'class="quad"' in attrs:
                if pure_text:
                    out.append(MEDIA_TEXT_NOTES['quad'])
                    skip_next_fignote = True
                else:
                    out.append('![四代 GPT 鹈鹕骑自行车 SVG 演化](assets/pelican-evolution.png)')
            elif 'class="pair"' in attrs:
                if pure_text:
                    out.append(MEDIA_TEXT_NOTES['pair'])
                else:
                    svgs = []
                    for i, data in enumerate(re.findall(r'src="data:image/svg\+xml;base64,([^"]+)"', x)):
                        svg = base64.b64decode(data).decode('utf-8-sig').strip()
                        svg = svg.replace('"title"', f'"title{i}"').replace('width="564" height="564"', 'width="100%" height="auto"')
                        ET.fromstring(svg)
                        svgs.append(svg)
                    out.append(
                        '<table>\n<tr><td width="50%">\n' + svgs[0] +
                        '\n</td><td width="50%">\n' + svgs[1] +
                        '\n</td></tr>\n<tr><td align="center">我的解法</td><td align="center">GPT 5.6 Terra 的解法</td></tr>\n</table>'
                    )
        elif tag == 'figure':
            if 'Q04' in x or '角色剪影原图' in x:
                if pure_text:
                    out.append(MEDIA_TEXT_NOTES['q04'])
                else:
                    out.append('![HSR-MMAK-Bench V2 第四题，角色剪影原图](Q04.jpg)')

    return '\n\n'.join(out) + '\n'


def build_annotated_md(base_md: str, notes: list[dict]) -> str:
    s = base_md
    for n in notes:
        anchor = n.get('md_anchor', n['anchor'])
        cnt = s.count(anchor)
        assert cnt >= 1, f"MD anchor not found for #{n['id']}: {anchor}"
        s = s.replace(anchor, f"{anchor}[^{n['id']}]", 1)

    footer = ['\n---\n\n## 注释\n']
    for n in notes:
        footer.append(f"[^{n['id']}]: **[{n['category']}｜{n['term']}]** {n['note']}")
    return s + '\n' + '\n\n'.join(footer) + '\n'


def build_annotated_html(template_html: str, notes: list[dict]) -> str:
    s = template_html.replace(
        '<title>2026是神存在的时间｜XCreeperPa</title>',
        '<title>2026是神存在的时间（注释版）｜XCreeperPa</title>',
        1,
    )

    extra_css = """
.anno-bar{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;margin:14px 0 0;padding:10px 14px;background:#f2f0e8;border:1px solid #d5ddd8;border-radius:6px;font:13.5px/1.6 system-ui,"Microsoft YaHei",sans-serif;color:#425655}
.anno-bar button{width:auto;padding:5px 12px;border-radius:4px;background:#174e50;color:#fff;font-size:13px;cursor:pointer;transition:opacity .15s}
.anno-bar button:hover{opacity:.88}
.fn-ref{display:inline;width:auto;padding:0 3px;margin:0 1px;vertical-align:super;font:600 12px/1 system-ui,"Microsoft YaHei",sans-serif;color:#a34e28;cursor:pointer;border-radius:3px}
.fn-ref:hover,.fn-ref[aria-expanded="true"]{background:#a34e28;color:#fff}
.fn-box{margin:.55em 0 1.2em;padding:10px 14px;background:#f4f2ea;border-left:3px solid #a34e28;border-radius:0 5px 5px 0;font:14.5px/1.75 system-ui,"Microsoft YaHei",sans-serif;color:#2f3b39}
.fn-box[hidden]{display:none}
.fn-head{display:flex;align-items:center;gap:8px;margin-bottom:4px;flex-wrap:wrap}
.fn-num{font-weight:700;color:#a34e28}
.fn-tag{font-size:11.5px;padding:1px 7px;border-radius:999px;background:#e4ecea;color:#174e50;font-weight:600}
.fn-tag.cat-subtext{background:#f3e4db;color:#8e3f1f}
.fn-tag.cat-tech{background:#e4eaf2;color:#26466d}
.fn-term{font-weight:700;color:#174e50}
.fn-index{border-top:1px solid #c3cdc8;margin-top:3em;padding-top:1.2em}
.fn-index h2{margin-top:.6em}
.fn-index ol{padding-left:1.5em;font:15px/1.8 system-ui,"Microsoft YaHei",sans-serif;color:#384644}
.fn-index li{margin:.65em 0}
.fn-index .fn-back{margin-left:6px;font-size:12.5px;text-decoration:none}
@media print{.anno-bar,.fn-box,.fn-back{display:none!important}.fn-index{display:block}}
"""
    s = s.replace('</style>', extra_css + '</style>', 1)

    # Add toggle bar right after </nav>
    bar = (
        f'<div class="anno-bar">'
        f'<span><strong>注释版</strong> · 共 {len(notes)} 条梗、技术背景与言外之意注释。点击正文中的 <code>[编号]</code> 可就地展开，文末附完整索引。</span>'
        f'<button type="button" id="toggle-all-fn" aria-pressed="false">展开全部注释</button>'
        f'</div>'
    )
    s = s.replace('</nav></header>', '</nav>' + bar + '</header>', 1)

    cat_class = {'梗与典故': 'cat-meme', '技术背景': 'cat-tech', '言外之意': 'cat-subtext'}

    def note_to_html(text: str) -> str:
        esc = html.escape(text)
        return re.sub(r'\[([^\]]+)\]\((https://[^)]+)\)', r'<a href="\2">\1</a>', esc)

    def make_card(n: dict) -> str:
        cc = cat_class.get(n['category'], '')
        return (
            f'<div class="fn-box" id="fn-inline-{n["id"]}" hidden>'
            f'<div class="fn-head"><span class="fn-num">[{n["id"]}]</span>'
            f'<span class="fn-tag {cc}">{html.escape(n["category"])}</span>'
            f'<span class="fn-term">{html.escape(n["term"])}</span></div>'
            f'<div>{note_to_html(n["note"])}</div></div>'
        )

    # Insert inline triggers and inline cards right after the enclosing block element (</h1>, </p>, </blockquote>)
    for n in notes:
        nid = n['id']
        anchor = n['anchor']
        btn = f'<button type="button" class="fn-ref" id="fnref-{nid}" data-fn="{nid}" aria-expanded="false" aria-controls="fn-inline-{nid}" title="查看注释 {nid}">[{nid}]</button>'
        if anchor.startswith('<h1>') and anchor.endswith('</h1>'):
            inner = anchor[4:-5]
            target = anchor
            repl = f'<h1>{inner}{btn}</h1>{make_card(n)}'
            assert s.count(target) == 1, f'H1 anchor mismatch for #{nid}'
            s = s.replace(target, repl, 1)
        else:
            pos = s.find(anchor)
            assert pos != -1, f'HTML anchor not found for #{nid}: {anchor}'
            end_anchor = pos + len(anchor)
            # Insert button immediately after anchor
            s = s[:end_anchor] + btn + s[end_anchor:]
            # Find closing tag of the enclosing p / blockquote after inserted button
            after = end_anchor + len(btn)
            m_close = re.search(r'</(p|blockquote)>', s[after:])
            assert m_close, f'No closing block tag after anchor #{nid}'
            insert_card_at = after + m_close.end()
            # If closing tag is inside blockquote's inner <p>, move past </blockquote>
            if m_close.group(1) == 'p' and s[insert_card_at:insert_card_at + 13] == '</blockquote>':
                insert_card_at += 13
            s = s[:insert_card_at] + make_card(n) + s[insert_card_at:]

    # Append full footnote index section before </main>
    items_html = []
    for n in notes:
        cc = cat_class.get(n['category'], '')
        items_html.append(
            f'<li id="fn-{n["id"]}"><span class="fn-tag {cc}">{html.escape(n["category"])}</span> '
            f'<strong>{html.escape(n["term"])}</strong>：{note_to_html(n["note"])}'
            f'<a class="fn-back" href="#fnref-{n["id"]}" aria-label="返回正文">↩</a></li>'
        )
    index_section = (
        '<section id="notes" class="fn-index"><h2><span>注.</span>全部注释索引</h2>'
        '<ol>' + ''.join(items_html) + '</ol></section>'
    )
    s = s.replace('</main>', index_section + '</main>', 1)

    # Add nav link for notes index
    s = s.replace(
        '<a href="#time">4. 神的一分钟与神的一亿年</a></nav>',
        '<a href="#time">4. 神的一分钟与神的一亿年</a><a href="#notes">注. 全部注释</a></nav>',
        1,
    )

    # Interactive JS for inline cards + expand/collapse all
    extra_js = """
const refs=document.querySelectorAll('.fn-ref'),boxes=document.querySelectorAll('.fn-box'),toggleAll=document.getElementById('toggle-all-fn');
function syncToggleBtn(){const anyClosed=Array.from(boxes).some(b=>b.hidden);toggleAll.textContent=anyClosed?'展开全部注释':'收起全部注释';toggleAll.setAttribute('aria-pressed',String(!anyClosed));}
refs.forEach(r=>r.onclick=()=>{const target=document.getElementById('fn-inline-'+r.dataset.fn);const open=target.hidden;target.hidden=!open;r.setAttribute('aria-expanded',String(open));syncToggleBtn();});
toggleAll.onclick=()=>{const open=Array.from(boxes).some(b=>b.hidden);boxes.forEach(b=>b.hidden=!open);refs.forEach(r=>r.setAttribute('aria-expanded',String(open)));syncToggleBtn();};
"""
    s = s.replace('</script></body>', extra_js + '</script></body>', 1)
    return s


def main():
    template_html = (WORK / 'chapters.html').read_text('utf-8-sig')
    notes = json.loads((WORK / 'annotations.json').read_text('utf-8'))

    # 1. Complete HTML
    full_html = pack_html(template_html)
    out_full_html = PROJ / '2026是神存在的时间（完整版）.html'
    out_full_html.write_text(full_html, encoding='utf-8')

    # GitHub Pages clean entrypoints (index.html = complete edition, annotated.html = annotated edition)
    pages_full = full_html.replace(
        '<a href="#time">4. 神的一分钟与神的一亿年</a></nav>',
        '<a href="#time">4. 神的一分钟与神的一亿年</a><a href="annotated.html">注. 切换注释版</a></nav>',
        1,
    )
    out_index = PROJ / 'index.html'
    out_index.write_text(pages_full, encoding='utf-8')

    # 2. Complete Markdown
    full_md = export_markdown(full_html, pure_text=False)
    assert full_md.count('<svg ') == 2 and full_md.count('## ') == 5 and 'base64' not in full_md
    assert full_md.count('](https://') == full_html.split('<section id="arrival">')[1].count('<a href="https://')
    out_full_md = PROJ / '2026是神存在的时间（完整版）.md'
    out_full_md.write_text(full_md, encoding='utf-8')

    # 3. Pure-text Markdown
    pure_md = export_markdown(full_html, pure_text=True)
    assert not re.search(r'<[a-zA-Z/]', pure_md), 'HTML tag leaked into pure-text MD'
    assert '![' not in pure_md and 'base64' not in pure_md
    assert pure_md.count('## ') == 5 and pure_md.count('](https://') == 15
    out_pure_md = PROJ / '2026是神存在的时间（纯文本版）.md'
    out_pure_md.write_text(pure_md, encoding='utf-8')

    # 4. Annotated HTML (inject annotations onto clean template BEFORE base64 packing!)
    anno_html = pack_html(build_annotated_html(template_html, notes), expected_sections=6)
    out_anno_html = PROJ / '2026是神存在的时间（注释版）.html'
    out_anno_html.write_text(anno_html, encoding='utf-8')

    pages_anno = anno_html.replace(
        '<a href="#notes">注. 全部注释</a></nav>',
        '<a href="#notes">注. 全部注释</a><a href="./">返回正文版</a></nav>',
        1,
    )
    out_pages_anno = PROJ / 'annotated.html'
    out_pages_anno.write_text(pages_anno, encoding='utf-8')

    # 5. Annotated Markdown (with media) & Pure-text Annotated Markdown
    anno_md = build_annotated_md(full_md, notes)
    out_anno_md = PROJ / '2026是神存在的时间（注释版）.md'
    out_anno_md.write_text(anno_md, encoding='utf-8')

    anno_pure_md = build_annotated_md(pure_md, notes)
    assert not re.search(r'<[a-zA-Z/]', anno_pure_md)
    out_anno_pure_md = PROJ / '2026是神存在的时间（纯文本注释版）.md'
    out_anno_pure_md.write_text(anno_pure_md, encoding='utf-8')

    print('Built ALL synchronized versions from single source work/chapters.html + work/annotations.json:')
    for p in [out_full_html, out_index, out_full_md, out_pure_md, out_anno_html, out_pages_anno, out_anno_md, out_anno_pure_md]:
        print(f'  {p.name:<38} {p.stat().st_size:>10} B')


if __name__ == '__main__':
    main()
