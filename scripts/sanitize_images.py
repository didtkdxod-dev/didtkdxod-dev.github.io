"""공개용 이미지 정리: 고객사 표기 모자이크 + EXIF(GPS 등) 제거 + 웹용 축소.

사용법:  python scripts/sanitize_images.py     (Pillow 필요: pip install --user Pillow)

- 처리 전 원본은 _original/img/ 에 보관한다 (git 제외). 항상 원본에서 다시 만들므로 여러 번 실행해도 된다.
- 새 이미지를 assets/img/ 에 추가한 뒤 이 스크립트를 한 번 돌린다. EXIF 는 전부 제거된다.
- 고객사 로고/문구가 보이는 사진은 아래 MASKS 에 영역을 등록한다. 좌표는 원본 픽셀 기준 (x0, y0, x1, y1).
"""
import shutil
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"
BAK = ROOT / "_original" / "img"
MAX_W = 2000

S = 2.02  # thermal-monitoring/01.jpg 는 4032px 원본이라 표시 좌표 x 2.02
MASKS = {
    # 고객사 표기: 전시 배너 문구, 모니터 하단 로고
    # (마지막 두 개는 좌우 인물 얼굴. 가운데 인물은 본인이라 그대로 둔다)
    "datalogger-24bit/01.jpg": [(462, 160, 582, 202), (494, 500, 566, 530),
                                (685, 138, 762, 216), (945, 148, 1024, 226)],
    # 장치 상단 라벨 스티커
    "datalogger-24bit/03.png": [(474, 198, 572, 252)],
    # 3D 렌더 위 고객사 문구
    "thermal-monitoring/01.jpg": [tuple(int(v * S) for v in (332, 600, 455, 695))],
}


def mosaic(im, box):
    x0, y0, x1, y1 = box
    reg = im.crop(box)
    cell = max(6, (y1 - y0) // 5)
    small = reg.resize((max(1, reg.width // cell), max(1, reg.height // cell)), Image.BILINEAR)
    im.paste(small.resize(reg.size, Image.NEAREST), (x0, y0))


for dst in sorted(p for p in IMG.rglob("*") if p.is_file()):
    rel = dst.relative_to(IMG).as_posix()
    bak = BAK / rel
    bak.parent.mkdir(parents=True, exist_ok=True)
    if not bak.exists():
        shutil.copy2(dst, bak)
    im = ImageOps.exif_transpose(Image.open(bak)).convert("RGB")   # 회전 반영 후 EXIF 버림
    for box in MASKS.get(rel, []):
        mosaic(im, box)
    if im.width > MAX_W:
        im = im.resize((MAX_W, round(im.height * MAX_W / im.width)), Image.LANCZOS)
    if dst.suffix.lower() in (".jpg", ".jpeg"):
        im.save(dst, quality=88)
    else:
        im.save(dst, optimize=True)
    print("ok", rel, "mask" if rel in MASKS else "")
