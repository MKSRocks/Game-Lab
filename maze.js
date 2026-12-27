function maze(seed){
  const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  const open=new Set([22]),stack=[22],dirs=[-1,1,-21,21];
  // Carve a spanning tree over odd coordinates inside a solid border.
  while(stack.length){
    const i=stack[stack.length-1];
    const options=dirs.filter(d=>{
      const j=i+2*d;
      return j>=22&&j<=418&&Math.abs(j%21-i%21)<=2&&!open.has(j);
    });
    if(!options.length){stack.pop();continue}
    const d=options[Math.floor(rand()*options.length)];
    open.add(i+d);open.add(i+2*d);stack.push(i+2*d);
  }
  const cells=[...open];
  return {open,keys:new Set([cells[49],cells[99],cells[149]]),exit:cells[198],pos:22,steps:0,won:false,
    move(d){
      if(this.won||!dirs.includes(d)||!open.has(this.pos+d))return;
      this.pos+=d;this.steps++;this.keys.delete(this.pos);
      this.won=!this.keys.size&&this.pos===this.exit;
    },
    path(){
      const queue=[this.pos],parent=new Map([[this.pos,null]]);
      for(let j of queue){
        if(this.keys.size?this.keys.has(j):j===this.exit){
          const route=[];
          while(j!==this.pos){route.push(j);j=parent.get(j)}
          return route.reverse();
        }
        for(const d of dirs)if(open.has(j+d)&&!parent.has(j+d)){
          parent.set(j+d,j);queue.push(j+d);
        }
      }
      throw Error('Unreachable target');
    }
  };
}
if(typeof module!=='undefined')module.exports=maze;
