from pathlib import Path
from io import BytesIO
import fitz
from PIL import Image

root = Path(__file__).resolve().parent.parent
svg = (root / 'app/soil-voice-logo.svg').read_text(encoding='utf-8')
svg = svg.replace('viewBox="0 0 2120 560" width="2120" height="560"',
                  'viewBox="-25 -80 760 760" width="760" height="760"')
svg = svg[:svg.index('  <g transform="translate(102 0)">')] + '</svg>'
document = fitz.open(stream=svg.encode('utf-8'), filetype='svg')
png = document[0].get_pixmap(matrix=fitz.Matrix(1, 1), alpha=True).tobytes('png')
image = Image.open(BytesIO(png)).convert('RGBA')
image.save(root / 'app/soil-voice.ico', sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
