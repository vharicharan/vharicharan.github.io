import sys;sys.argv=sys.argv[:1];exec(open('work/poster/proofs.py').read().split("\ngrid();")[0])
im=Image.new('L',(2000,2100),255)
for i,t in enumerate(['தகஅழுன் எணளவல','மரநறபட ஞஙஜஸஷ','இஉஊஆஐஒஓ ஶஹஸ்ரீ','துலுனுகுளு கூடிடீடு','ணாறானாலைனை மூபூ']):
    me.text(im,20,300+i*410,t,250)
im.save(P+'f_large.png')
