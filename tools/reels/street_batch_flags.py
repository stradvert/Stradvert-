"""Cut lists for three street reels (flag quiz, same flag, one concern), 28 Dec.
Paste over the V and END blocks in street_batch.py. Flag cards: flg=[(flag, first clip, last clip)].
Touching cuts of one take must land on whole frames, or the sound doubles at the join.
"""
R=P0+'nm/k/ryanraws_'
for k in ('1104','1238','1300','1850'): A['r'+k]=R+k+'.mov'; OFF['r'+k]=0
A['e6']=P0+'eyesrc/e6.mp4'; OFF['e6']=0; A['honey3']=P0+'sam/raw/big_honey3.mp4'; OFF['honey3']=0
Q5=fz(1.25,.04,.08); Q1=fz(1.4,.17,.0); Q2=fz(1.35,.1,.12); Q2b=fz(1.7,.08,.2); Q3=(1.02,.5,0); Q3b=fz(1.3,.12,0); Q4=fz(1.35,.12,0); Q4b=fz(1.6,.3,.03)
N1=fz(1.15,0,.0); N2=fz(1.6,.02,.05); N3=fz(1.15,.13,.02)
J1=fz(1.25,.1,.1); J2=(1.02,.5,.5)
V=dict(
flags=dict(tight=range(9),label=(['Like goal: *1,000*',"It's all he *won*"],23,24,1180),song=('crm/balkan.mp3',0,156.827,60/124,0),hook=(['Bet you miss','*the last one*'],0,1),dropat=14,
 seg=[('r1104',10.79,12.57,Q1,[(['What flag is this?'],10.9),(['*Ethiopia*'],11.76)],1),
  ('r1300',26.66,28.3,Q2,[(["Come on, I've got","*ball knowledge*"],26.7),(['*Mexico*'],27.6)],1),
  ('r1238',10.5,13.74,Q3,[(['*Kenya*'],10.58),(['*Kenya*'],11.42),(['We both play *FIFA*'],12.26)],1),
  ('r1850',68.8,70.57,Q4,[(['Republic of *Ireland*'],68.9),(['Yeah? *Sure?*'],69.72)],1),
  ('r1238',13.74,16.06,Q3b,[(["That's *C\u00f4te d'Ivoire*"],13.84),(['or *Ivory Coast*'],15.04)],1),
  ('r1300',35.25,38.07,Q2,[(['Many people get','that one *confused*'],35.5),(['With *Ireland*'],37.4)],1),
  ('r1238',27.3,28.87,Q3,[(['The *LGBTQ* flag'],27.4)],1),
  ('r1238',31.15,33.5,Q3b,[(['Are you sure?'],31.2),(["I'm *pretty sure*, yeah"],32.4)],1),
  ('r1300',46.25,48.5,Q2,[(['*That one?*'],46.32)],1),
  ('r1300',48.5,50.22,Q2b,[(["It's the *Brighton* flag"],48.6),(["*innit?*"],49.75)],1),
  ('r1104',32.8,34.36,Q1,[(["I don't know what","*that one* is"],32.9)],1),
  ('r1104',34.95,36.55,Q1,[(["I've *never been* there"],35.0),(['Any guesses?'],35.74)],1),
  ('r1850',85.15,86.8,Q4,[(["Oh no... that's a *new one*"],85.24)],1),
  ('r1850',87.7,89.95,Q4b,[(["That's a *new country*","that Trump's made"],87.82)],1),
  ('r1850',89.95,90.86,Q4b,[],1),
  ('r1238',36.15,37.1,Q3b,[(['*Seychelles*'],36.2)],1),
  ('r1300',92.26,95.56,Q5,[(["It's basically a country","in *East Africa*"],92.3)],1),
  ('r1300',102.12,103.4,Q2b,[(["A bit of a *flag man*"],102.3)],1),
  ('r1300',105.57,107.0,Q5,[(['What do I *win?*'],106.1)],1),
  ('r1300',107.0,109.24,Q5,[(['Nothing, mate'],107.1),(['No, *absolutely nothing*'],108.05)],1),('r1300',109.24,111.82,Q2b,[(['Just... *pride*'],109.35),(['*Pride*'],111.36)],1),
  ('r1300',115.2,118.7,Q2b,[(["I'll tell you what they",'*can* do'],115.28),(['at the very least'],117.8)],1),
  ('r1300',118.7,120.2,Q2b,[(['they can *like the video*'],118.8)],1),
  ('r1300',120.2,122.0,Q2,[],1)],deep=[],cta=[],up=[(14,14),(23,23)],
 flg=[('et',0,0),('mx',1,1),('ke',2,2),('ci',3,5),('pr',6,9),('sc',10,17)]),
chad=dict(tight=range(5),song=('crm/touch.mp3',0,83.281,60/84,0),hook=(['His two countries have','*the same flag*'],0,1),hooky=790,dropat=8,
 seg=[('e6',53.5,55.75,N1,[(["You're *Romanian* as well?"],53.68),(['Yeah'],54.6)],1),
  ('e6',55.75,58.55,N2,[(['Mixed'],55.88),(['Mixed *with?*'],56.6),(['*Chad*'],57.5)],1),
  ('e6',58.55,60.8,N3,[(['Chad?'],58.66),(["What's *that?*"],59.7)],1),
  ('e6',60.8,62.8,N2,[(["It's in the *middle of Africa*"],60.86)],1),
  ('e6',62.8,64.42,N3,[(['Oh, *Chad*'],62.9),(['Yes, *Chad*'],63.68)],1),
  ('e6',68.35,71.8,N1,[(['Has it got the similar flag to...'],68.46),(['looks similar to *Palestine?*'],70.52)],1),
  ('e6',71.8,74.9,N1,[(['Or is it... red,','*yellow, blue?*'],71.9)],1),
  ('e6',74.9,76.55,N2,[(['*Yeah*'],75.0)],1),
  ('e6',76.55,80.35,N3,[(["It's very similar to","the *Romanian* one"],76.66),(['Yeah, yeah, yeah'],78.0)],1),
  ('e6',80.35,83.6,N1,[(['Why is that?'],80.44),(['Is it the *colonisation* thing?'],81.96)],1),
  ('e6',83.6,85.75,N2,[(['No, no, no'],83.76),(["Romania *didn't colonise*"],84.74)],1),
  ('e6',85.75,87.0,N2,[(['*We* got colonised'],86.06)],1)],deep=[],cta=[],up=[(8,8)],
 flg=[('ro',0,0),('td',4,4),('ro+td',8,10)]),
drugs=dict(song=('crm/funky.mp3',0,148.69,60/110,0),hook=(['She had','*one concern*'],0,2),hooky=1085,dropat=8,
 seg=[('honey3',292.55,294.6,J1,[(['So would you be down','to *try some?*'],292.9)],1),('honey3',294.8,296.35,J1,[(['Right *now?*'],294.9),(['Yeah, why not?'],295.76)],1),
  ('honey3',296.4,297.95,fz(1.4,.12,.1),[(['Will I be able to','play *volleyball?*'],296.48)],1),('honey3',298.1,299.0,J1,[(['Yeah, yeah, yeah'],298.18)],1),
  ('honey3',299.0,300.9,J1,[(['It gives you a','little bit of a *buzz*'],299.6)],1),
  ('honey3',325.15,325.84,J2,[(['Is it *drugs?*'],325.2)],1),('honey3',325.84,330.24,J2,[(['No! Well...'],325.84),(["it's *not* drugs"],326.6),(["it's *100% legal*"],327.7),(["It's just *honey*"],329.3)],1),
  ('honey3',374.65,376.4,J2,[(['Let me know what','you *think* of the taste'],374.74)],1),
  ('honey3',376.4,377.85,J2,[],1),('honey3',377.85,378.87,J2,[(['*Normal* honey'],377.94)],1)],deep=[],cta=[],up=[(8,9)]))
END=dict(flags=('like',[('r1300',122.0,.8,Q2)],[]),
 chad=('follow',[('e6',87.1,2.2,N1)],[(['*Follow* for the next','*geography* lesson'],0)]),
 drugs=('ad',[('honey3',379.6,2.0,J2),('honey3',383,2.4,W1)],[(['That was for an *ad*',"Didn't *look like one*"],0),(["That's *street*",'*interview adverts*'],1)]))
