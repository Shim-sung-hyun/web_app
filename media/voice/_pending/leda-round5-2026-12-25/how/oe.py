from rs2 import *; from ggl import gl
def F(x,t0,t1,st=.02):
    f=parselmouth.Sound(x.astype(np.float64),SR).to_formant_burg(time_step=.005,max_number_of_formants=5,maximum_formant=5500,window_length=.025); o=[]
    for t in np.arange(t0,t1,st): o.append(tuple(int(f.get_value_at_time(k,t)) if f.get_value_at_time(k,t)==f.get_value_at_time(k,t) else 0 for k in (1,2,3)))
    return o
def voi(x):
    p=parselmouth.Sound(x.astype(np.float64),SR).to_pitch(time_step=.005,pitch_floor=130,pitch_ceiling=450); f=p.selected_array['frequency']; T=p.xs()[f>0]; return (round(float(T[0]),2),round(float(T[-1]),2),round(float(np.median(f[f>0])))) if len(T) else None
if __name__=='__main__':
    for t,l in (('ceux.','fr-FR'),('Ceux.','fr-FR'),('deux.','fr-FR'),('peu.','fr-FR'),('Bö.','de-DE'),('schön.','de-DE'),('Söhne.','de-DE')): x=rd(gl(t,l)); v=voi(x); print(t,v,F(x,v[0]+.02,min(v[1],v[0]+.3),.03),flush=True)
    for f in ('.','예요.','를 찾아요.'): x=rd(path('열쇠'+f)); v=onset(x,'열쇠'+f,'열쇠'); print('열쇠'+f,'홀소리',round(v,3),F(x,v+.005,v+.18,.02),flush=True)
