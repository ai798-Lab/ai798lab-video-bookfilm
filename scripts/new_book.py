"""Create a new local project. Do not copy an old book or invoke remote services."""
import argparse
import csv
import shutil
from pathlib import Path

def new_book(p, title, studio=False):
    base=Path(__file__).resolve().parent.parent/'assets/daylight.blend'
    if studio and not base.is_file():
        raise SystemExit("请检查技能目录中是否有 assets/daylight.blend")
    if not title.strip() or any(c in title for c in '/\\\r\n\x00') or title in ('.', '..'):
        raise SystemExit("书名需单行且不能含路径分隔符。")
    try:
        p.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        raise SystemExit("目标已存在，请指定独立的新书目录。")
    for d in ('01_拆书','02_口播/原声','03_分镜','04_三维/场景','04_三维/渲染',
              '05_声音','06_剪辑','07_验收','交付/剪辑素材'):
        (p/d).mkdir(parents=True)
    if studio:
        shutil.copyfile(base,p/'04_三维/场景/日光书桌.blend')
    def table(filename,cols):
        with (p/filename).open('x',encoding='utf-8-sig',newline='') as out:
            csv.writer(out).writerow(cols.split())
    table('01_拆书/论点卡.csv','卡号 书名与版本 原页或章节 发言人和时间 原话或准确转述 讲述者理解 边界或反例 示例性质 外部核对来源和日期 易误读处 必讲或可删 视觉动作')
    table('02_口播/口播表.csv','段号 卡号 口播稿含分句标记 读音与停顿 音色 合成速度 原声文件 实测秒数 核听记录')
    table('03_分镜/视听表.csv','镜号 段号 卡号 入帧含 出帧不含 关键词 目标变化 不变参照物 前中后景 材质与光 机位与运动 焦点起止 动作与接触帧 物件印字 音效 乐句与留白 字幕切点')
    table('05_声音/乐章.csv','乐段 开始秒 结束秒 和声 乐器与音区 主题变化 力度与留白')
    table('05_声音/声响.csv','全片秒 镜号 镜内秒 动作 材料与层次 时长秒 混响前最响100毫秒dBFS 声像左负右正')
    (p/'01_拆书'/f'{title}_时长评估.md').write_text(f"""# 《{title}》的主线与时长

## 读者问题和原书定位

读者在哪里卡住？书中哪一处能解释？哪些是作者的判断，哪些属于讲述者？

## 目标片长与取舍

默认单集约 10 分钟。开场 40 秒，点题 40 秒，核心观点 390 秒，反例和边界 80 秒，收束 50 秒。按需求和实际录音重排。

## 挑出必讲卡

| 卡号 | 讲清什么 | 必讲或可删 | 预计分钟 | 保留理由 |
| --- | --- | --- | --- | --- |

## 单集或分集

估算合计及依据、备选剪法、每集独立问题和对应卡号。记录用户已经指定的范围。

## 迁移题

换一个没讲过的情境检验是否理解，注明答案依据的旁白与镜头。
""",encoding='utf-8')
    print(p.resolve())

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',type=Path)
    parser.add_argument('title')
    parser.add_argument('--studio',action='store_true',help='复制空白书桌 Blender 场景到新书项目')
    args=parser.parse_args()
    new_book(args.project,args.title,args.studio)
