"""Hand-judged node structure. Token: refs to draft nodes joined by '+', or @x,y (source px), then type
'!' pins the node at the blurred 50% contour (thin joints);
c corner, h/v smooth with horizontal/vertical tangent, s smooth free; '-' = straight line to next node."""
HI={
'i-tamil':{2:"0c 1h 3v 4+5c- 6c @134.7,83.3v 7h 8s 10h 12s @80.8,55.2h 14c 15v 17h 18h @39.2,154.2h 22v",
  9:"2h 4s 6h 0s",15:"3h 5v 0h 2v",16:"3c 4h 6h 7v 8c 1c-",22:"1c 4c- 5c 0c-",23:"3c 4v 6c- 0c"},
'ta_usign-tamil':{6:"0c 1v 2c- 3c 4+5+6c- 7c 8h 10c 13v 14+15+16c 17c 18+19+20c 22+23c 24+25c @238.3,150.8c 29h",
  14:"0c- 1c- 2c- 3c-",20:"3h 4s 6+7c- 0c 1v",21:"0+1+2c 3v 4h",24:"2c- 3c- 5c 0c-"},
'ca-tamil':{5:"0c 1c 2+3c- 4c 5h 6+7+8c 9+10c- 11+12c 14c 15v 18h 19v",11:"0c- 1c 3c- 4c",19:"0+1c 3s 4v 5h"},
'ta_pulli-tamil':{4:"0c- 1c 5s 6v 7h 8c 9s 10h 12v 13c- 14c 15+16+17c- 18c 19c- 20+21+22c 23h 24v 26s",
  12:"0+1c- 2c- 3c- 4c-",17:"0+4c 1v 2h 3s",0:"0+1+2c- 3+4c- 5+6+7c-"},
'ta_isign-tamil':{3:"0+1c- 2+3+4c 5v 6h 7c 8s 9h 10v 11c- 12c- 13c 14h 15v- 17+18c- 19c- 21v 22h 24v 26+27+28c- 29c 30c- 31c 32h 34v 36s",
  13:"0c- 1+2c- 3c- 4c-",18:"1+2c 3v 4h 0s"},
'ya-tamil':{8:"34+0+1c- 2c- 4c 5c 6v 8+9c- 10+11+12c 13v 14h 15s 16v 17+18+19c 20+21+22c 23c- 24c 25+26+27c 28+29+30c 31+32+33c"},
'ma_pulli-tamil':{7:"0+1c 3v 4+5+6c 8+9+10c 11+12c- 13c 14v 15c 16h 17v 20h 21h",10:"0c 2c 4v 6h",1:"0+1+2c- 3+4c- 6+7+8c-"},
}
LO={
'ya-tamil.alt':{21:"0+37c- 1c 3v 4+5c- 6+7+8c 9+10+11c 12c 13+14+15c 17+18c 19v 20c- 21c 22+23+24c- 25+26+27c 28+29c- 32+33c- 34+35+36c-"},
'aasign-tamil':{15:"0+1+2c 3s 4h 6v 7+8+9c 11+12+13c 14+15+16c 17+18+19c- 20+21+22c 23c 24+25c"},
'ra_usign-tamil':{18:"0+1+2c- 3+4c 5v 8h 10v 11+12+13c 14+15+16c- 17+18c- 19c- 20+21c- 22+23c 24v 26s 28h 31v",
  30:"1h 3c 4c- 6c 7v 10h 12v 13+14c- 15c 16+17v 18h 20s 0v"},
'ka_pulli-tamil':{12:"0c 1h 2v 4c 5v 6+7+8c 9+10+11c 12+13+14c 16c- 17c- 18c 19v 20h",27:"0+7c- 1+2c- 3+4c- 5+6c-",
  39:"0c- 1c 2c- 3v 4h",38:"5+6+0c 1v 2+3+4c-",8:"0h 2v 3h 4v",10:"2h 4v @133,27.1h @137.2,23.9v"},
'ka-tamil':{20:"1c- 2+3c 4+5+6c- 7+8c- 9c- 10c- 11c 12v 13h 14c 15h 16v",28:"0+1c- 2+3c- 4+5c- 6+7c-",34:"0c 1c 2v 3h 4v",35:"5+6c 1v 3+4c-"},
'a-tamil':{17:"0+25+26c- 1+2+3c- @296.1,48.4h! 7h 10v 12c 13h 14s @296.1,44.7h! 18+19c- 20+21c 22v",25:"0c 1+2+3c 4+5c-",
  31:"0+1v 2h 3+4v 6h",40:"0+1+2c 3c 4h 5+6v 8h"},
'llla_usign-tamil':{22:"0+1c- @315.1,52.7h! 5+6c- 7+8+9c 10v 11c- 12c 13v 14c 15h 16v 18h 20+21v 23h 24v 26s 27h 28v",
  42:"0+1v 2h 4+5c- 6c- 7+8+9c- 10c 11+12+13c @314.9,55.4h! 16v 17s 18h",24:"0+1c 3+4c 6v"},
'ta-tamil':{13:"0c 1+2+3c 4s 6v 7h 8c 9s 10h 12v 13c 14+15+16c 18+19+20c 22+23c- 24c- 25+26c 27h 29v 30s",
  26:"0c- 1+2c 4v 5c-",33:"0c 1v 3h 4v"},
'nnna_pulli-tamil':{14:"0+1+2c 4h 5v 7h 8c 9+10+11c 13+14+15c 17c 19v 22c- 23c 24c- 26+27c 28v 31h",23:"0v 1h 2+3c 4h 5c",
  32:"0+6h 1v 3h 5v",41:"7h 2v 3+4h 5+6v",7:"0h 1v 3h 5v",9:"0+1v 2h 3+4v 5h"},
'question':{6:"0+1c 2s 3v 4s 5h 7+8c- 9c 10s 11h @481.9,19.3v 14s 17v 19c-",43:"0c- 1c- 3c- 4+5c-",44:"@470.1,69.1c- @469,67.9c- @467.9,69.1c- @469,70.3c-"},
}
# joint (consensus) fits: other occurrences of the same letter: (contour ids, dx, dy)
INST={'ka-tamil':[((20,28,34,35),0,0),((19,29,36,37),59.0,0.3)],
      'aasign-tamil':[((15,),0,0),((16,),135.6,-0.3),((11,),334.4,-0.3)]}
