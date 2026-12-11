const fs=require('fs');
let g=fs.readFileSync('inputs/day09/puzzle_input.txt','utf8').trim().split('\n');
// seed via simple Python-provided partial file
let p=fs.readFileSync('days/day09/solution-FH-MAI_Code_2_Flash_low/partial.txt','utf8').trim().split('\n');
const H=g.length,W=g[0].length,sh=['|','-','F','7','L','J'],base=[2,3,5,7,11,13];
let ds=[[-1,0],[1,0],[0,-1],[0,1]],DIR=[[[0,1],[1,0],[1,0],[0,1]],[[0,1],[1,0],[1,0],[0,1]]];
