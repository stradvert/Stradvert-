import os,time,json; D='./'; exec(open(D+'bot.py').read())
U=json.load(open(D+'uniq.json')); CJ=json.load(open(D+'corn.json')) if os.path.exists(D+'corn.json') else {}; done=set()
def go(n,v,d,on,full):
    view(v); pose(dict(d,on=on)); CJ[n]=corners(); json.dump(CJ,open(D+'corn.json','w'))
    if os.path.exists(D+f'R/{n}.jpg'): return
    if full: r.use_border=False
    else: border(v)
    r.filepath=D+f'R/tmp.jpg'; t=time.time(); bpy.ops.render.render(write_still=True); os.rename(D+'R/tmp.jpg',D+f'R/{n}.jpg'); print(n,round(time.time()-t,1),flush=True)
for v in('wide','med','close'): go('plate_'+v,v,{},1,True)
for n,(v,d,on) in sorted(U.items(),key=lambda x:({'med':0,'wide':1,'close':2}[x[1][0]],x[0])): go(n,v,d,on,False)
print('ALLDONE')
