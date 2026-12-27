"""Render a deterministic replay with the same movement code as the game."""
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
RUN = """
const game = require('./maze.js')(1);
const frames = [];
for (let step=0; step<800; step++) {
  frames.push([game.pos, [...game.keys]]);
  if (game.won) break;
  game.move(game.path()[0] - game.pos);
}
if (!game.won) throw Error('Solver failed');
console.log(JSON.stringify([[...game.open],game.exit,frames]));
"""

def render():
    cells, gate, states = json.loads(subprocess.check_output(['node','-e',RUN], cwd=ROOT))
    base = Image.new('RGB', (420,420), '#100f1b')
    def box(cell, pad=0):
        x, y = cell % 21 * 20, cell // 21 * 20
        return x+pad,y+pad,x+19-pad,y+19-pad
    for cell in cells:
        ImageDraw.Draw(base).rectangle(box(cell), '#302c46')
    frames = []
    for pos, keys in states:
        image = base.copy()
        draw = ImageDraw.Draw(image)
        draw.rectangle(box(gate,2), '#60fdd4' if not keys else '#277872')
        for key in keys:
            x,y,_,_ = box(key)
            draw.polygon([(x+10,y+1),(x+18,y+10),(x+10,y+18),(x+2,y+10)], '#ffac43')
        draw.ellipse(box(pos,2), '#fffbee')
        draw.ellipse(box(pos,7), '#302c46')
        frames.append(image)
        ImageDraw.Draw(base).ellipse(box(pos,7), '#ad98ee')
    frames[0].save(ROOT/'route.gif', save_all=True, append_images=frames[1:],
                   duration=[65]*(len(frames)-1)+[1600], loop=0)
    print(len(frames)-1, 'steps')

if __name__ == '__main__':
    render()
