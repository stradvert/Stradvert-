q(){ node drive.js $1 r $2 $3 >> r_n.log 2>&1; }
: > r_n.log
(q n1 0 650; q n2 0 330; echo d1>>r_n.log)& (q n1 650 1261; q n2 330 660; echo d2>>r_n.log)& (q n3 0 560; q n2 660 1010; echo d3>>r_n.log)& (q n3 560 1110; q n2 1010 1447; echo d4>>r_n.log)& wait; echo ALL>>r_n.log
